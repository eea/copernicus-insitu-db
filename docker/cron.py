"""A minimal cron for the cron container: no cron daemon, no root, no shell.

    python docker/cron.py <crontab>

The crontab has the usual five fields (minute hour day-of-month month
day-of-week: numbers, *, lists, ranges and steps) followed by the command.
The command is split like a shell would split it, but run without a shell:
no pipes, redirections or variables. The jobs get the container's environment
and its stdout/stderr, and run in the local time of $TZ.

A job is not started again while its previous run is still going (like
supercronic). The heartbeat file tells docker/healthcheck.py the scheduler
is alive.
"""

import shlex
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta

HEARTBEAT = "/tmp/.cron-heartbeat"

# field: (min, max)
RANGES = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)]


def log(message):
    print(f"[cron {datetime.now():%Y-%m-%d %H:%M:%S}] {message}", flush=True)


def parse_field(text, low, high):
    """The set of values a cron field matches."""
    values = set()
    for part in text.split(","):
        step = 1
        if "/" in part:
            part, step_text = part.split("/", 1)
            step = int(step_text)
            if step < 1:
                raise ValueError(f"bad step in {text!r}")
        if part == "*":
            start, end = low, high
        elif "-" in part:
            start, end = (int(v) for v in part.split("-", 1))
        else:
            start = int(part)
            end = high if step > 1 else start
        if not (low <= start <= end <= high):
            raise ValueError(f"{text!r} is outside {low}-{high}")
        values.update(range(start, end + 1, step))
    return values


class Job:
    def __init__(self, line):
        fields = line.split(None, 5)
        if len(fields) != 6:
            raise ValueError(f"expected 5 time fields and a command: {line!r}")
        *spec, command = fields
        self.line = line
        self.minutes, self.hours, self.days, self.months, weekdays = (
            parse_field(text, low, high) for text, (low, high) in zip(spec, RANGES)
        )
        self.weekdays = {0 if d == 7 else d for d in weekdays}  # 7 is Sunday too
        # as in cron: when both days are restricted, either one matches
        self.any_day = spec[2] != "*" and spec[4] != "*"
        self.args = shlex.split(command.rstrip(";"))
        self.process = None

    def matches(self, when):
        if when.minute not in self.minutes or when.hour not in self.hours:
            return False
        if when.month not in self.months:
            return False
        day = when.day in self.days
        weekday = (when.isoweekday() % 7) in self.weekdays  # Sunday = 0
        return (day or weekday) if self.any_day else (day and weekday)

    def start(self):
        if self.process and self.process.poll() is None:
            log(f"still running, not started again: {self.line}")
            return
        log(f"start: {self.line}")
        try:
            self.process = subprocess.Popen(self.args)
        except OSError as e:
            log(f"could not start {self.args[0]!r}: {e}")

    def reap(self):
        if self.process and self.process.poll() is not None:
            log(f"exit {self.process.returncode}: {self.line}")
            self.process = None


def read_crontab(path):
    with open(path) as f:
        lines = [line.strip() for line in f]
    return [Job(line) for line in lines if line and not line.startswith("#")]


def main(path):
    jobs = read_crontab(path)
    log(f"{len(jobs)} job(s) from {path}")

    def stop(signum, _frame):
        log(f"signal {signum}, stopping the running jobs")
        for job in jobs:
            if job.process and job.process.poll() is None:
                job.process.terminate()
        sys.exit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    last = datetime.now().replace(second=0, microsecond=0)
    while True:
        open(HEARTBEAT, "w").close()
        for job in jobs:
            job.reap()
        now = datetime.now().replace(second=0, microsecond=0)
        # every minute since the last check, also the ones a long sleep skipped
        minute = last + timedelta(minutes=1)
        while minute <= now:
            for job in jobs:
                if job.matches(minute):
                    job.start()
            minute += timedelta(minutes=1)
        last = now
        time.sleep(max(1.0, 60 - datetime.now().second))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "crontab")
