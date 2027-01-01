import os, re, sys, html
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
pages = []
for dp, dn, fn in os.walk(ROOT):
    if ".git" in dp: continue
    if "index.html" in fn:
        pages.append(os.path.join(dp, "index.html"))
pages.sort()

# map of existing routes (dir path relative to root, normalised with leading/trailing /)
route_set = set()
for p in pages:
    rel = os.path.relpath(os.path.dirname(p), ROOT)
    route_set.add("/" if rel == "." else "/" + rel.replace(os.sep, "/") + "/")
# also standalone .html files and real asset files
asset_files = set()
for dp, dn, fn in os.walk(ROOT):
    if ".git" in dp: continue
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), ROOT)
        asset_files.add("/" + rel.replace(os.sep, "/"))

PLACEHOLDER = re.compile(r"\{[a-zA-Z_][a-zA-Z0-9_]*\}|PH_[A-Z0-9_]+|HERO_[A-Z0-9_]+|>None<|\bNone\b|&lt;\?claude|\[:0\]")
issues = defaultdict(list)
all_internal_hrefs = defaultdict(list)   # target -> [pages linking it]
sizes = []

for p in pages:
    rel = "/" + os.path.relpath(p, ROOT).replace(os.sep, "/")
    t = open(p, encoding="utf-8").read()
    sizes.append((len(t), rel))
    # structural checks
    if "<title>" not in t or re.search(r"<title>\s*</title>", t):
        issues["missing/empty <title>"].append(rel)
    if "site-header" not in t and "<header" not in t:
        issues["missing header"].append(rel)
    if "site-footer" not in t and "<footer" not in t:
        issues["missing footer"].append(rel)
    if "<h1" not in t:
        issues["missing <h1>"].append(rel)
    if len(t) < 3000:
        issues["thin page (<3KB)"].append(rel)
    # leaked placeholders (ignore inside <script>/json-ld by a rough strip)
    body = re.sub(r"<script[\s\S]*?</script>", "", t)
    m = PLACEHOLDER.search(body)
    if m:
        issues[f"leaked placeholder"].append(f"{rel}  ::  {m.group(0)!r}")
    # collect internal links
    for href in re.findall(r'href="([^"]+)"', t):
        if href.startswith(("http://", "https://", "mailto:", "tel:", "#", "javascript:", "data:")):
            continue
        all_internal_hrefs[href].append(rel)

# link integrity
broken = {}
for href, srcs in all_internal_hrefs.items():
    h = href.split("#")[0].split("?")[0]
    if not h or h == "/": continue
    if not h.startswith("/"):  # relative — skip (rare)
        continue
    ok = False
    if h in route_set: ok = True
    elif h.endswith("/") and h in route_set: ok = True
    elif h in asset_files: ok = True
    elif (h + "/") in route_set: ok = True
    elif h.rstrip("/") + "/" in route_set: ok = True
    if not ok:
        broken[href] = len(srcs)

print(f"TOTAL PAGES: {len(pages)}")
print(f"distinct internal link targets: {len(all_internal_hrefs)}")
print()
print("=== STRUCTURAL / CONTENT ISSUES ===")
for k in sorted(issues):
    v = issues[k]
    print(f"\n[{k}] — {len(v)}")
    for x in v[:25]:
        print("   ", x)
    if len(v) > 25: print(f"    ... +{len(v)-25} more")

print("\n=== BROKEN INTERNAL LINKS (target not found) ===")
print(f"count: {len(broken)}")
for href, n in sorted(broken.items(), key=lambda x:-x[1])[:60]:
    print(f"   {n:5d}×  {href}")

print("\n=== SMALLEST 15 PAGES ===")
for s, r in sorted(sizes)[:15]:
    print(f"   {s:7d}  {r}")
