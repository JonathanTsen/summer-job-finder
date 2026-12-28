"""Mailer tests. The ones that need a mail server use GreenMail on this machine; nothing leaves it:

  docker run -d --rm --name sj-mail -p 127.0.0.1:3465:3465 -p 127.0.0.1:3993:3993 greenmail/standalone:2.1.3
  MAIL=1 python3 -m unittest tests/test_mailer.py
"""
import contextlib
import datetime
import email.message
import io
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import tempfile
import unittest
import uuid
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "summer-job-finder", "scripts"))
import closed_days  # noqa: E402
import mailer  # noqa: E402
import tracker  # noqa: E402


def cli(*args):
    """Runs mailer.py; returns (output, error message or None)."""
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["mailer.py", *args]), contextlib.redirect_stdout(out):
        try:
            mailer.main()
        except SystemExit as e:
            return out.getvalue(), str(e)
    return out.getvalue(), None


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        p = mock.patch.object(mailer, "person_confirms", return_value=True)
        self.confirm = p.start()
        self.addCleanup(p.stop)
        self.sheet = os.path.join(self.dir, "contacts.csv")
        self.tag = uuid.uuid4().hex[:6]
        with open(os.path.join(self.dir, "cv.pdf"), "wb") as f:
            f.write(b"%PDF-1.4\n1 0 obj<</Type/Page>>endobj\n%%EOF\n")
        self.names = ["Ann Alpha", "Bob Beta", "Çelia Gämma"]
        self.mails = [f"p{i}-{self.tag}@uni.test" for i in range(3)]
        rows = []
        for n, m in zip(self.names, self.mails):
            r = dict.fromkeys(tracker.FIELDS, "")
            r.update(name=n, email=m, university="Uni", status="to_send", timezone="America/Toronto")
            rows.append(r)
        tracker.save(self.sheet, rows)
        self.files = [self.write(i) for i in range(3)]

    def write(self, i, body="My work — ação.", extra="", name=None):
        path = os.path.join(self.dir, name or f"{i}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"**To:** {self.mails[i]}\nSubject: Summer Job Opportunity: Research in Soil é\n"
                    f"Attachments: cv.pdf\n{extra}\nDear Professor {self.names[i].split()[-1]},\n\n{body}\n")
        return path

    def row(self, i):
        return tracker.load(self.sheet)[i]

    def code(self, *files):
        out, err = cli("preview", self.sheet, *files)
        self.assertIsNone(err, out)
        return re.search(r"code: (\w+)", out)[1]


