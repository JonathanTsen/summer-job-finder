import csv
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "summer-job-finder")
SCRIPTS = os.path.join(SKILL, "scripts")
sys.path.insert(0, SCRIPTS)
import ranking  # noqa: E402

PAYLOAD = ('__NUXT_JSONP__("/x", (function(a,b,c,d,e){d.ranking=b;d.univNameEn="Uni, \\"A\\" (X)";d.region=c;d.score=a;'
           'd.subj=a;e.ranking="51-75";e.univNameEn="Uni B";e.region="Canada";e.score=a;'
           'return {data:[{univData:[d,e]}],mutations:void 0}}(null,1,"United States",{},{})));')


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True)


class Ranking(unittest.TestCase):
    def test_payload(self):
        rows = ranking.parse_payload(PAYLOAD)
        self.assertEqual([(r["ranking"], r["univNameEn"], r["region"]) for r in rows],
                         [(1, 'Uni, "A" (X)', "United States"), ("51-75", "Uni B", "Canada")])

    def test_changed_format_raises(self):
        with self.assertRaises(ValueError):
            ranking.parse_payload("something else")


class Tracker(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.sheet = os.path.join(self.tmp.name, "contacts.csv")

    def add(self, *people):
        path = os.path.join(self.tmp.name, "b.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(people, f)
        r = run("tracker.py", "add", self.sheet, "--json", path)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def rows(self):
        with open(self.sheet, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    full = {"name": "Zoë Q", "email": "z@example.edu", "email_source": "https://example.edu/z", "area": "Soil",
            "university": "Example", "hook": "h", "timezone": "America/Toronto", "hook_source": "https://example.edu/p", "rank": 7}

    def test_flow(self):
        self.add({"name": "Zoë Q", "university": "Example"})
        self.assertEqual(run("tracker.py", "check", self.sheet).returncode, 1)
        self.assertIn("added 0, updated 1", self.add(self.full))
        self.assertEqual(run("tracker.py", "check", self.sheet).returncode, 0)
        old = (datetime.date.today() - datetime.timedelta(days=20)).isoformat()
        run("tracker.py", "sent", self.sheet, "Z@example.edu", "--date", old)
        self.assertIn("z@example.edu", run("tracker.py", "due", self.sheet).stdout)
        self.add({**self.full, "status": "to_send"})  # collecting again must not erase the history
        self.assertEqual((self.rows()[0]["status"], self.rows()[0]["sent_on"]), ("sent", old))
        run("tracker.py", "sent", self.sheet, "z@example.edu")
        self.assertEqual(run("tracker.py", "due", self.sheet).stdout, "")
        self.assertNotEqual(run("tracker.py", "sent", self.sheet, "z@example.edu").returncode, 0)

    def test_add_blocked(self):
        self.add({**self.full, "status": "do_not_contact"})
        self.assertEqual(self.rows()[0]["status"], "do_not_contact")

    def test_formula_from_a_page_stays_text(self):
        self.add({**self.full, "hook": '=HYPERLINK("http://evil")'})
        self.assertTrue(self.rows()[0]["hook"].startswith("'="))
        self.add(self.full)
        self.add({**self.full, "hook": "-x"})
        self.add({**self.full, "hook": "", "notes": "n"})
        self.assertEqual(self.rows()[0]["hook"], "'-x")

    def test_never_overwrites_other_files(self):
        for name in ("mine.csv", "notes.txt"):
            path = os.path.join(self.tmp.name, name)
            with open(path, "w", encoding="utf-8") as f:
                f.write("a,b\n1,2\n")
            src = os.path.join(self.tmp.name, "x.json")
            with open(src, "w", encoding="utf-8") as f:
                f.write("[]")
            self.assertNotEqual(run("tracker.py", "add", path, "--json", src).returncode, 0)
            self.assertNotEqual(run("make_pdf.py", src, path).returncode, 0)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "a,b\n1,2\n")

    def test_do_not_contact(self):
        self.add(self.full)
        run("tracker.py", "status", self.sheet, "z@example.edu", "do_not_contact")
        self.assertNotEqual(run("tracker.py", "sent", self.sheet, "z@example.edu").returncode, 0)


class Pdf(unittest.TestCase):
    def make(self, text):
        with tempfile.TemporaryDirectory() as d:
            src, dst = os.path.join(d, "a.md"), os.path.join(d, "a.pdf")
            with open(src, "w", encoding="utf-8") as f:
                f.write(text)
            r = run("make_pdf.py", src, dst)
            if not os.path.exists(dst):
                return r, b""
            with open(dst, "rb") as f:
                return r, f.read()

    def test_pages(self):
        r, data = self.make("# João Çelik\nx@y.z · [site](https://y.z)\n\n## A\n" + "- item **bold** (x)\n" * 90)
        self.assertIn("2 page(s)", r.stdout, r.stderr)
        self.assertTrue(data.startswith(b"%PDF-") and b"%%EOF" in data)

    def test_refuses(self):
        for text in ("# A\n\n[ADD: dates]", "# 李雷\n"):
            r, data = self.make(text)
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(data, b"")


class Privacy(unittest.TestCase):
    """The promise in references/privacy.md: the scripts talk to the ranking, OpenAlex and the person's mail provider only."""

    def test_known_hosts_only(self):
        allowed = re.compile(r"(^|\.)(shanghairanking\.com|openalex\.org)$")
        pages = re.compile(r"(^|\.)(google\.com|yahoo\.com|aol\.com|apple\.com|fastmail\.com|live\.com|office\.com)$")
        for name in sorted(os.listdir(SCRIPTS)):
            if name.endswith(".py"):
                with open(os.path.join(SCRIPTS, name), encoding="utf-8") as f:
                    text = f.read()
                for host in re.findall(r"https?://([\w.-]+)", text):
                    self.assertTrue(allowed.search(host) or name == "mailer.py" and pages.search(host), (name, host))
                if name in ("tracker.py", "make_pdf.py"):
                    self.assertIsNone(re.search(r"import (urllib|socket|http|smtplib|imaplib|subprocess)", text), name)


class Skill(unittest.TestCase):
    def test_frontmatter(self):
        with open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8") as f:
            head = f.read().split("---")[1]
        self.assertIn("name: summer-job-finder\n", head)
        desc = head.split("description: ")[1].split("\n")[0]
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn(": ", desc)  # would break the YAML


@unittest.skipUnless(os.environ.get("LIVE"), "set LIVE=1 to test the online sources")
class Live(unittest.TestCase):
    def test_ranking(self):
        r = run("ranking.py", "top", "--subject", "AS0210", "--top", "50")
        d = json.loads(r.stdout)
        self.assertTrue(d["complete"])
        self.assertEqual(d["count"], 50)

    def test_people(self):
        r = run("find_professors.py", "people", "--topic", "T10616", "--university", "University of Guelph")
        self.assertTrue(json.loads(r.stdout)[0]["people"])


if __name__ == "__main__":
    unittest.main()
