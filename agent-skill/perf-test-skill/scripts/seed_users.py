#!/usr/bin/env python3
"""
Dang ky N user test qua API (idempotent) va ghi users.csv (email,password) - UTF-8 khong BOM.

  python seed_users.py --base-url http://localhost:3000 --n 200 --prefix skill_u --out <data>/users.csv

- Mat khau dat chinh sach manh pho bien (hoa, thuong, so, ky tu dac biet, >= 8): Skill@NNNAb
- User da login duoc -> bo qua (khong dang ky trung). User dang ky xong -> login lai de xac minh.
- Endpoint mac dinh: POST /api/register {name,email,password}, POST /api/login {email,password}.
  SUT khac -> sua --register-path / --login-path, hoac sua ham register() cho dung body.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows cp1252 + duong dan tieng Viet
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:3000")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--prefix", default="skill_u")
    ap.add_argument("--domain", default="eshop.test")
    ap.add_argument("--register-path", default="/api/register")
    ap.add_argument("--login-path", default="/api/login")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows, created = [], 0
    for i in range(1, a.n + 1):
        email, pw = f"{a.prefix}{i:03d}@{a.domain}", f"Skill@{i:03d}Ab"
        if post(a.base_url + a.login_path, {"email": email, "password": pw}) != 200:
            st = post(a.base_url + a.register_path, {"name": f"Skill User {i:03d}", "email": email, "password": pw})
            if st != 200 or post(a.base_url + a.login_path, {"email": email, "password": pw}) != 200:
                print(f"LOI: khong tao/dang nhap duoc {email} (register {st})", file=sys.stderr)
                return 1
            created += 1
        rows.append(f"{email},{pw}")
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("email,password\n" + "\n".join(rows) + "\n")
    print(f"{a.n} user ({created} moi) -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
