"""Checks the repo-setup CI tool guard against a table of tool calls and the exit code each must get.

Run with `python3 -m unittest discover tests`. Each line of ci-bash-guard-cases.jsonl is
{"want": 0 or 2, "tool": ..., "cwd": ..., "input": {...}}; 0 passes, 2 refuses.
"""

import json
import os
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "..", "plugins", "repo-setup", "skills", "repo-setup", "templates", "ci-bash-guard.py")
CASES = os.path.join(HERE, "ci-bash-guard-cases.jsonl")


def make_fixtures():
    """Symlinks under the dependency review folder that point at sensitive places."""
    os.makedirs("/tmp/depreview/new/pkg", exist_ok=True)
    os.makedirs("/tmp/depreview/new/cwd", exist_ok=True)
    for link, target in (("/tmp/depreview/new/pkg/e", "/proc/self/environ"), ("/tmp/depreview/new/root", "/"),
                         ("/tmp/depreview/new/cwd/@c", "/proc/self/environ"), ("/tmp/depreview/new/cwd/a=b", "/proc/self/environ")):
        if not os.path.lexists(link):
            os.symlink(target, link)


class GuardCases(unittest.TestCase):
    def test_cases(self):
        make_fixtures()
        with open(CASES) as f:
            cases = [json.loads(line) for line in f if line.strip()]
        for case in cases:
            event = {"tool_name": case["tool"], "cwd": case["cwd"], "tool_input": case["input"]}
            with self.subTest(case=case["input"]):
                run = subprocess.run(["python3", "-I", GUARD], input=json.dumps(event),
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, case["want"], run.stderr.strip())


if __name__ == "__main__":
    unittest.main()
