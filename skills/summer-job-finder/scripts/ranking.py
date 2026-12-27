#!/usr/bin/env python3
"""Pull a university ranking by subject from ShanghaiRanking GRAS (live, no key).

  ranking.py subjects [--search computer]
  ranking.py top --subject AS0210 --top 50 [--country "Canada" --country "Germany"] [--csv out.csv]

The newest published edition is used unless --year is given. Standard library only.
"""
import argparse
import csv
import datetime
import html
import json
import re
import sys
import urllib.error
import urllib.request

BASE = "https://www.shanghairanking.com"
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[{}\[\](),]|[^{}\[\](),"]+')


def fetch(url):
    # A plain client name matters: to browser names the CDN may answer in brotli, which stdlib cannot read.
    req = urllib.request.Request(url, headers={"User-Agent": "summer-job-finder/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def split_args(text):
    """Split a JS argument list on its top-level commas."""
    out, cur, depth = [], "", 0
    for tok in TOKEN.findall(text):
        if tok == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
            continue
        depth += (tok in "{[(") - (tok in "}])") if len(tok) == 1 else 0
        cur += tok
    out.append(cur.strip())
    return out


def parse_payload(js):
    """Read the ranking rows of a Nuxt payload: (function(a,b){x.ranking=a;...}(1,"USA"))."""
    start = js.index("(function(") + len("(function(")
    names = js[start:js.index(")", start)].split(",")
    args = split_args(js[js.rindex("}}(") + 3:js.rindex(")));")])
    env = dict(zip(names, args))

    def val(raw):
        raw = env.get(raw, raw)
        try:
            return json.loads(raw)
        except ValueError:
            return None

    field = re.compile(r'(?:([\w$]+)\.|[{,])(ranking|univNameEn|region|score)[:=]("(?:[^"\\]|\\.)*"|[^;,}]+)')
    rows, cur, last = [], None, None
    for m in field.finditer(js, js.index("{", start)):
        obj, key, raw = m.groups()
        # A new object starts when its variable changes, or when a key repeats in object literals.
        if cur is None or obj != last or key in cur:
            cur = {}
            rows.append(cur)
        last = obj
        cur[key] = val(raw)
    rows = [r for r in rows if r.get("univNameEn") and r.get("ranking") is not None]
    if not rows:
        raise ValueError("payload format changed")
    return rows


def parse_table(page):
    """Fallback: the HTML itself carries only the first page (about 30 rows)."""
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        rank = re.search(r'class="ranking[^"]*"[^>]*>\s*([\d-]+)', tr)
        name = re.search(r'class="univ-name"[^>]*>(.*?)<', tr, re.S)
        loc = re.search(r'class="location"[^>]*>(?:<img[^>]*>)?(.*?)<', tr, re.S)
        if rank and name:
            out.append({"ranking": rank[1], "univNameEn": html.unescape(name[1]).strip(),
                        "region": html.unescape(loc[1]).strip() if loc else None, "score": None})
    return out


def subjects(year):
    page = fetch(f"{BASE}/rankings/gras/{year}")
    pairs = re.findall(r'href="/rankings/gras/\d+/([AR]S\d+)"[^>]*>(?:<span[^>]*>)?([^<]+)', page)
    return {code: html.unescape(name).strip() for code, name in pairs}


def resolve_year(year):
    if year:
        return year, subjects(year)
    now = datetime.date.today().year
    for y in (now, now - 1, now - 2):
        try:
            subs = subjects(y)
        except urllib.error.HTTPError:
            continue
        if subs:
            return y, subs
    sys.exit("Could not find a published edition. Pull another ranking by web search instead.")


def low(rank):
    return int(re.match(r"\d+", str(rank))[0])


def ranking(year, code):
    url = f"{BASE}/rankings/gras/{year}/{code}"
    page = fetch(url)
    m = re.search(r'/_nuxt/static/[^"]*/payload\.js', page)
    try:
        if not m:
            raise ValueError("payload link missing")
        rows = parse_payload(fetch(BASE + m[0]))
        complete = True
    except Exception as e:  # the site changed: say so and keep what the page shows
        print(f"WARNING: full list unavailable ({e}); only the first page was read.", file=sys.stderr)
        rows, complete = parse_table(page), False
    if not rows:
        sys.exit(f"No rows found at {url}. Pull another ranking by web search instead.")
    rows = [{"rank": str(r["ranking"]), "university": r["univNameEn"], "country": r.get("region"),
             "score": r.get("score")} for r in rows]
    rows = list({(r["rank"], r["university"]): r for r in rows}.values())  # the payload repeats rows
    rows.sort(key=lambda r: low(r["rank"]))
    return url, rows, complete


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("subjects")
    s.add_argument("--search", default="")
    s.add_argument("--year", type=int)
    t = sub.add_parser("top")
    t.add_argument("--subject", required=True, help="code from `subjects`, e.g. AS0210")
    t.add_argument("--top", type=int, default=50)
    t.add_argument("--from-rank", type=int, default=1, help="skip the hardest ones, e.g. 20")
    t.add_argument("--country", action="append", default=[], help="English name as listed; repeatable")
    t.add_argument("--year", type=int)
    t.add_argument("--csv")
    a = ap.parse_args()
    year, subs = resolve_year(a.year)
    if a.cmd == "subjects":
        for code, name in subs.items():
            if a.search.lower() in name.lower():
                print(code, name)
        return
    if a.subject not in subs:
        sys.exit(f"{a.subject} is not in the {year} edition. Run: ranking.py subjects")
    url, rows, complete = ranking(year, a.subject)
    if a.country:
        want = {c.lower() for c in a.country}
        unknown = want - {(r["country"] or "").lower() for r in rows}
        if unknown:
            names = ", ".join(sorted({r["country"] for r in rows if r["country"]}))
            print(f"WARNING: no match for {', '.join(sorted(unknown))}. Countries here: {names}", file=sys.stderr)
        rows = [r for r in rows if (r["country"] or "").lower() in want]
    rows = [r for r in rows if low(r["rank"]) >= a.from_rank][:a.top]
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, ["rank", "university", "country", "score"])
            w.writeheader()
            w.writerows(rows)
    print(json.dumps({"source": url, "edition": year, "subject": subs[a.subject], "complete": complete,
                      "count": len(rows), "universities": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
