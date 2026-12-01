#!/usr/bin/env python3
import re, sys, html, requests

BASE = "http://10.0.2.8"
HDRS = {"Host": "dc-2"}

def clean(s):
    s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', s)
    t = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', t).strip()

user, pw = sys.argv[1], sys.argv[2]
s = requests.Session()
s.headers.update(HDRS)

r = s.get(BASE + "/wp-login.php", timeout=20)
print("GET login:", r.status_code, "cookies:", list(s.cookies.keys()))

data = {
    "log": user,
    "pwd": pw,
    "wp-submit": "Log In",
    "redirect_to": "http://dc-2/wp-admin/",
    "testcookie": "1",
}
r = s.post(BASE + "/wp-login.php", data=data, timeout=20, allow_redirects=False)
print("POST login:", r.status_code, "->", r.headers.get("Location"))
print("cookies after POST:", list(s.cookies.keys()))

r = s.get(BASE + "/wp-admin/", timeout=20, allow_redirects=False)
print("GET /wp-admin/:", r.status_code, "len", len(r.text), "->", r.headers.get("Location"))
if r.status_code == 200:
    open(f"/home/shrdx/Documents/10.0.2.8/evidence/wp_admin_{user}.html", "w").write(r.text)
    t = clean(r.text)
    print("--- dashboard text (first 2500) ---")
    print(t[:2500])
    print("--- flag matches ---")
    for m in re.findall(r'(?i)flag.{0,400}', t):
        print(m)
else:
    print(clean(r.text)[:500])
