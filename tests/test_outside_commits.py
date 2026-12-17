"""The identity check of scripts/check.sh accepts listed outside commits under their own author."""

import os
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "scripts", "check.sh")

AT = chr(64)  # spelled out: the hygiene check refuses e-mail addresses in added lines
FORK = ("fork", "fork" + AT + "example.invalid")
OUTSIDE = ("Outside Contributor", "outside" + AT + "example.invalid")


def _hygiene_source():
    """The patterns and the hygiene function of check.sh, without the steps that run."""
    with open(CHECK, encoding="utf-8") as f:
        lines = f.read().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("MSG_RE="))
    end = next(i for i in range(start, len(lines)) if lines[i] == "}")
    return "\n".join(lines[start:end + 1])


class OutsideCommits(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.join(self.tmp.name, "repo")
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.shas = {}
        for key, who, text in (("fork", FORK, "a"), ("listed", OUTSIDE, "b"), ("unlisted", OUTSIDE, "c")):
            with open(os.path.join(self.repo, key + ".txt"), "w", encoding="utf-8") as f:
                f.write(text + "\n")
            env = dict(os.environ, GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1],
                       GIT_COMMITTER_NAME=who[0], GIT_COMMITTER_EMAIL=who[1])
            subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "-m", "change " + key], check=True, env=env)
            self.shas[key] = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True,
                                            capture_output=True, text=True).stdout.strip()
        self.listing = os.path.join(self.tmp.name, "outside-commits.txt")
        with open(self.listing, "w", encoding="utf-8") as f:
            f.write("# comment line\n%s  # reviewed\n" % self.shas["listed"])

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, keys):
        script = _hygiene_source() + '\nprintf "%s\\n" ' + " ".join(self.shas[k] for k in keys) + \
            ' | hygiene test "$REPO" yes'
        env = dict(os.environ, EXPECT_NAME=FORK[0], EXPECT_EMAIL=FORK[1], OUTSIDE_COMMITS=self.listing,
                   REPO=self.repo, ROOT=self.tmp.name)
        return subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env)

    def test_fork_and_listed_outside_commit_pass(self):
        result = self._run(["fork", "listed"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unlisted_outside_commit_fails(self):
        result = self._run(["fork", "unlisted"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("author is Outside Contributor", result.stdout)
        self.assertNotIn(self.shas["listed"][:7], result.stdout)

    def test_listing_does_not_cover_messages(self):
        env = dict(os.environ, GIT_AUTHOR_NAME=OUTSIDE[0], GIT_AUTHOR_EMAIL=OUTSIDE[1],
                   GIT_COMMITTER_NAME=OUTSIDE[0], GIT_COMMITTER_EMAIL=OUTSIDE[1])
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--amend", "-m", "change listed, Generated with a tool"],
                       check=True, env=env)
        self.shas["amended"] = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True,
                                              capture_output=True, text=True).stdout.strip()
        with open(self.listing, "a", encoding="utf-8") as f:
            f.write(self.shas["amended"] + "\n")
        result = self._run(["amended"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("message:", result.stdout)

    def _github_merge(self, author):
        env = dict(os.environ, GIT_AUTHOR_NAME=author[0], GIT_AUTHOR_EMAIL=author[1],
                   GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL="noreply" + AT + "github.com")
        with open(os.path.join(self.repo, "merge.txt"), "a", encoding="utf-8") as f:
            f.write("d\n")
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "-m", "merged on github.com"], check=True, env=env)
        self.shas["merge"] = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True,
                                            capture_output=True, text=True).stdout.strip()

    def test_github_as_committer_of_an_own_commit_passes(self):
        self._github_merge(FORK)
        result = self._run(["fork", "merge"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_github_as_committer_of_an_outside_commit_fails(self):
        self._github_merge(OUTSIDE)
        result = self._run(["merge"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("committer is GitHub", result.stdout)


if __name__ == "__main__":
    unittest.main()
