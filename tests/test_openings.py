import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/cinematic-edit/scripts/openings"))
import rebuild


class Openings(unittest.TestCase):
    def test_gallery_sequence(self):
        doc = (ROOT / "README.md").read_text(encoding="utf8")
        order = ["tribute", *rebuild.JOBS, "reactor"]
        offsets = [doc.index("examples/" + n + ".mp4") for n in order]
        self.assertEqual(offsets, sorted(offsets))
        for n in order:
            with (ROOT / "examples" / (n + ".mp4")).open("rb") as src:
                self.assertEqual(src.read(8)[4:], b"ftyp")

    def test_manifest(self):
        used = {f for _, _, _, files in rebuild.JOBS.values() for f in files}
        self.assertEqual(used, set(rebuild.SOURCES))
        for name in used:
            info = rebuild.SOURCES[name]
            self.assertRegex(info["sha256"], "^[0-9A-F]{64}$")
            self.assertGreater(info["bytes"], 0)
            self.assertTrue(info["url"].startswith("https://"))

    def test_incomplete_or_wrong_media(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "sea.mp4"
            info = {"sha256": hashlib.sha256(b"abc").hexdigest().upper(), "bytes": 3}
            file.write_bytes(b"abc")
            rebuild.verify(file, info)
            for data in (b"ab", b"abcx", b"xyz"):
                file.write_bytes(data)
                with self.assertRaises(ValueError):
                    rebuild.verify(file, info)

    def test_retry_only_failed_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = ["rebuild", "helios", str(Path(tmp) / "job"), "--source-dir", tmp]
            (Path(tmp) / "solar.mp4").write_bytes(b"mock")
            error = subprocess.CalledProcessError(3221226505, "optic.py")
            with (
                patch.object(sys, "argv", argv),
                patch.dict(os.environ, CINE_HIP="1"),
                patch.object(rebuild, "verify"),
                patch.object(
                    rebuild.sp, "run", side_effect=[None, error, None, None]
                ) as run,
                redirect_stderr(io.StringIO()),
            ):
                rebuild.main()
                calls = run.call_args_list
                self.assertEqual(
                    [Path(c.args[0][1]).name for c in calls],
                    ["craft.py", "optic.py", "optic.py", "finish.py"],
                )
                self.assertNotIn("CINE_HIP", calls[2].kwargs["env"])
                self.assertEqual(os.environ["CINE_HIP"], "1")
                self.assertIn("--proof", calls[-1].args[0])

    def test_does_not_overwrite(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(sys, "argv", ["rebuild", "abyss", tmp, "--download"]),
            self.assertRaises(FileExistsError),
        ):
            rebuild.main()
