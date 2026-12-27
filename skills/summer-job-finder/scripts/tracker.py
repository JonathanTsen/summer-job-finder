#!/usr/bin/env python3
"""Keep the contact sheet (contacts.csv, opens in Excel / Google Sheets).

  tracker.py add contacts.csv --json people.json     add or complete contacts (a list of objects)
  tracker.py check contacts.csv                      problems to fix before sending
  tracker.py sent contacts.csv EMAIL [--date YYYY-MM-DD]
  tracker.py status contacts.csv EMAIL replied|interview|accepted|rejected|bounced|do_not_contact [--note "..."]
  tracker.py unlock contacts.csv EMAIL               after checking in Sent that a doubtful send did NOT go out
  tracker.py due contacts.csv [--days 18]            who gets the single follow-up now
  tracker.py summary contacts.csv

Standard library only.
"""
import argparse
import collections
import csv
import datetime
import json
import os
import re
import sys

FIELDS = ["name", "email", "email_source", "website", "area", "lab", "university", "country", "rank", "wave",
          "hook", "hook_source", "timezone", "status", "sent_on", "followup_on", "reply_on", "notes", "sending",
          "message_id", "seen_ids", "added_on"]
HISTORY = ("status", "sent_on", "followup_on", "reply_on", "sending", "message_id", "seen_ids", "added_on")
STATUSES = ["to_send", "sent", "followed_up", "replied", "interview", "accepted", "rejected", "bounced", "do_not_contact"]
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def load(path):
    if not path.lower().endswith(".csv"):
        sys.exit("The sheet must be a .csv file")
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not {"name", "email", "status"} <= set(reader.fieldnames or []):
            sys.exit(f"{path} is not a contact sheet of this skill. It was left as it is.")
        return [{k: unguard(r.get(k) or "") for k in FIELDS} for r in reader]


def guard(text):
    """Text copied from a web page must not become a formula when the sheet is opened in Excel."""
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def unguard(text):
    return text[1:] if text[:1] == "'" and text[1:2] in ("=", "+", "-", "@", "\t", "\r") else text


def save(path, rows):
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # readable only by this user
    with os.fdopen(fd, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows({k: guard(v) for k, v in r.items()} for r in rows)
    os.replace(tmp, path)


def key(r):
    return r["email"].lower() or f"{r['name']}|{r['university']}".lower()


def problems(r):
    out = []
    if not r["name"]:
        out.append("no name")
    if not EMAIL.match(r["email"]):
        out.append("no valid email")
    if not r["email_source"].startswith("http"):
        out.append("no page where the email was read")
    if not r["area"]:
        out.append("no area (needed in the subject line)")
    if not r["hook"] or not r["hook_source"].startswith("http"):
        out.append("no specific hook with its source")
    if not r["timezone"]:
        out.append("no timezone (IANA name, e.g. America/Toronto)")
    return out


def add_note(r, text):
    r["notes"] = (r["notes"] + " | " + text).strip(" |")


def mark_sent(r, day, message_id=""):
    """Record one email that went out. False when no further email should go to this person."""
    if r["status"] == "to_send":
        r["status"], r["sent_on"] = "sent", day
        r["message_id"] = message_id
    elif r["status"] == "sent":
        r["status"], r["followup_on"] = "followed_up", day
    else:
        return False
    r["sending"] = ""
    return True


def find(rows, email):
    for r in rows:
        if r["email"].lower() == email.lower():
            return r
    sys.exit(f"{email} is not in the sheet")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name):
        c = sub.add_parser(name)
        c.add_argument("sheet")
        return c

    cmd("add").add_argument("--json", required=True)
    cmd("check")
    s = cmd("sent")
    s.add_argument("email")
    s.add_argument("--date", type=datetime.date.fromisoformat, default=datetime.date.today())
    s = cmd("status")
    s.add_argument("email")
    s.add_argument("value", choices=STATUSES[3:])
    s.add_argument("--note", default="")
    cmd("unlock").add_argument("email")
    cmd("due").add_argument("--days", type=int, default=18)
    cmd("summary")
    a = ap.parse_args()
    if a.cmd != "add" and not os.path.exists(a.sheet):
        sys.exit(f"{a.sheet} does not exist")
    rows = load(a.sheet)

    if a.cmd == "add":
        with open(a.json, encoding="utf-8") as f:
            new = json.load(f)
        added = updated = 0
        for n in new:
            blocked = n.get("status") == "do_not_contact"
            n = {k: str(n.get(k) if n.get(k) is not None else "").strip() for k in FIELDS}
            same = [r for r in rows if key(r) == key(n) or
                    (not (r["email"] and n["email"]) and r["name"].lower() == n["name"].lower()
                     and r["university"].lower() == n["university"].lower())]
            if same:  # fill what changed, never the sending history
                for k in FIELDS:
                    if n[k] and k not in HISTORY:
                        same[0][k] = n[k]
                if blocked:
                    same[0]["status"] = "do_not_contact"
                updated += 1
            else:
                n.update({k: "" for k in HISTORY})
                n["added_on"] = datetime.date.today().isoformat()
                n["status"] = "do_not_contact" if blocked else "to_send"
                rows.append(n)
                added += 1
        save(a.sheet, rows)
        print(f"added {added}, updated {updated}, total {len(rows)}")
    elif a.cmd == "check":
        bad = [(r, problems(r)) for r in rows if r["status"] == "to_send"]
        for r, p in bad:
            if p:
                print(f"{r['name'] or '?'} ({r['university']}): {'; '.join(p)}")
        ready = sum(1 for _, p in bad if not p)
        print(f"{ready} ready, {len(bad) - ready} incomplete")
        sys.exit(1 if ready < len(bad) else 0)
    elif a.cmd == "sent":
        r, day = find(rows, a.email), a.date.isoformat()
        if not mark_sent(r, day):
            sys.exit(f"{a.email} is '{r['status']}': no further email should go out")
        save(a.sheet, rows)
        print(r["name"], r["status"])
    elif a.cmd == "status":
        r = find(rows, a.email)
        r["status"] = a.value
        if a.note:
            add_note(r, a.note)
        save(a.sheet, rows)
        print(r["name"], r["status"])
    elif a.cmd == "unlock":
        r = find(rows, a.email)
        r["sending"] = ""
        save(a.sheet, rows)
        print(r["name"], r["status"])
    elif a.cmd == "due":
        limit = datetime.date.today() - datetime.timedelta(days=a.days)
        for r in rows:
            if r["status"] == "sent" and r["sent_on"] and datetime.date.fromisoformat(r["sent_on"]) <= limit:
                print(f"{r['email']} | {r['name']} | {r['university']} | sent {r['sent_on']}")
    else:
        count = collections.Counter(r["status"] for r in rows)
        doubt = [r["email"] for r in rows if r["sending"]]
        if doubt:
            print("Check in the Sent folder whether these went out:", ", ".join(doubt))
        print(", ".join(f"{s}: {count[s]}" for s in STATUSES if count[s]) or "empty")


if __name__ == "__main__":
    main()
