#!/usr/bin/env python3
"""List active researchers by topic and university with OpenAlex (free).

  find_professors.py topics "computer vision agriculture"
  find_professors.py people --topic T10320 --university "University of Toronto" --university "ETH Zurich" [--csv out.csv]

These are CANDIDATES. OpenAlex knows neither job titles nor emails, and affiliations can be old:
confirm each person on the university's own page before adding them to the contact list.
Optional: OPENALEX_API_KEY in the environment raises the free daily limit. Standard library only.
"""
import argparse
import csv
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.openalex.org/"


def get(path, **params):
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    url = API + path + "?" + urllib.parse.urlencode(params, safe=":,|")
    for wait in (1, 3, None):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "summer-job-finder/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or wait is None:
                hint = " (daily free limit: set OPENALEX_API_KEY or continue with web search)" if e.code == 429 else ""
                raise RuntimeError(f"OpenAlex answered {e.code}{hint}") from None
            time.sleep(wait)


def short(url):
    return url.rsplit("/", 1)[-1]


def people(topics, university, per, min_h, since):
    found = get("institutions", search=university, per_page=3, select="id,display_name,country_code")["results"]
    if not found:
        return {"university": university, "error": "not found in OpenAlex; use its faculty page directly"}
    inst = found[0]
    iid, topic = short(inst["id"]), "|".join(topics)
    groups = get("works", filter=f"topics.id:{topic},authorships.institutions.id:{iid},from_publication_date:{since}",
                 group_by="authorships.author.id", per_page=100)["group_by"]
    recent = {short(g["key"]): g["count"] for g in groups if "/A" in g["key"]}
    out = []
    ids = list(recent)
    for i in range(0, len(ids), 50):
        # Co-authors from other places come along in the works, so keep only people based here.
        res = get("authors", filter=f"ids.openalex:{'|'.join(ids[i:i + 50])},last_known_institutions.id:{iid}",
                  per_page=50, select="id,display_name,works_count,summary_stats,orcid,topics")["results"]
        for a in res:
            h = a["summary_stats"]["h_index"]
            if h >= min_h:
                out.append({"name": a["display_name"], "university": inst["display_name"],
                            "country": inst["country_code"], "recent_works_on_topic": recent[short(a["id"])],
                            "h_index": h, "topics": "; ".join(t["display_name"] for t in a["topics"][:3]),
                            "orcid": a["orcid"], "openalex": a["id"]})
    out.sort(key=lambda p: (-p["recent_works_on_topic"], -p["h_index"]))
    return {"university": university, "matched_as": inst["display_name"], "people": out[:per]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("topics")
    t.add_argument("query")
    p = sub.add_parser("people")
    p.add_argument("--topic", action="append", required=True, help="topic id, repeatable")
    p.add_argument("--university", action="append", required=True, help="repeatable")
    p.add_argument("--per-university", type=int, default=10)
    p.add_argument("--min-h", type=int, default=10, help="rough filter to leave out students (default 10)")
    p.add_argument("--years", type=int, default=2, help="how recent the work must be")
    p.add_argument("--csv")
    a = ap.parse_args()
    if a.cmd == "topics":
        for r in get("topics", search=a.query, per_page=15, select="id,display_name,description,field")["results"]:
            print(short(r["id"]), "|", r["display_name"], "|", r["field"]["display_name"], "|",
                  (r.get("description") or "")[:140])
        return
    since = (datetime.date.today() - datetime.timedelta(days=365 * a.years)).isoformat()

    def one(u):
        try:
            return people(a.topic, u, a.per_university, a.min_h, since)
        except (RuntimeError, OSError) as e:
            return {"university": u, "error": str(e)}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, a.university))
    if a.csv:
        rows = [q for r in res for q in r.get("people", [])]
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, ["name", "university", "country", "recent_works_on_topic", "h_index", "topics",
                                   "orcid", "openalex"])
            w.writeheader()
            w.writerows(rows)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if any("error" in r for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
