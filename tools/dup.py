#!/usr/bin/env python3
"""Dupe check against stories.json.

usage: dup.py "نص العنوان أو الفكرة" [--last N] [--top K]
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HERE, "stories.json")
AR = "\u0627\u0644\u0623\u0625\u0622\u0649\u0626\u0624"
NORM = str.maketrans({c: "\u0627" for c in AR})
STOP = set(
    """في من على الى إلى عن مع ان أن إن هذا هذه ذلك التي الذي اليوم امس أمس غدا بعد قبل بين قال قالت
مصر الحكومة وزير وزارة محافظ قرار قرر تمت تم وتم كما لكن حيث وهو وهي ايضا أيضًا خلال بسبب ضد حول منذ حتى
الاول الأولى الثاني الثانية الثالث الثالثة مليون الف ألف مليار جنيه دولار""".split()
)


def toks(s):
    s = (s or "").translate(NORM)
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)
    s = re.sub(r"[^\w\u0600-\u06FF]+", " ", s)
    return {w for w in s.split() if len(w) > 2 and w not in STOP}


def load_stories(path=None):
    return json.load(open(path or ST, encoding="utf-8"))


def score(qtext, stories, top=6):
    """Return (query_tokens, [(score, cov, story), ...]) for a free-text query."""
    qt = toks(qtext)
    scored = []
    for s in stories:
        st = toks(s["title"]) | toks(s.get("lead", ""))
        if not st:
            continue
        inter = qt & st
        j = len(inter) / max(1, len(qt | st))
        cov = len(inter) / max(1, len(qt))
        scored.append((max(j, cov * 0.9), cov, s))
    scored.sort(key=lambda t: -t[0])
    return qt, scored[:top]


def main():
    args = sys.argv[1:]
    last = 0
    top = 6
    q = []
    i = 0
    while i < len(args):
        if args[i] == "--last":
            last = int(args[i + 1])
            i += 2
        elif args[i] == "--top":
            top = int(args[i + 1])
            i += 2
        else:
            q.append(args[i])
            i += 1
    stories = json.load(open(ST, encoding="utf-8"))
    if last:
        for s in stories[:last]:
            print(f"{s.get('published','')[:10]} | {s['slug']} | {s['title']}")
        return
    if not q:
        print(__doc__)
        return
    qt = toks(" ".join(q))
    scored = []
    for s in stories:
        st = toks(s["title"]) | toks(s["lead"])
        if not st:
            continue
        inter = qt & st
        j = len(inter) / max(1, len(qt | st))
        cov = len(inter) / max(1, len(qt))
        scored.append((max(j, cov * 0.9), cov, s))
    scored.sort(key=lambda t: -t[0])
    print("query tokens:", len(qt))
    for score, cov, s in scored[:top]:
        if score < 0.12:
            break
        print(f"{score:.2f} cov={cov:.2f} | {s.get('published','')[:10]} | {s['slug']}\n     {s['title']}")
        print(f"     src: {s.get('source_url','')}")


if __name__ == "__main__":
    main()
