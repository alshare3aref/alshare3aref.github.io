#!/usr/bin/env python3
"""linkcheck.py — يمنع البوش لو فيه رابط /news في index.html أو app.js (أو أي صفحة رئيسية) بيشاور على صفحة مش موجودة.

الاستخدام:  python3 tools/linkcheck.py [--files index.html app.js ...]
الخروج: 0 لو كله سليم، 1 لو فيه روابط ميتة (وبيطبعها).
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILES = ["index.html", "app.js", "matches.html", "news.html", "sports.html", "economy.html", "accidents.html", "arts.html"]

def target_files(argv):
    if "--files" in argv:
        i = argv.index("--files")
        return argv[i + 1:]
    return [f for f in DEFAULT_FILES if os.path.exists(os.path.join(ROOT, f))]

def main():
    files = target_files(sys.argv[1:])
    dead = []
    checked = 0
    seen = set()
    for f in files:
        path = os.path.join(ROOT, f)
        if not os.path.exists(path):
            continue
        txt = open(path, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'/news/([A-Za-z0-9\-_%\.]+\.html)', txt):
            slug = m.group(1)
            checked += 1
            key = (f, slug)
            if key in seen:
                continue
            seen.add(key)
            if not os.path.exists(os.path.join(ROOT, "news", slug)):
                dead.append((f, slug))
    if dead:
        print("LINKCHECK FAILED — %d رابط ميت من %d رابط:" % (len(dead), checked))
        for f, slug in dead:
            print("  %s -> /news/%s" % (f, slug))
        print("متكوميتش ومتبعتش. صلّح الرابط أو انشر الصفحة الأول.")
        return 1
    print("LINKCHECK OK — %d رابط /news في %d ملف، كلهم موجودين" % (checked, len(files)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
