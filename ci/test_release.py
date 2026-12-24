import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name("release.py")


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.commit("1.0.9")
        self.git("tag", "v1.0.9")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, env=self.env, check=True)

    def commit(self, version):
        (self.root / "plugin.json").write_text(json.dumps({"version": version}))
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", version)

    def plan(self, *args):
        return subprocess.run(
            [sys.executable, "-BS", SCRIPT, *(args or ("--latest", "v1.0.9"))],
            cwd=self.root, env=self.env, capture_output=True, text=True,
        )

    def test_ci_only_push_skips_an_existing_release(self):
        (self.root / "ci").mkdir()
        (self.root / "ci/check.sh").touch()
        self.commit("1.0.9")
        result = self.plan()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("action=published", result.stdout)

    def test_skill_change_needs_a_bump_in_pr_and_on_main(self):
        (self.root / "skills/mont").mkdir(parents=True)
        (self.root / "skills/mont/SKILL.md").touch()
        self.commit("1.0.9")
        for result in (self.plan("--base", "HEAD^"), self.plan()):
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Bump plugin.json", result.stderr)

    def test_numeric_bump_resumes_only_at_the_tagged_commit(self):
        self.commit("1.0.10")
        self.assertIn("action=create\ntag=v1.0.10", self.plan().stdout)
        self.git("tag", "v1.0.10")
        self.assertIn("action=resume", self.plan().stdout)
        (self.root / "README.md").touch()
        self.commit("1.0.10")
        result = self.plan()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already points elsewhere", result.stderr)

    def test_downgrade_and_noncanonical_versions_are_rejected(self):
        for version in ("1.0.8", "1.0.010", "1.0.10\naction=create"):
            self.commit(version)
            self.assertNotEqual(self.plan().returncode, 0, version)


if __name__ == "__main__":
    unittest.main()
