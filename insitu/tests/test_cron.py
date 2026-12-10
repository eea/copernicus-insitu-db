"""docker/cron.py: the scheduler of the cron container."""

import importlib.util
import sys
import time
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

_spec = importlib.util.spec_from_file_location(
    "insitu_cron", Path(settings.BASE_DIR) / "docker" / "cron.py"
)
cron = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cron)


class ParseFieldTest(SimpleTestCase):
    def test_values(self):
        self.assertEqual(cron.parse_field("*", 0, 5), {0, 1, 2, 3, 4, 5})
        self.assertEqual(cron.parse_field("3", 0, 59), {3})
        self.assertEqual(cron.parse_field("1,3-5", 0, 59), {1, 3, 4, 5})
        self.assertEqual(cron.parse_field("*/15", 0, 59), {0, 15, 30, 45})
        self.assertEqual(cron.parse_field("10-20/5", 0, 59), {10, 15, 20})
        self.assertEqual(cron.parse_field("50/5", 0, 59), {50, 55})

    def test_invalid(self):
        for text in ("60", "5-1", "*/0", "x"):
            with self.assertRaises(ValueError, msg=text):
                cron.parse_field(text, 0, 59)


class JobTest(SimpleTestCase):
    def test_the_crontab_of_the_project(self):
        jobs = cron.read_crontab(Path(settings.BASE_DIR) / "crontab")
        self.assertEqual(len(jobs), 2)
        self.assertEqual(
            jobs[0].args[1:],
            [
                "/var/local/copernicus/manage.py",
                "generate_special_reports",
                "11",
                "Special_report_1.xlsx",
            ],
        )
        self.assertTrue(jobs[0].matches(datetime(2026, 12, 10, 3, 30)))
        self.assertFalse(jobs[0].matches(datetime(2026, 12, 10, 3, 31)))
        self.assertTrue(jobs[1].matches(datetime(2026, 12, 10, 4, 0)))

    def test_days(self):
        # day of month and day of week both restricted: either one (cron)
        job = cron.Job("0 12 1 * 1 true")
        # the 1st, a Tuesday
        self.assertTrue(job.matches(datetime(2026, 12, 1, 12, 0)))
        self.assertTrue(job.matches(datetime(2026, 12, 7, 12, 0)))  # a Monday
        self.assertFalse(job.matches(datetime(2026, 12, 8, 12, 0)))
        # only day of week restricted; 7 is Sunday too
        job = cron.Job("0 12 * * 7 true")
        self.assertTrue(job.matches(datetime(2026, 12, 13, 12, 0)))  # a Sunday
        self.assertFalse(job.matches(datetime(2026, 12, 14, 12, 0)))

    def test_bad_line(self):
        with self.assertRaises(ValueError):
            cron.Job("* * * * ")

    def test_runs_without_a_shell_and_not_twice(self):
        job = cron.Job(f"* * * * * {sys.executable} -c 'import time; time.sleep(1)'")
        job.start()
        first = job.process
        job.start()  # still running: not started again
        self.assertIs(job.process, first)
        first.wait()
        job.reap()
        self.assertIsNone(job.process)
        self.assertEqual(first.returncode, 0)

    def test_shell_syntax_is_not_interpreted(self):
        marker = Path("/tmp/insitu-cron-test")
        marker.unlink(missing_ok=True)
        job = cron.Job(f"* * * * * {sys.executable} -c 'print(1)' > {marker}")
        job.start()
        job.process.wait()
        time.sleep(0.1)
        self.assertFalse(marker.exists())  # ">" was an argument, not a redirection
