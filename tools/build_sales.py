#!/usr/bin/env python3
"""Build one Sales Challenge page and refresh sales/index.html.

Usage:  python3 tools/build_sales.py sales/content/2026-12-03-pen.json
        python3 tools/build_sales.py --index-only

A sales content file is JSON with:
  meta: {date, n, slug, emoji, object, title_plain, day: "quick"|"big", teaser}
  page: {title (may hold <span class="hl">), mission,
         buyers[2]{who, emoji, clues[2-3]},
         tool{n, level, name, idea, steps[3-5]{t,d}, example},
         tactics[3-4]{t,d}, team{pitch, isla, leo},
         drills[3]{q, opts[2], a, why}, plan[5-7]{k,p}, footer}
The parent card is never stored here: the repo is public.
"""
import glob, html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALES = os.path.join(ROOT, "sales")


def fail(msg):
    sys.exit("build_sales.py: " + msg)


def check(c):
    m, p = c.get("meta", {}), c.get("page", {})
    for k in ("date", "n", "slug", "emoji", "object", "title_plain", "day", "teaser"):
        if not m.get(k):
            fail(f"meta.{k} missing")
    if m["day"] not in ("quick", "big"):
        fail("meta.day must be quick or big")
    for k in ("title", "mission", "footer"):
        if not p.get(k):
            fail(f"page.{k} missing")
    b = p.get("buyers", [])
    if len(b) != 2 or any(not 2 <= len(x.get("clues", [])) <= 3 for x in b):
        fail("page.buyers needs 2 buyers with 2-3 clues each")
    t = p.get("tool", {})
    for k in ("n", "name", "idea", "example"):
        if not t.get(k):
            fail(f"page.tool.{k} missing")
    if not 3 <= len(t.get("steps", [])) <= 5:
        fail("page.tool.steps must have 3-5 items")
    if not 3 <= len(p.get("tactics", [])) <= 4:
        fail("page.tactics must have 3-4 items")
    for k in ("pitch", "isla", "leo"):
        if not p.get("team", {}).get(k):
            fail(f"page.team.{k} missing")
    dr = p.get("drills", [])
    if len(dr) != 3 or any(len(d.get("opts", [])) != 2 or d.get("a") not in (0, 1) or not d.get("q") or not d.get("why") for d in dr):
        fail("page.drills needs 3 items, each with q, 2 opts, a in 0..1 and why")
    if len({d["a"] for d in dr}) < 2:
        fail("vary the position of the right answer in drills")
    if not 5 <= len(p.get("plan", [])) <= 7:
        fail("page.plan must have 5-7 items")
    blob = json.dumps(c).lower()
    for word in ("parent card", "secret objection"):
        if word in blob:
            fail(f"'{word}' must not appear on Dylan's page")


def kit_for(n):
    s = json.load(open(os.path.join(ROOT, "data", "sales.json"), encoding="utf-8"))
    names = [t["name"] for t in s["tools"]]
    upto = min(n, len(names))
    return names[:upto]


def build_page(path):
    c = json.load(open(path, encoding="utf-8"))
    check(c)
    m = c["meta"]
    c["kit"] = kit_for(m["n"])
    t = open(os.path.join(ROOT, "tools", "sales_template.html"), encoding="utf-8").read()
    data = json.dumps(c, ensure_ascii=False, indent=1).replace("</", "<\\/")
    t = t.replace("/*__DATA__*/", data).replace("__TITLE__", html.escape(m["title_plain"]))
    name = f'{m["date"]}-{m["slug"]}.html'
    open(os.path.join(SALES, name), "w", encoding="utf-8").write(t)
    print("built sales/" + name)


def build_index():
    items = []
    for f in sorted(glob.glob(os.path.join(SALES, "content", "*.json")), reverse=True):
        m = json.load(open(f, encoding="utf-8"))["meta"]
        items.append(m)
    e = html.escape
    rows = "".join(
        f'<a class="r" href="{e(m["date"])}-{e(m["slug"])}.html"><span class="em">{m["emoji"]}</span>'
        f'<span class="tx"><span class="meta">#{m["n"]} · {"Big pitch" if m["day"] == "big" else "Quick pitch"} · {e(m["date"])}</span>'
        f'<b>{e(m["title_plain"])}</b><span class="te">{e(m["teaser"])}</span></span></a>'
        for m in items)
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sales Challenges</title>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#10243D;--card:#1A3252;--card2:#23406A;--ink:#fff;--text:#D6DCE6;--mute:#93A3BA;--orange:#E08A4B;--blue:#5AA9E6}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:var(--bg);color:var(--text);font-family:Nunito,system-ui,sans-serif;font-size:17px;line-height:1.5}}
.wrap{{max-width:820px;margin:0 auto;padding:28px 16px 64px}}
a.back{{color:var(--blue);font-weight:800;text-decoration:none;font-size:15px}}
h1{{color:var(--ink);font-size:38px;font-weight:900;margin:12px 0 4px}} h1 span{{color:var(--orange)}}
.sub{{color:var(--mute);margin-bottom:24px}}
.list{{display:grid;gap:12px}}
.r{{display:flex;gap:14px;align-items:flex-start;background:var(--card);border-radius:14px;padding:14px 16px;text-decoration:none;color:var(--text)}}
.r:hover{{background:var(--card2)}}
.em{{font-size:30px;line-height:1}}
.tx{{display:flex;flex-direction:column;gap:2px}}
.r b{{color:var(--ink);font-size:18px;font-weight:800}}
.meta{{font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--orange)}}
.te{{font-size:15px;color:var(--mute)}}
</style></head><body><div class="wrap">
<a class="back" href="../">← Dylan Daily</a>
<h1>Sales <span>Challenges</span></h1>
<p class="sub">Every Tuesday and Thursday: one object, one new sales tool, real money.</p>
<div class="list">{rows}</div>
</div></body></html>'''
    open(os.path.join(SALES, "index.html"), "w", encoding="utf-8").write(page)
    print(f"built sales/index.html ({len(items)} challenges)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        fail("give a content file or --index-only")
    os.makedirs(os.path.join(SALES, "content"), exist_ok=True)
    if sys.argv[1] != "--index-only":
        for f in sys.argv[1:]:
            build_page(f)
    build_index()
