#!/usr/bin/env node
/**
 * P1.3 — Seed du lieu cho performance test EShop.
 *
 *  (a) Dang ky N user qua POST /api/register (mat khau hop le FR-01) -> data/users.csv
 *  (b) Dang ky M user rieng cho "lockout probe"                        -> data/lockout_users.csv
 *  (c) GET /api/products                                              -> data/products.csv
 *  (d) Sinh tu khoa tim kiem tu ten san pham                          -> data/keywords.csv
 *  (e) Sinh dia chi giao hang                                         -> data/addresses.csv
 *
 * Chay (Node >= 18, can backend dang chay):
 *   node scripts/seed_data.js                      # mac dinh N=400
 *   node scripts/seed_data.js --n 400 --probe 5 --base http://localhost:3000
 *
 * Idempotent: truoc khi dang ky, thu login; neu login 200 thi bo qua (backend KHONG chan
 * email trung - bug B7 - nen chay lai ma khong kiem tra se tao user trung email).
 * Luu y: `node database.js` XOA toan bo users -> phai chay lai script nay sau moi lan reset DB.
 */
const fs = require("fs");
const path = require("path");

// ---------- tham so ----------
const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, arr) => {
    if (a.startsWith("--")) acc.push([a.slice(2), arr[i + 1]]);
    return acc;
  }, []),
);
const BASE = args.base || "http://localhost:3000";
const N = parseInt(args.n || "400", 10);
const PROBE = parseInt(args.probe || "5", 10);
const CONCURRENCY = parseInt(args.concurrency || "10", 10);
const OUT = path.resolve(__dirname, "..", args.out || "data");

// ---------- tien ich ----------
const pad = (i, w = 3) => String(i).padStart(w, "0");

// FR-01: >= 8 ky tu, co hoa, thuong, so, ky tu dac biet trong @$!%*?&
const STRONG_PW = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$/;
const makePassword = (i) => `Perf@${pad(i)}Ab`; // VD: Perf@001Ab (moi user mot mat khau rieng)

// Ghi CSV: UTF-8 KHONG BOM (BOM lam hong ten cot dau tien trong JMeter),
// chi dat field trong "..." khi chua dau phay / nhay kep.
const csvField = (v) => {
  const s = String(v ?? "");
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};
const writeCsv = (file, header, rows) => {
  const body = [header.join(","), ...rows.map((r) => r.map(csvField).join(","))].join("\n") + "\n";
  fs.writeFileSync(path.join(OUT, file), body, { encoding: "utf8" });
  console.log(`  -> ${file}: ${rows.length} dong`);
};

async function postJson(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  let data = null;
  try { data = await res.json(); } catch { /* body khong phai JSON */ }
  return { status: res.status, data };
}

// Chay task voi gioi han dong thoi de khong "tu load test" luc seed
async function runPool(items, worker, limit) {
  const results = [];
  let next = 0;
  const runners = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const idx = next++;
      results[idx] = await worker(items[idx], idx);
    }
  });
  await Promise.all(runners);
  return results;
}

async function ensureUser({ name, email, password }) {
  if (!STRONG_PW.test(password)) throw new Error(`Mat khau khong dat FR-01: ${password}`);
  const login = await postJson(`${BASE}/api/login`, { email, password });
  if (login.status === 200) return "existed";
  if (login.status === 403) throw new Error(`${email} dang bi khoa (403) - reset lockout truoc khi seed`);
  const reg = await postJson(`${BASE}/api/register`, { name, email, password });
  if (reg.status !== 200) throw new Error(`Dang ky ${email} that bai: ${reg.status} ${JSON.stringify(reg.data)}`);
  // xac minh dang nhap duoc ngay
  const verify = await postJson(`${BASE}/api/login`, { email, password });
  if (verify.status !== 200 || !verify.data?.token) throw new Error(`Login sau dang ky that bai: ${email}`);
  return "created";
}

async function seedUsers(prefix, count, file) {
  const users = Array.from({ length: count }, (_, k) => {
    const i = k + 1;
    return { name: `Perf User ${pad(i)}`, email: `${prefix}${pad(i)}@eshop.test`, password: makePassword(i) };
  });
  const status = await runPool(users, ensureUser, CONCURRENCY);
  const created = status.filter((s) => s === "created").length;
  console.log(`  ${prefix}*: tao moi ${created}, da ton tai ${count - created}`);
  writeCsv(file, ["email", "password"], users.map((u) => [u.email, u.password]));
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  console.log(`Backend: ${BASE} | N=${N} | probe=${PROBE} | out=${OUT}`);

  // (c) products — lam truoc de fail som neu backend chua chay
  const res = await fetch(`${BASE}/api/products`);
  if (!res.ok) throw new Error(`GET /api/products tra ${res.status} - backend EShop co dang chay o ${BASE}?`);
  const products = await res.json();
  if (!Array.isArray(products) || products.length === 0) throw new Error("Khong co san pham nao");
  console.log("[c] products.csv");
  writeCsv("products.csv", ["id", "name", "price"], products.map((p) => [p.id, p.name, p.price]));

  // (d) keywords: tu dau tien cua ten SP (1 tu, khong dau cach, khong dau ')
  //     + 2 tu khoa KHONG co ket qua de do nhanh "empty result"
  const words = [...new Set(products.map((p) => p.name.split(/\s+/)[0]))]
    .filter((w) => /^[\p{L}\p{N}]+$/u.test(w));
  const keywords = [...words, "Nokia", "XYZ123"];
  console.log("[d] keywords.csv");
  writeCsv("keywords.csv", ["keyword"], keywords.map((k) => [k]));

  // (e) addresses — co dau phay nen se duoc dat trong "..." (JMeter: Allow quoted data = True)
  //     KHONG chua dau " hoac \ vi gia tri duoc chen thang vao body JSON
  const streets = ["Lê Lợi", "Nguyễn Huệ", "Hai Bà Trưng", "Điện Biên Phủ", "Cách Mạng Tháng 8",
    "Võ Văn Tần", "Trần Hưng Đạo", "Nguyễn Văn Cừ", "Lý Thường Kiệt", "Phạm Văn Đồng"];
  const districts = ["Quận 1", "Quận 3", "Quận 5", "Quận 10", "Bình Thạnh", "Thủ Đức", "Gò Vấp", "Tân Bình"];
  const addresses = Array.from({ length: 50 }, (_, k) =>
    [`${10 + k * 7} ${streets[k % streets.length]}, ${districts[k % districts.length]}, TP.HCM`]);
  console.log("[e] addresses.csv");
  writeCsv("addresses.csv", ["address"], addresses);

  // (a) users cho workflow, (b) users rieng cho lockout probe
  console.log("[a] users.csv");
  await seedUsers("perf_u", N, "users.csv");
  if (PROBE > 0) {
    console.log("[b] lockout_users.csv");
    await seedUsers("perf_lock", PROBE, "lockout_users.csv");
  }
  console.log("Xong.");
}

main().catch((e) => {
  console.error("LOI:", e.message);
  process.exit(1);
});
