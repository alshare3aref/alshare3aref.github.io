#!/usr/bin/env python3
"""Board helper for alshare3aref.github.io (matches.html + matches_live.json).

usage:
  python3 tools/board.py status
  python3 tools/board.py check
  python3 tools/board.py set --id ID --status live|final [--score "2-1"] [--min 63]
                             [--phase "الشوط الثاني"] [--asof 2026-12-06T19:30:00+02:00]
                             [--note "هدف 30"]

set updates matches_live.json (the file live.js polls every 30s) and the matching
<div class="mc ..." data-id="ID"> card in matches.html, so the static page and the
live feed agree. Finals need two sources; never invent minutes or scorers.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "matches.html")
LIVE = os.path.join(ROOT, "matches_live.json")

STATUS_TEXT = {"live": "مباشر", "final": "انتهت"}


def load():
    return json.load(open(LIVE, encoding="utf-8"))


def card_block(page, mid):
    """Return (start, end) of the balanced <div> holding data-id="mid"."""
    i = page.find('data-id="%s"' % mid)
    if i < 0:
        return None
    start = page.rfind("<div", 0, i)
    if start < 0:
        return None
    depth = 0
    pos = start
    while pos < len(page):
        nxt_open = page.find("<div", pos + 1)
        nxt_close = page.find("</div>", pos + 1)
        if nxt_close < 0:
            return None
        if 0 <= nxt_open < nxt_close:
            depth += 1
            pos = nxt_open
        else:
            if depth == 0:
                return (start, nxt_close + len("</div>"))
            depth -= 1
            pos = nxt_close
    return None


def asof_txt(iso):
    m = re.search(r"T(\d{2}):(\d{2})", iso or "")
    if not m:
        return ""
    h, mi = int(m.group(1)), m.group(2)
    suffix = "ص" if h < 12 else "م"
    h12 = h % 12 or 12
    return "آخر تأكيد: %d:%s %s" % (h12, mi, suffix)


def cmd_status():
    d = load()
    print("updated:", d.get("updated"))
    for m in d["matches"]:
        print("%-10s %-9s %-6s %-8s %s" % (m["id"], m["status"], m.get("score", ""), m.get("min", ""), m.get("note", "")[:60]))


def cmd_check():
    d = load()
    page = open(HTML, encoding="utf-8").read()
    ids_json = [m["id"] for m in d["matches"]]
    ok = True
    for m in d["matches"]:
        blk = card_block(page, m["id"])
        if not blk:
            print("MISSING card for", m["id"], m["status"])
            ok = False
            continue
        frag = page[blk[0]:blk[1]]
        st = re.search(r'data-st="([^"]*)"', frag)
        if not st or st.group(1) != m["status"]:
            print("MISMATCH status", m["id"], st.group(1) if st else "?", "!=", m["status"])
            ok = False
        if m["status"] == "final" and m.get("score") and ('>%s<' % m["score"]) not in frag:
            print("MISMATCH score", m["id"], m["score"])
            ok = False
    extra = [i for i in re.findall(r'data-id="([^"]+)"', page) if i not in ids_json]
    if extra:
        print("cards without json entry:", extra)
        ok = False
    print("check:", "OK" if ok else "PROBLEMS")


def cmd_set(opts):
    mid = opts["id"]
    status = opts["status"]
    d = load()
    entry = next((m for m in d["matches"] if m["id"] == mid), None)
    if entry is None:
        print("no json entry for", mid)
        return 1
    entry["status"] = status
    for k in ("score", "min", "phase", "asof", "note"):
        if k in opts:
            entry[k] = opts[k]
    entry["asof_txt"] = asof_txt(entry.get("asof", ""))
    d["updated"] = opts.get("updated") or d.get("updated", "")
    json.dump(d, open(LIVE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    page = open(HTML, encoding="utf-8").read()
    blk = card_block(page, mid)
    if not blk:
        print("no html card for", mid, "- json updated only")
        return 1
    frag = page[blk[0]:blk[1]]
    new = frag
    new = re.sub(r'data-st="[^"]*"', 'data-st="%s"' % status, new, count=1)
    new = re.sub(r'data-min="[^"]*"', 'data-min="%s"' % entry.get("min", ""), new, count=1)
    new = re.sub(r'data-phase="[^"]*"', 'data-phase="%s"' % entry.get("phase", ""), new, count=1)
    new = re.sub(r'data-asof="[^"]*"', 'data-asof="%s"' % entry.get("asof", ""), new, count=1)
    new = re.sub(r'class="mc [^"]*"', 'class="mc %s"' % status, new, count=1)
    if status in STATUS_TEXT:
        cls = {'live': 'live', 'final': 'fin', 'up': 'up'}.get(status, 'up')
        new = re.sub(r'<span class="mc-st[^"]*">[^<]*</span>',
                     '<span class="mc-st %s">%s</span>' % (cls, STATUS_TEXT[status]), new, count=1)
    score = entry.get("score", "")
    if score:
        if 'class="mc-sc"' in new:
            new = re.sub(r'(<span class="mc-sc">)[^<]*(</span>)', r'\g<1>%s\g<2>' % score, new, count=1)
        else:
            m = re.search(r'(<span class="mc-t">[^<]*</span>)(<span class="mc-kick">[^<]*</span>)?', new)
            if m:
                ins = m.group(0) + '<span class="mc-sc">%s</span>' % score
                new = new.replace(m.group(0), ins, 1)
    note = entry.get("note", "")
    if note:
        if 'class="mc-extra"' in new:
            new = re.sub(r'(<span class="mc-extra">)[^<]*(</span>)', lambda m: m.group(1) + note + m.group(2), new, count=1)
        else:
            new = new.replace("</div></div>", '</div><div class="mc-note"><span class="mc-extra">%s</span></div></div>' % note, 1)
    page = page[:blk[0]] + new + page[blk[1]:]
    if opts.get("updated"):
        page = re.sub(r'(<p class="updated">)[^<]*(</p>)',
                      lambda m: m.group(1) + 'آخر تحديث: ' + opts["updated"] + m.group(2), page, count=1)
    open(HTML, "w", encoding="utf-8").write(page)
    print("updated", mid, "->", status, score, entry.get("min", ""), entry.get("asof_txt", ""))
    return 0


def main():
    args = sys.argv[1:]
    if not args or args[0] == "status":
        cmd_status()
        return 0
    if args[0] == "check":
        cmd_check()
        return 0
    if args[0] == "set":
        opts = {}
        i = 1
        while i < len(args):
            k = args[i].lstrip("-")
            v = args[i + 1] if i + 1 < len(args) else ""
            opts[k] = v
            i += 2
        if "id" not in opts or "status" not in opts:
            print(__doc__)
            return 2
        return cmd_set(opts)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
