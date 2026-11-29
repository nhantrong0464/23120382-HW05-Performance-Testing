#!/usr/bin/env node
/**
 * Reset trang thai khoa tai khoan (login_attempts, locked_until) trong DB SQLite cua EShop.
 * Dung giua cac lan chay Stress/Spike. KHONG xoa user (khac voi `node database.js`).
 *
 * Can Node >= 22.5 (module built-in node:sqlite, khong can cai sqlite3 CLI).
 *   node scripts/reset_lockout.js                         # reset tat ca user
 *   node scripts/reset_lockout.js --dry-run               # chi xem, khong sua
 *   node scripts/reset_lockout.js --db "D:\...\database.sqlite" --like "perf_lock%"
 *
 * Co the chay khi server dang chay: server doc login_attempts/locked_until tu DB o moi request,
 * khong cache trong RAM.
 */
process.removeAllListeners("warning"); // an ExperimentalWarning cua node:sqlite
const { DatabaseSync } = require("node:sqlite");
const path = require("path");

const argv = process.argv.slice(2);
const opt = (name, def) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : def;
};
const DB = opt("db", path.resolve(__dirname, "..", "..", "eshop-sut", "backend", "database.sqlite"));
const LIKE = opt("like", "%");
const DRY = argv.includes("--dry-run");

const db = new DatabaseSync(DB);
const now = new Date().toISOString();

const snapshot = (title) => {
  const s = db.prepare(`
    SELECT COUNT(*) AS total,
           SUM(CASE WHEN login_attempts > 0 THEN 1 ELSE 0 END) AS has_attempts,
           SUM(CASE WHEN locked_until IS NOT NULL AND locked_until > ? THEN 1 ELSE 0 END) AS locked_now,
           SUM(CASE WHEN locked_until IS NOT NULL THEN 1 ELSE 0 END) AS has_locked_until
    FROM users WHERE email LIKE ?`).get(now, LIKE);
  console.log(`[${title}] users=${s.total} | login_attempts>0: ${s.has_attempts ?? 0} | dang bi khoa: ${s.locked_now ?? 0} | co locked_until: ${s.has_locked_until ?? 0}`);
  const rows = db.prepare(`
    SELECT id, email, login_attempts, locked_until FROM users
    WHERE email LIKE ? AND (login_attempts > 0 OR locked_until IS NOT NULL) LIMIT 10`).all(LIKE);
  if (rows.length) console.table(rows.map((r) => ({ ...r })));
};

console.log(`DB: ${DB}\nFilter email LIKE '${LIKE}' | thoi diem ${now}${DRY ? " | DRY-RUN" : ""}`);
snapshot("TRUOC");
if (!DRY) {
  const r = db.prepare("UPDATE users SET login_attempts = 0, locked_until = NULL WHERE email LIKE ?").run(LIKE);
  console.log(`-> UPDATE: ${r.changes} dong`);
  snapshot("SAU");
}
db.close();
