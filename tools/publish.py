#!/usr/bin/env python3
"""Publish one story into the site from a JSON spec.

usage: python3 tools/publish.py spec.json [--root /home/sandbox/site] [--template news/<slug>.html]

Spec keys (required unless noted):
  slug, title, lead, paras[], desc,
  badge, badge_class (default badge-red), crumb_label, crumb_href,
  source_url, source_text, published (ISO, e.g. 2026-12-06T09:10:00+02:00),
  date_text ("نشر: الأحد 6 ديسمبر 2026"), read_text (default "دقيقة واحدة"),
  img (optional), img_alt (optional), img_caption (optional), img_credit (optional html),
  card_src (optional "المصدر: ..." for category card), cat_page (optional, e.g. sports.html),
  related (optional list of slugs), home (optional bool, default true), news_js (default true)
"""
import html
import json
import os
import re
import sys

ROOT = "/home/sandbox/site"
TPL = "news/alexandria-schools-suspension-extended-sunday-6-december.html"
SITE = "https://alshare3aref.github.io"

# --- DUP GATE ---------------------------------------------------------------
# Hard gate: publish.py refuses to write a page whose title/lead is too close to
# an already published story, unless the caller passes
#   --override-dup "<why this is a different event: date / area / cause / action>"
# Threshold 0.5 = owner rule (30 Dec 2026): above that it must be an update on
# the original page, not a new story.
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import dup as dupmod  # noqa: E402

DUP_THRESHOLD = 0.5
OVERRIDE_LOG = "/home/sandbox/share3aref/dup-overrides.log"
MIN_OVERRIDE_REASON = 12


def dup_gate(spec, override_reason):
    """Refuse publishing a near-duplicate. Exits(2) unless an override reason is given."""
    stories = dupmod.load_stories(os.path.join(HERE, "stories.json"))
    q = (spec.get("title", "") + " " + spec.get("lead", "")).strip()
    _, top = dupmod.score(q, stories, 5)
    best = top[0][0] if top else 0.0
    print(f"DUP_GATE best={best:.2f} threshold={DUP_THRESHOLD}")
    for sc, cov, st in top:
        if sc < 0.12:
            break
        print(f"   {sc:.2f} | {st.get('published','')[:10]} | {st['slug']}")
        print(f"        {st['title']}")
    if best <= DUP_THRESHOLD:
        return
    if not override_reason:
        print("DUP_GATE REFUSED: similarity %.2f > %.2f. This is an update on the existing page, not a new story." % (best, DUP_THRESHOLD))
        print("DUP_GATE If it really is a different event, re-run with --override-dup \"<date/area/cause/action that differ>\".")
        sys.exit(2)
    reason = override_reason.strip()
    if len(reason) < MIN_OVERRIDE_REASON:
        print("DUP_GATE REFUSED: --override-dup reason too short (%d chars, min %d)." % (len(reason), MIN_OVERRIDE_REASON))
        sys.exit(2)
    print("DUP_GATE OVERRIDE accepted: %s" % reason)
    try:
        import datetime
        with open(OVERRIDE_LOG, "a", encoding="utf-8") as fh:
            fh.write("%s | %s | %.2f | %s | %s\n" % (
                datetime.datetime.now().isoformat(timespec="seconds"), spec.get("slug", ""), best,
                top[0][2]["slug"] if top else "", reason))
    except Exception as exc:  # never block publishing on a log failure
        print("DUP_GATE warn: could not write override log:", exc)


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8").write(s)


def sub1(pattern, repl, s, flags=re.S):
    out, n = re.subn(pattern, repl, s, count=1, flags=flags)
    if n == 0:
        print("WARN: pattern not found:", pattern[:70])
    return out


def esc(t):
    return html.escape(t, quote=True)


def src_label(t):
    """Normalize a stored sourcebox text into 'المصدر: ...' without doubling the prefix."""
    t = re.sub(r"^\s*\u0627\u0644\u0645\u0635\u062f\u0631\s*:\s*", "", (t or "").strip())
    t = t[:90].strip()
    return ("\u0627\u0644\u0645\u0635\u062f\u0631: " + t) if t else ""


