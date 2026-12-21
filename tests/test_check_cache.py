"""Result cache of scripts/check.sh (scripts/check_cache.py), without ebusd or Docker."""
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import check_cache  # noqa: E402


class CheckCache(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {"CHECK_CACHE_DIR": os.path.join(self.tmp.name, "cache")}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("CHECK_CACHE", None)
        self.tree = os.path.join(self.tmp.name, "tree")
        os.makedirs(os.path.join(self.tree, "wolf"))
        self._write("broadcast.csv", "a\n")
        self._write("wolf/08.w.ob.csv", "b\n")

    def _write(self, rel, text):
        with open(os.path.join(self.tree, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def _key(self, **kw):
        return check_cache.compute_key("checkconfig", paths=[self.tree], **kw)

    def test_a_tree_hashes_the_same_in_another_place(self):
        other = os.path.join(self.tmp.name, "other")
        os.makedirs(os.path.join(other, "wolf"))
        for rel, text in (("broadcast.csv", "a\n"), ("wolf/08.w.ob.csv", "b\n")):
            with open(os.path.join(other, rel), "w", encoding="utf-8") as f:
                f.write(text)
        self.assertEqual(check_cache.path_digest(self.tree), check_cache.path_digest(other))

    def test_every_input_changes_the_key(self):
        key = self._key()
        self.assertEqual(self._key(), key)
        self._write("wolf/08.w.ob.csv", "c\n")
        changed = self._key()
        self.assertNotEqual(changed, key)
        self._write("wolf/15.w.fs1.csv", "d\n")  # a file added
        self.assertNotEqual(self._key(), changed)
        self.assertNotEqual(check_cache.compute_key("scancheck", paths=[self.tree]), self._key())
        self.assertNotEqual(self._key(texts=["x"]), self._key())
        with mock.patch.dict(os.environ, {"OWN_FILES": "tem/x"}):
            with_env = self._key(envs=["OWN_FILES"])
        self.assertNotEqual(with_env, self._key(envs=["OWN_FILES"]))

    def test_a_path_named_by_the_command_is_an_input(self):
        script = os.path.join(self.tmp.name, "scancheck.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write("print(1)\n")
        key = check_cache.compute_key("scancheck", command=["python3", script])
        with open(script, "w", encoding="utf-8") as f:
            f.write("print(2)\n")
        self.assertNotEqual(check_cache.compute_key("scancheck", command=["python3", script]), key)

    def test_an_image_that_cannot_be_inspected_makes_the_step_uncacheable(self):
        with mock.patch.object(check_cache, "image_id", return_value=None):
            self.assertIsNone(self._key(images=["debian:trixie-slim"]))
        with mock.patch.object(check_cache, "image_id", return_value="sha256:1"):
            one = self._key(images=["debian:trixie-slim"])
        with mock.patch.object(check_cache, "image_id", return_value="sha256:2"):
            self.assertNotEqual(self._key(images=["debian:trixie-slim"]), one)

    def test_a_failing_command_is_not_stored(self):
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            rc = check_cache.run("fixtures", [sys.executable, "-c", "print('FAIL'); raise SystemExit(1)"])
        self.assertEqual(rc, 1)
        self.assertFalse(os.path.isdir(check_cache.cache_dir()) and os.listdir(check_cache.cache_dir()))

    def test_a_passing_command_is_replayed_with_its_log(self):
        log = os.path.join(self.tmp.name, "checkconfig.log")
        cmd = [sys.executable, "-c", f"open({log!r}, 'w').write('found messages: 3\\n'); print('ok')"]
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            self.assertEqual(check_cache.run("checkconfig", cmd, log, paths=[self.tree]), 0)
        self.assertEqual(out.getvalue(), "ok\n")
        os.remove(log)
        out = io.StringIO()
        with mock.patch("sys.stdout", out), mock.patch("subprocess.Popen") as popen:
            self.assertEqual(check_cache.run("checkconfig", cmd, log, paths=[self.tree]), 0)
        popen.assert_not_called()
        self.assertEqual(out.getvalue(), "[cached] checkconfig\nok\n")
        with open(log, encoding="utf-8") as f:
            self.assertEqual(f.read(), "found messages: 3\n")

    def test_check_cache_0_always_runs(self):
        cmd = [sys.executable, "-c", "print('ok')"]
        with mock.patch("sys.stdout", io.StringIO()):
            check_cache.run("hassio", cmd)
        key = check_cache.compute_key("hassio", command=cmd)
        self.assertTrue(check_cache.get(key, out=io.StringIO()))
        with mock.patch.dict(os.environ, {"CHECK_CACHE": "0"}):
            self.assertFalse(check_cache.get(key, out=io.StringIO()))

    def test_put_and_get_by_key(self):
        log = os.path.join(self.tmp.name, "a.log")
        with open(log, "w", encoding="utf-8") as f:
            f.write("found messages: 1426\n")
        key = self._key()
        self.assertFalse(check_cache.get(key, log, out=io.StringIO()))
        check_cache.put(key, log)
        os.remove(log)
        out = io.StringIO()
        self.assertTrue(check_cache.get(key, log, out=out))
        self.assertEqual(out.getvalue(), "[cached] checkconfig\n")
        with open(log, encoding="utf-8") as f:
            self.assertEqual(f.read(), "found messages: 1426\n")
        self.assertFalse(check_cache.get("", out=io.StringIO()))


class CheckScript(unittest.TestCase):
    def test_check_runs_the_costly_steps_through_the_cache(self):
        with open(os.path.join(ROOT, "scripts", "check.sh"), encoding="utf-8") as f:
            text = f.read()
        for step in ("check_cache.py\" key checkconfig", "cached_run scancheck", "cached_run fixtures"):
            self.assertIn(step, text)
        # a stored checkconfig log is one that passed the error filter
        self.assertLess(text.index("grep -Eq '\\[(main|network"), text.index("check_cache.py\" put"))


if __name__ == "__main__":
    unittest.main()
