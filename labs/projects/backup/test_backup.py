"""python3 -m unittest: runs backup.zsh on a throw-away home folder. Needs zsh, restic and jq."""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
MISSING = [tool for tool in ("zsh", "restic", "jq") if not shutil.which(tool)]


@unittest.skipIf(MISSING, "not installed: " + ", ".join(MISSING))
class Backup(unittest.TestCase):
    def setUp(self):
        self.dir = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.docs, conf = self.dir / "Documents", self.dir / "conf"
        (self.docs / "New York").mkdir(parents=True)
        conf.mkdir()
        (self.docs / "New York" / "é & [1] *.txt").write_text("hello")
        for i in range(5):
            (self.docs / f"file {i}.bin").write_bytes(os.urandom(2000))
        shutil.copy(HERE / "excludes.txt", conf)
        (conf / "password").write_text("correct horse")
        (conf / "settings").write_text(f"FOLDERS=({self.docs})\nREPOS=({self.dir}/one {self.dir}/two)\nKEEP=(--keep-daily 7)\n")
        self.env = {**os.environ, "BACKUP_CONF": str(conf), "RESTIC_PASSWORD_FILE": str(conf / "password")}
        for repo in ("one", "two"):
            subprocess.run(["restic", "init", "-q", "-r", self.dir / repo], env=self.env, check=True)

    def do(self, what):
        r = subprocess.run([HERE / "backup.zsh", what], env=self.env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_a_week_in_the_life(self):
        self.assertEqual(self.do("status")[0], 1, "never saved is not fine")
        self.assertEqual(self.do("run")[0], 0)
        code, text = self.do("test")
        self.assertEqual(code, 0, text)
        self.assertIn("14 equal, 0 changed since, 0 bad", text)         # seven files in two copies
        self.assertEqual(self.do("status")[0], 0)

        victim = self.docs / "file 1.bin"                               # damage that keeps the date
        old = victim.stat()
        victim.write_bytes(b"rubbish")
        os.utime(victim, ns=(old.st_atime_ns, old.st_mtime_ns))
        code, text = self.do("test")
        self.assertEqual(code, 1)
        self.assertIn("different: ", text)

        shutil.rmtree(self.dir / "two")                                 # the disk is not plugged in
        code, text = self.do("run")
        self.assertEqual(code, 1)
        self.assertIn("ok, now", text, "the other copy must be made all the same")


if __name__ == "__main__":
    unittest.main()