class Offline(Base):
    def test_blocks_mistakes(self):
        for change, word in (({"body": "I did [ADD: what]"}, "placeholder"), ({"extra": "Type: follow-up\n"}, "follow-up")):
            out, err = cli("preview", self.sheet, self.write(0, **change))
            self.assertIn(word, out)
            self.assertTrue(err)
        with open(self.files[0], "w", encoding="utf-8") as f:
            f.write(f"To: {self.mails[0]}\nSubject: S\nAttachments: other.pdf\n\nDear Professor Beta,\n")
        out, _ = cli("preview", self.sheet, self.files[0])
        self.assertIn("wrong professor", out)
        self.assertIn("attachment not found", out)

    def test_only_files_of_this_folder(self):
        with tempfile.TemporaryDirectory() as other:
            secret = os.path.join(other, "secret.pdf")
            with open(secret, "wb") as f:
                f.write(b"%PDF-1.4 /Page %%EOF")
            with open(self.files[0], encoding="utf-8") as f:
                text = f.read()
            for path in (secret, "contacts.csv", "../x.pdf"):
                with open(self.files[0], "w", encoding="utf-8") as f:
                    f.write(text.replace("cv.pdf", path))
                self.assertIn("inside the summer job folder", cli("preview", self.sheet, self.files[0])[0])

    def test_nothing_goes_out_without_the_window(self):
        self.confirm.return_value = False
        with mock.patch.object(mailer, "load_account", side_effect=AssertionError("must not get here")):
            _, err = cli("send", self.sheet, *self.files, "--me", "x@gmail.com", "--approved", self.code(*self.files))
        self.assertIn("did not confirm", err)

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_windows_password_and_window(self):
        secret = mailer.dpapi("sênha 1".encode(), True)
        self.assertNotIn(b"nha 1", secret)
        self.assertEqual(mailer.dpapi(secret, False).decode(), "sênha 1")
        # the real window, with a timer that types and clicks
        click = ("$k = New-Object Windows.Forms.Timer -Property @{Interval=1500}; $k.Add_Tick({ $k.Stop(); "
                 "if ($a[5]) { $t.Text = 'abç' }; "
                 "($f.Controls | Where-Object { $_.Text -eq $a[3] }).PerformClick() }); $k.Start()\n[void]$f.ShowDialog()")
        script = mailer.WINDOWS_WINDOW.replace("[void]$f.ShowDialog()", click)
        with mock.patch.object(mailer, "WINDOWS_WINDOW", script):
            self.assertEqual(mailer.show_window(["Olá\nção", "Não", "Página", "Conectar", "T"]), ("Conectar", "abç"))
            self.assertEqual(mailer.show_window(["Olá", "Não", "", "Enviar", "T"], field=False)[0], "Enviar")

    def test_broken_pdf(self):
        with open(os.path.join(self.dir, "cv.pdf"), "wb") as f:
            f.write(b"%PDF-1.4 test")
        self.assertIn("not a working PDF", cli("preview", self.sheet, self.files[0])[0])

    def test_approval_covers_text_and_attachment(self):
        code = self.code(*self.files)
        self.assertEqual(code, self.code(*reversed(self.files)))
        self.assertNotEqual(code, self.code(*self.files[:2]))
        with open(os.path.join(self.dir, "cv.pdf"), "ab") as f:
            f.write(b"changed")
        self.assertNotEqual(code, self.code(*self.files))
        _, err = cli("send", self.sheet, *self.files, "--me", "x@gmail.com", "--approved", code)
        self.assertIn("approval code", err)

    def test_compose_marks_and_never_repeats(self):
        code = self.code(*self.files)
        args = ("compose", self.sheet, self.files[2], "--batch", *self.files, "--service", "outlook", "--approved", code,
                "--any-time")
        out, err = cli(*args)
        self.assertIsNone(err)
        self.assertIn("outlook.live.com", out)
        self.assertIn("a%C3%A7%C3%A3o", out)
        self.assertTrue(self.row(2)["sending"])
        self.assertIn("was not confirmed", cli(*args)[0])

    def test_business_hours(self):
        class Night(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2027, 1, 5, 23, 0, tzinfo=tz)
        with mock.patch.object(mailer.datetime, "datetime", Night):
            self.assertFalse(mailer.local_time({"timezone": "Asia/Tokyo"})[0])
        self.assertFalse(mailer.local_time({"timezone": "Nowhere/X"})[0])

    def test_timezones_without_the_system_list(self):
        """As on Windows: no list in the system, no tzdata installed."""
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import mailer, zoneinfo; assert not zoneinfo.TZPATH; "
                "print([' there' in mailer.local_time({'timezone': z})[1] for z in ('America/Sao_Paulo', 'Asia/Tokyo')])")
        p = subprocess.run([sys.executable, "-c", code, os.path.dirname(mailer.__file__)], capture_output=True, text=True,
                           env={**os.environ, "PYTHONTZPATH": ""})
        self.assertEqual(p.stdout.strip(), "[True, True]", p.stderr)

    def test_holidays(self):
        days = {"United States": "2027-11-25 2027-11-26 2027-01-18", "Canadá": "2027-05-24", "UK": "2027-03-29",
                "Germany": "2027-05-17", "Japan": "2027-03-22", "France": "2027-07-14", "China": "2027-01-01"}
        for country, text in days.items():
            for day in text.split():
                self.assertTrue(closed_days.closed(country, datetime.date.fromisoformat(day)), (country, day))
        for country, day in (("United States", "2027-01-05"), ("China", "2026-12-28"), ("Nowhere", "2027-07-14")):
            self.assertEqual(closed_days.closed(country, datetime.date.fromisoformat(day)), "", (country, day))
        self.assertTrue(closed_days.closed("Nowhere", datetime.date(2026, 12, 28)))
        self.assertFalse(closed_days.known("Nowhere"))

    def test_next_slot(self):
        def slot(now, queued=None, country="United States", zone="America/Los_Angeles", closed=()):
            now = datetime.datetime.fromisoformat(now + "+00:00")
            queued = datetime.datetime.fromisoformat(queued + "+00:00") if queued else now
            got = mailer.next_slot({"timezone": zone, "country": country}, now, queued, closed)
            return "now" if got == now else f"{got:%Y-%m-%d %H:%M}"
        self.assertEqual(slot("2027-01-12T13:00"), "2027-01-12 08:00")  # 5 in the morning in California: wait for 8
        self.assertEqual(slot("2027-01-12T17:00"), "now")               # 9 there
        self.assertEqual(slot("2027-01-12T22:00"), "2027-01-13 08:00")  # 14 there: next morning
        self.assertEqual(slot("2027-01-12T22:00", "2027-01-11T22:00"), "now")  # but not if this morning was missed
        self.assertEqual(slot("2027-01-13T02:00", "2027-01-11T22:00"), "2027-01-13 08:00")
        self.assertEqual(slot("2027-01-15T22:00"), "2027-01-19 08:00")  # Friday, weekend, Martin Luther King Day
        self.assertEqual(slot("2026-12-28T17:00"), "2027-01-04 08:00")  # year-end break
        self.assertEqual(slot("2027-03-12T22:00"), "2027-03-15 08:00")  # the clocks change that weekend
        self.assertEqual(slot("2027-02-04T01:00", country="China", zone="Asia/Shanghai",
                              closed=[("china", "2027-02-04", "2027-02-12")]), "2027-02-15 08:00")
        self.assertIsNone(mailer.next_slot({"timezone": "Nowhere/X"}, mailer.utcnow(), mailer.utcnow()))

    def schedule(self, *files, extra=()):
        with mock.patch.object(mailer, "load_account"), mock.patch.object(mailer, "start_queue", return_value="started"):
            return cli("schedule", self.sheet, *files, "--me", "x@gmail.com", "--approved", self.code(*files), *extra)

    def test_schedule_needs_the_window_and_never_doubles(self):
        self.confirm.return_value = False
        self.assertIn("did not confirm", self.schedule(self.files[0])[1])
        self.assertEqual(mailer.read_jobs(self.sheet), [])
        self.confirm.return_value = True
        out, err = self.schedule(self.files[0], extra=("--closed", "Canada:2027-02-01:2027-02-02"))
        self.assertIsNone(err)
        self.assertIn("1 email(s) scheduled", out)
        self.assertIn("Already in the queue", self.schedule(*self.files)[1])
        with mock.patch.object(mailer, "start_queue", return_value="running"):
            self.assertIn(f"waiting {self.mails[0]}", cli("outbox", self.sheet)[0])
        self.assertIn("1 batch(es) cancelled", cli("outbox", self.sheet, "--cancel")[0])
        self.assertIn("Nothing is waiting", cli("outbox", self.sheet)[0])

    def test_queue_that_cannot_start_leaves_nothing_behind(self):
        with mock.patch.object(mailer, "load_account"), mock.patch.object(mailer, "start_queue", return_value=""):
            _, err = cli("schedule", self.sheet, self.files[0], "--me", "x@gmail.com", "--approved", self.code(self.files[0]))
        self.assertIn("nothing was scheduled", err)
        self.assertEqual(mailer.read_jobs(self.sheet), [])

    def test_scheduled_text_cannot_change(self):
        self.schedule(*self.files)
        self.write(0, body="Something else.")
        with mock.patch.object(mailer, "send_one", side_effect=AssertionError("must not send")):
            out, err = cli("work", self.sheet)
        self.assertIsNone(err)
        self.assertIn("changed after the approval", out)
        self.assertEqual(mailer.read_jobs(self.sheet), [])

    def run_queue(self, start, hours, on_sleep=lambda clock: None, send=None):
        """Runs the queue with a false clock. Returns the (time, address) of each email and the log."""
        clock, sent = [datetime.datetime.fromisoformat(start + "+00:00")], []
        end = clock[0] + datetime.timedelta(hours=hours)

        class Stop(Exception):
            pass

        def sleep(seconds):
            clock[0] += datetime.timedelta(seconds=seconds)
            on_sleep(clock)
            if clock[0] > end:
                raise Stop

        def one(sheet, acc, m, r):
            result = send(m) if send else "sent"
            if result == "sent":
                sent.append((f"{clock[0]:%d %H}", m["to"]))
                mailer.update(sheet, m["to"], lambda x: tracker.mark_sent(x, f"{clock[0]:%Y-%m-%d}"))
            return result, m["to"]
        out = io.StringIO()
        with mock.patch.object(mailer, "utcnow", lambda: clock[0]), mock.patch.object(mailer.time, "sleep", sleep), \
                mock.patch.object(mailer, "today", lambda: f"{clock[0]:%Y-%m-%d}"), \
                mock.patch.object(mailer, "load_account"), mock.patch.object(mailer, "sync_mailbox"), \
                mock.patch.object(mailer, "send_one", one), contextlib.redirect_stdout(out):
            with contextlib.suppress(Stop):
                mailer.work(mock.Mock(sheet=self.sheet))
        return sent, out.getvalue()

    def queue(self, queued, *files):
        self.schedule(*files)
        for j in mailer.read_jobs(self.sheet):
            path = j.pop("path")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({**j, "queued": queued + "+00:00"}, f)

    def places(self, *places):
        rows = tracker.load(self.sheet)
        for r, (country, zone) in zip(rows, places):
            r.update(country=country, timezone=zone)
        tracker.save(self.sheet, rows)

    def test_queue_sends_each_in_its_own_morning(self):
        self.places(("United States", "America/Los_Angeles"), ("Portugal", "Europe/Lisbon"), ("Japan", "Asia/Tokyo"))
        self.queue("2027-01-12T21:00", *self.files)  # a Tuesday
        sent, log = self.run_queue("2027-01-12T21:00", 48)
        self.assertEqual(sent, [("12 23", self.mails[2]), ("13 08", self.mails[1]), ("13 16", self.mails[0])])
        self.assertIn("finished", log)
        self.assertEqual(mailer.read_jobs(self.sheet), [])

    def test_queue_survives_sleep_cancel_and_age(self):
        self.places(("United States", "America/Los_Angeles"), ("Portugal", "Europe/Lisbon"))
        self.queue("2027-01-12T21:00", *self.files[:2])

        def laptop(clock):  # closed all night, opened at 13:00 in Lisbon
            if clock[0].hour == 22:
                clock[0] = clock[0].replace(day=13, hour=13)
            elif clock[0].hour == 15:
                cli("outbox", self.sheet, "--cancel")
        sent, _ = self.run_queue("2027-01-12T21:00", 48, laptop)
        self.assertEqual(sent, [("13 13", self.mails[1])])
        self.queue("2027-01-12T21:00", self.files[0])
        sent, log = self.run_queue("2027-02-10T17:00", 24)
        self.assertEqual(sent, [])
        self.assertIn("days old", log)

    def test_queue_offline_and_refused(self):
        self.queue("2027-01-12T01:00", *self.files)
        answers = iter(["offline", "sent", "stop"])
        sent, log = self.run_queue("2027-01-12T13:00", 48, send=lambda m: next(answers))
        self.assertEqual(len(sent), 1)
        self.assertIn("STOPPED", log)
        self.assertEqual(mailer.read_jobs(self.sheet), [])

    def test_queue_respects_the_daily_limit(self):
        self.schedule(*self.files, extra=("--max-per-day", "1"))
        for j in mailer.read_jobs(self.sheet):
            path = j.pop("path")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({**j, "queued": "2027-01-11T01:00+00:00"}, f)
        sent, _ = self.run_queue("2027-01-12T12:00", 72)
        self.assertEqual([when for when, _ in sent], ["12 13", "13 13", "14 13"])

    def test_real_background_process(self):
        """Starts, holds the queue alone, and ends by itself when cancelled."""
        self.places(*[("Canada", "America/Toronto")] * 3)
        self.schedule(self.files[0])
        for j in mailer.read_jobs(self.sheet):  # far from any morning, so it only waits
            path = j.pop("path")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({**j, "closed": [["canada", "2000-01-01", "2099-01-01"]]}, f)
        self.assertEqual(mailer.start_queue(self.sheet), "started")
        self.assertEqual(mailer.start_queue(self.sheet), "running")
        cli("outbox", self.sheet, "--cancel")
        with mailer.only_one(self.sheet, wait=40) as free:
            self.assertTrue(free)
        with open(os.path.join(mailer.outbox_dir(self.sheet), "log.txt"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "")

    def window(self, *answers):
        with mock.patch.object(mailer, "show_window", side_effect=answers):
            return mailer.ask_in_window("a@gmail.com", "gmail", "pt")

    def test_password_window(self):
        with mock.patch.object(mailer.webbrowser, "open") as page:
            got = self.window(("Abrir a página", ""), ("Conectar", ""), ("Conectar", " abcd efgh "))
            self.assertEqual(got, "abcd efgh")
            page.assert_called_once_with("https://myaccount.google.com/apppasswords")
        for answer, code in ((("Prefiro pelo navegador", "typed"), 3), (("", ""), None)):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
                self.window(answer)
            if code:
                self.assertEqual(e.exception.code, code)

    def test_providers(self):
        self.assertEqual(mailer.provider_for("a@Gmail.com"), "gmail")
        self.assertEqual(mailer.provider_for("a@yahoo.com.br"), "yahoo")
        for m in ("a@hotmail.com", "a@outlook.com.br", "a@live.com", "a@unknown.edu"):
            with self.assertRaises(SystemExit):
                mailer.provider_for(m)


@unittest.skipUnless(os.environ.get("MAIL"), "needs the local GreenMail server")
class Server(Base):
    def setUp(self):
        super().setUp()
        def trust_local():
            c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            c.check_hostname, c.verify_mode = False, ssl.CERT_NONE
            return c
        for p in (mock.patch.object(mailer.ssl, "create_default_context", trust_local),
                  mock.patch.object(mailer.time, "sleep"),
                  mock.patch.object(mailer, "CONFIG", os.path.join(self.dir, "conf"))):
            p.start()
            self.addCleanup(p.stop)
        self.me = f"me-{self.tag}@home.test"
        self.acc = {"user": self.me, "name": "Ana Téste", "imap": "127.0.0.1:3993", "smtp": "127.0.0.1:3465",
                    "smtp_ssl": True, "password": "pw"}
        mailer.write_private(mailer.account_file(self.me), self.acc)
        c = mailer.imap_open(self.acc)
        for f in ("Sent", "Drafts", "Spam"):
            c.create(f)
        c.logout()

    def send(self, *files, extra=("--any-time",)):
        return cli("send", self.sheet, *files, "--me", self.me, "--approved", self.code(*files), "--delay", "0", *extra)

    def answer(self, sender, subject, body, **headers):
        m = email.message.EmailMessage()
        m["From"], m["To"], m["Subject"], m["Message-ID"] = sender, self.me, subject, f"<{uuid.uuid4()}@x>"
        m["Date"] = email.utils.localtime()
        for k, v in headers.items():
            m[k.replace("_", "-")] = v
        m.set_content(body)
        with mailer.smtp_open(self.acc) as c:
            c.send_message(m, from_addr="x@uni.test")

    def sync(self):
        out, err = cli("sync", self.sheet, "--me", self.me)
        self.assertIsNone(err)
        return out

    def test_send_then_follow_replies(self):
        out, err = self.send(*self.files)
        self.assertIsNone(err)
        self.assertIn("3 sent, 0 not sent", out)
        self.assertEqual([r["status"] for r in tracker.load(self.sheet)], ["sent"] * 3)
        # what the professor receives
        c = mailer.imap_open({**self.acc, "user": self.mails[2]})
        c.select("INBOX")
        got = mailer.fetch(c, b"1")
        c.logout()
        self.assertIn("ação", mailer.text_of(got))
        self.assertEqual([p.get_filename() for p in got.iter_attachments()], ["cv.pdf"])
        self.assertEqual(got["Message-ID"], self.row(2)["message_id"])
        # the same batch again sends nothing
        self.assertIn("already handled", cli("preview", self.sheet, *self.files)[0])

        self.answer(f"Ann <{self.mails[0]}>", "Re: x", "Let us talk on Monday.\n\nOn Tue, 5 Jan 2027 Ana wrote:\n> old")
        self.answer("assistant@uni.test", "Re: y", "I am away.", In_Reply_To=self.row(1)["message_id"],
                    Auto_Submitted="auto-replied")
        self.answer("Mail <mailer-daemon@home.test>", "Undelivered", f"{self.mails[2]} user unknown\nAction: failed")
        self.answer("someone@else.test", "Private", "SECRET")
        out = self.sync()
        self.assertIn("Let us talk", out)
        self.assertNotIn("> old", out)
        self.assertNotIn("SECRET", out)
        self.assertIn("3 new event(s)", out)
        self.assertEqual([r["status"] for r in tracker.load(self.sheet)], ["replied", "sent", "bounced"])
        self.assertIn("0 new event(s)", self.sync())

    def test_large_batch_over_two_days(self):
        rows = tracker.load(self.sheet)
        for i in range(3, 45):
            self.names.append(f"Prof Number{i}")
            self.mails.append(f"p{i}-{self.tag}@uni.test")
            rows.append({**rows[0], "name": self.names[i], "email": self.mails[i]})
        tracker.save(self.sheet, rows)
        files = [self.write(i) for i in range(45)]
        out, _ = self.send(*files)
        self.assertIn("30 sent, 15 not sent", out)
        self.assertEqual(out.count("daily limit of 30 reached"), 15)
        yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        for i in range(30):
            mailer.update(self.sheet, self.mails[i], lambda r: r.update(sent_on=yesterday))
        self.assertIn("15 sent, 0 not sent", self.send(*files[30:])[0])
        for i in range(0, 40, 4):
            self.answer(self.mails[i], "Re: x", f"Answer {i}")
        self.assertIn("10 new event(s)", self.sync())
        self.assertEqual([r["status"] for r in tracker.load(self.sheet)],
                         ["replied" if i < 40 and i % 4 == 0 else "sent" for i in range(45)])
        for m in self.mails:  # each professor got exactly one
            c = mailer.imap_open({**self.acc, "user": m})
            self.assertEqual(c.select("INBOX")[1], [b"1"])
            c.logout()

    def test_scheduled_email_really_arrives(self):
        out, err = cli("preview", self.sheet, self.files[2])
        with mock.patch.object(mailer, "start_queue", return_value="started"):
            cli("schedule", self.sheet, self.files[2], "--me", self.me, "--approved", re.search(r"code: (\w+)", out)[1])
        with mock.patch.object(mailer, "next_slot", lambda r, now, *rest: now):
            log, err = cli("work", self.sheet)
        self.assertIsNone(err)
        self.assertIn("finished", log)
        self.assertEqual(self.row(2)["status"], "sent")
        c = mailer.imap_open({**self.acc, "user": self.mails[2]})
        self.assertEqual(c.select("INBOX")[1], [b"1"])
        self.assertEqual(mailer.fetch(c, b"1")["Message-ID"], self.row(2)["message_id"])
        c.logout()

    def test_followup_threads_and_stops_after_reply(self):
        self.send(self.files[0], self.files[1])
        old = (datetime.date.today() - datetime.timedelta(days=20)).isoformat()
        for i in (0, 1):
            mailer.update(self.sheet, self.mails[i], lambda r: r.update(sent_on=old))
        again = [self.write(i, "Any news?", "Type: follow-up\n", f"f{i}.md") for i in (0, 1)]
        self.answer(self.mails[1], "Re: x", "No, sorry.")
        out, _ = self.send(*again)
        self.assertIn("1 sent, 1 not sent", out)
        self.assertEqual([self.row(0)["status"], self.row(1)["status"]], ["followed_up", "replied"])
        c = mailer.imap_open({**self.acc, "user": self.mails[0]})
        c.select("INBOX")
        self.assertEqual(mailer.fetch(c, b"2")["In-Reply-To"], self.row(0)["message_id"])
        c.logout()

    def test_sheet_learns_about_mail_sent_by_hand(self):
        self.assertIn("draft:", cli("drafts", self.sheet, self.files[0], "--me", self.me)[0])
        self.assertEqual(self.row(0)["status"], "to_send")
        cli("compose", self.sheet, self.files[1], "--service", "gmail", "--approved", self.code(self.files[1]), "--any-time")
        c = mailer.imap_open(self.acc)
        rows = {r["email"]: r for r in tracker.load(self.sheet)}
        for f in self.files[:2]:
            m = mailer.read_email(f, self.dir)
            c.append("Sent", None, None, mailer.build(self.acc, m, rows[m["to"]]).as_bytes())
        c.logout()
        self.assertIn("2 new event(s)", self.sync())
        self.assertEqual([(r["status"], r["sending"]) for r in tracker.load(self.sheet)][:2], [("sent", "")] * 2)

    def test_rehearsal_to_myself_ignores_my_old_mail(self):
        rows = tracker.load(self.sheet)[:1]
        rows[0].update(email=self.me, name="Me Myself")
        tracker.save(self.sheet, rows)
        self.mails[0], self.names[0] = self.me, "Me Myself"
        c = mailer.imap_open(self.acc)
        old = mailer.build(self.acc, {"to": self.me, "subject": "private note", "followup": False, "body": "PRIVATE",
                                      "attachments": []}, rows[0]).as_bytes()
        c.append("Sent", None, None, old)
        c.append("INBOX", None, None, old)
        c.logout()
        self.answer("Mail <mailer-daemon@home.test>", "Undelivered", f"PRIVATE {self.me} other matter")
        out, _ = self.send(self.write(0))
        self.assertIn("1 sent, 0 not sent", out)
        self.assertNotIn("PRIVATE", out + self.sync())
        self.assertEqual(self.row(0)["status"], "sent")
        self.answer("friend@else.test", "Re", "It works", In_Reply_To=self.row(0)["message_id"])
        self.assertIn("It works", self.sync())

    def test_old_mail_to_a_contact_is_not_ours(self):
        mailer.update(self.sheet, self.mails[0], lambda r: r.update(status="sent", sent_on="2026-01-01"))
        for text in ("Action: failed", f"{self.mails[1]}"):
            self.answer("Mail <mailer-daemon@home.test>", "Undelivered", text)
        self.assertIn("0 new event(s)", self.sync())

    def test_lost_connection_is_not_resent(self):
        with mock.patch.object(smtplib.SMTP, "send_message", side_effect=smtplib.SMTPServerDisconnected("gone")):
            out, _ = self.send(*self.files)
        self.assertIn("0 sent, 3 not sent", out)
        self.assertTrue(self.row(0)["sending"])
        self.assertEqual(self.row(1)["sending"], "")
        self.assertIn("was not confirmed", cli("preview", self.sheet, self.files[0])[0])

    def test_daily_limit(self):
        out, _ = self.send(*self.files, extra=("--any-time", "--max-per-day", "2"))
        self.assertIn("2 sent, 1 not sent", out)


if __name__ == "__main__":
    unittest.main()