def main():
    spec_path = sys.argv[1]
    spec = json.load(open(spec_path, encoding="utf-8"))
    root = ROOT
    override_reason = None
    check_only = False
    for i, a in enumerate(sys.argv):
        if a == "--root":
            root = sys.argv[i + 1]
        elif a == "--override-dup":
            override_reason = sys.argv[i + 1] if i + 1 < len(sys.argv) else ""
        elif a == "--check-only":
            check_only = True
    dup_gate(spec, override_reason)
    if check_only:
        print("DUP_GATE check-only: nothing written")
        return
    tpl = spec.get("template", TPL)
    slug = spec["slug"]
    url = f"{SITE}/news/{slug}.html"
    page = read(os.path.join(root, tpl))

    title = spec["title"]
    lead = spec["lead"]
    desc = spec.get("desc") or lead
    published = spec["published"]
    date_text = spec.get("date_text", "")
    read_text = spec.get("read_text", "دقيقة واحدة")
    badge = spec["badge"]
    badge_class = spec.get("badge_class", "badge-red")
    crumb_label = spec.get("crumb_label", badge)
    crumb_href = spec.get("crumb_href", "/")

    page = sub1(r"<title>.*?</title>", f"<title>{esc(title)} | الشارع عارف</title>", page)
    page = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', page)
    page = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', page)
    page = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', page)
    page = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', page)
    page = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', page)
    page = sub1(r'<meta property="article:published_time" content="[^"]*">', f'<meta property="article:published_time" content="{published}">', page)
    page = sub1(r'"headline":"[^"]*"', f'"headline":"{esc(title)}"', page)
    page = sub1(r'"datePublished":"[^"]*"', f'"datePublished":"{published}"', page)
    page = sub1(r'"mainEntityOfPage":"[^"]*"', f'"mainEntityOfPage":"{url}"', page)

    page = sub1(r'<nav class="crumb"[^>]*>.*?</nav>',
                f'<nav class="crumb" aria-label="مسار"><a href="/">الرئيسية</a> ‹ <a href="{crumb_href}">{crumb_label}</a></nav>', page)
    page = sub1(r'<span class="badge[^"]*">[^<]*</span>', f'<span class="badge {badge_class}">{badge}</span>', page)
    page = sub1(r"<h1>.*?</h1>", f"<h1>{title}</h1>", page)
    page = sub1(r'<p class="lead">.*?</p>', f'<p class="lead">{lead}</p>', page)
    meta = f'<div class="article-meta">نشر: {date_text} <span class="read-time">· القراءة: {read_text}</span></div>'
    page = sub1(r'<div class="article-meta">.*?</div>', meta, page)

    if spec.get("img"):
        cap = spec.get("img_caption", "")
        credit = spec.get("img_credit", "")
        fig = (f'<figure class="pic"><img src="{spec["img"]}" alt="{esc(spec.get("img_alt",""))}" loading="lazy">'
               f'<figcaption><b>{cap}</b>{credit}</figcaption></figure>')
    else:
        fig = ""
    page = sub1(r'<figure class="pic">.*?</figure>', fig, page)

    paras = "".join(f"<p>{p}</p>" for p in spec["paras"])
    page = sub1(r'(<div class="article-body">).*?(</div>)', lambda m: m.group(1) + paras + m.group(2), page)
    page = sub1(r'<div class="sourcebox">.*?</div>',
                f'<div class="sourcebox">\n    <b>المصدر:</b> <a href="{spec["source_url"]}" rel="noopener">{spec["source_text"]}</a>\n  </div>', page)

    if "related" in spec and spec["related"]:
        stories = {s["slug"]: s for s in json.load(open(os.path.join(root, "tools", "stories.json"), encoding="utf-8"))}
        cards = []
        for rs in spec["related"]:
            s = stories.get(rs)
            if not s:
                continue
            cards.append(f'<a class="card card-noimg" href="/news/{s["slug"]}.html"><div class="card-body">'
                         f'<span class="badge badge-blue">{s["badge"]}</span><h3>{s["title"]}</h3>'
                         f'<p>{s["lead"][:140]}</p><span class="src">{src_label(s["source_txt"])}</span></div></a>')
        if cards:
            page = sub1(r'(<div class="related-box">\s*<h2 class="sec-title">.*?</h2>\s*<div class="grid">).*?(</div>\s*</div>)',
                        lambda m: m.group(1) + "".join(cards) + m.group(2), page)

    write(os.path.join(root, "news", slug + ".html"), page)
    print("wrote news/%s.html (%d bytes)" % (slug, len(page)))

    # category page card
    cat_page = spec.get("cat_page")
    if cat_page:
        p = os.path.join(root, cat_page)
        s = read(p)
        card = (f'<a class="card card-noimg" href="/news/{slug}.html"><div class="card-body">'
                f'<span class="badge {badge_class}">{badge}</span><h3>{title}</h3><p>{lead[:150]}</p>'
                f'<span class="src">{spec.get("card_src","")}</span></div></a>')
        s2 = sub1(r'(<h2 class="sec-title"><b>[^<]*</b></h2>\s*<div class="grid">)', lambda m: m.group(1) + card, s)
        if s2 == s:
            print("WARN: category grid not found in", cat_page)
        else:
            write(p, s2)
            print("card added to", cat_page)

    # homepage latest list
    if spec.get("home", True):
        p = os.path.join(root, "index.html")
        s = read(p)
        thumb = ""
        if spec.get("img"):
            thumb = f'<span class="th"><img src="{spec["img"]}" alt="" loading="lazy"><i class="ilb">توضيحية</i></span>'
        item = (f'<a class="lt-i" href="/news/{slug}.html">{thumb}<span class="lt-t"><b>{title}</b>'
                f'<time data-t="{published}" data-d="{published[:10]}">اليوم</time></span></a>')
        s2 = sub1(r'(<div class="lt">)', lambda m: m.group(1) + item, s)
        if s2 == s:
            print("WARN: homepage latest list not found")
        else:
            write(p, s2)
            print("home latest item added")

    # homepage section grid (id="egypt" / id="world")
    sec = spec.get("home_section")
    if sec:
        p = os.path.join(root, "index.html")
        s = read(p)
        tg = spec.get("home_section_tg") or ("tg-red" if sec == "egypt" else "tg-teal")
        img = spec.get("img", "")
        thumb = f'<span class="th2"><img src="{img}" alt="" loading="lazy"><i class="ilb">توضيحية</i></span>' if img else ""
        card = (f'<a class="scard" href="/news/{slug}.html">{thumb}<span class="tc-b">'
                f'<em class="tg {tg}">{badge}</em><b>{title}</b>'
                f'<time data-t="{published}" data-d="{published[:10]}">اليوم</time></span></a>')
        key = f'id="{sec}"'
        i = s.find(key)
        if i < 0:
            print("WARN: homepage section not found:", sec)
        else:
            j = s.find('<div class="sgrid">', i)
            if j < 0:
                print("WARN: sgrid not found in section", sec)
            else:
                j += len('<div class="sgrid">')
                s = s[:j] + card + s[j:]
                write(p, s)
                print("home section card added to", sec)

    # app.js NEWS
    if spec.get("news_js", True):
        p = os.path.join(root, "app.js")
        s = read(p)
        entry = json.dumps({"t": title, "u": f"/news/{slug}.html", "c": spec.get("news_cat", crumb_label)}, ensure_ascii=False)
        s2 = sub1(r"(var NEWS=\[)", lambda m: m.group(1) + entry + ",", s)
        if s2 == s:
            print("WARN: NEWS array not found")
        else:
            write(p, s2)
            print("app.js NEWS entry added")

    # sitemap
    p = os.path.join(root, "sitemap.xml")
    s = read(p)
    line = f'<url><loc>{url}</loc><lastmod>{published[:10]}</lastmod></url>\n</urlset>'
    s2 = sub1(r"</urlset>", line, s)
    write(p, s2)
    print("sitemap line added")

    # keep archive index, homepage grids and section pages in step with every publish
    import subprocess
    share = "/home/sandbox/share3aref"
    chain = [os.path.join(root, "tools", "archive.py"),
             os.path.join(share, "rebuild_sections.py"),
             os.path.join(share, "section_pages.py"),
             os.path.join(share, "news_index.py")]
    for script in chain:
        if not os.path.exists(script):
            print("WARN: missing", script)
            continue
        r = subprocess.run([sys.executable, script], cwd=root, capture_output=True, text=True)
        out = (r.stdout or "").strip().replace("\n", " | ")
        print(("OK   " if r.returncode == 0 else "FAIL ") + os.path.basename(script) + (": " + out if out else ""))


if __name__ == "__main__":
    main()
