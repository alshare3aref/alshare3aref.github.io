#!/usr/bin/env python3
"""Build stories.json from site/news/*.html (durable index for dupe checks)."""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS = os.path.join(ROOT, "news")
OUT = os.path.join(ROOT, "tools", "stories.json")


def txt(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()


def one(pat, page, flags=re.S):
    m = re.search(pat, page, flags)
    return m.group(1) if m else ""


def parse(path):
    page = open(path, encoding="utf-8").read()
    slug = os.path.basename(path)[:-5]
    rec = {"slug": slug}
    rec["title"] = txt(one(r"<h1>(.*?)</h1>", page))
    rec["badge"] = txt(one(r'<span class="badge[^"]*">(.*?)</span>', page))
    rec["cat"] = txt(one(r'<nav class="crumb"[^>]*>.*?</a>\s*\u2039\s*<a[^>]*>(.*?)</a>', page))
    rec["lead"] = txt(one(r'<p class="lead">(.*?)</p>', page))
    body = one(r'<div class="article-body">(.*?)</div>', page)
    rec["paras"] = [txt(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S) if txt(p)]
    rec["date"] = txt(one(r'<div class="article-meta">(.*?)</div>', page))
    rec["published"] = one(r'"datePublished":"([^"]+)"', page)
    rec["source_url"] = one(r'<div class="sourcebox">.*?<a href="([^"]+)"', page)
    rec["source_txt"] = txt(one(r'<div class="sourcebox">(.*?)</div>', page))
    rec["img"] = one(r'<figure class="pic"><img src="([^"]+)"', page)
    rec["desc"] = html.unescape(one(r'<meta name="description" content="([^"]*)"', page))
    return rec


def main():
    files = sorted(f for f in os.listdir(NEWS) if f.endswith(".html"))
    stories = []
    for f in files:
        try:
            stories.append(parse(os.path.join(NEWS, f)))
        except Exception as e:
            print("ERR", f, e, file=sys.stderr)
    stories.sort(key=lambda r: r.get("published") or "", reverse=True)
    json.dump(stories, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("stories:", len(stories), "->", OUT)


if __name__ == "__main__":
    main()
