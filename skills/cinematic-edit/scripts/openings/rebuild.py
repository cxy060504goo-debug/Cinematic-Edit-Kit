"""Rebuild a field opening in a new folder. Use Python 3.11 with bpy 4.5.3."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
JOBS = {
    "helios": (0, "optic.py", "lens", ["solar.mp4"]),
    "abyss": (1, "reef.py", "reef", ["sea.mp4"]),
    "cyclone": (2, "vortex.py", "vortex", ["iss.mp4", "dorian.jpg"]),
}
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf-8-sig"))


def fetch(info, dest):
    """Handle servers returning partial media. Never append an ignored range."""
    total = info["bytes"]
    with dest.open("xb") as out:
        while out.tell() < total:
            start = out.tell()
            last = min(start + 4 * 1024 * 1024, total) - 1
            req = Request(info["url"], headers={"Range": f"bytes={start}-{last}"})
            with urlopen(req, timeout=120) as response:
                if response.status == 206:
                    if not response.headers.get("Content-Range", "").startswith(
                        f"bytes {start}-"
                    ):
                        raise ValueError(f"Misaligned server response for {dest.name}")
                elif response.status != 200 or start:
                    raise ValueError(f"Unexpected HTTP response for {dest.name}")
                while chunk := response.read(256 * 1024):
                    if out.tell() + len(chunk) > total:
                        raise ValueError(f"Unexpected source size for {dest.name}")
                    out.write(chunk)
            if out.tell() == start:
                raise ValueError(f"Empty response for {dest.name}")


def verify(dest, info):
    with dest.open("rb") as fp:
        digest = hashlib.file_digest(fp, "sha256").hexdigest().upper()
    if digest != info["sha256"] or dest.stat().st_size != info["bytes"]:
        raise ValueError(
            f"Source changed or truncated: {dest.name}. Check the original page."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", choices=JOBS)
    parser.add_argument("folder", type=Path)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--download", action="store_true")
    inputs.add_argument(
        "--source-dir", type=Path, help="Folder with original named sources"
    )
    parser.add_argument(
        "--audio", type=Path, help="Optional cleared audio for the first 8 s"
    )
    parser.add_argument("--mode", choices=("check", "proof", "final"), default="proof")
    args = parser.parse_args()
    index, builder, scene, files = JOBS[args.film]
    folder = args.folder.resolve()
    audio = ["--audio", str(args.audio.resolve(strict=True))] if args.audio else []
    folder.mkdir(parents=True, exist_ok=False)
    for name in files:
        target = folder / name
        if args.download:
            fetch(SOURCES[name], target)
        else:
            shutil.copyfile(args.source_dir / name, target)
        verify(target, SOURCES[name])
    if args.mode == "check":
        print("Inputs verified", *files)
        return

    # Use a separate bpy interpreter, never reset the user's interactive scene.
    def run(script, *options):
        cmd = [sys.executable, str(HERE / script), *options]
        try:
            sp.run(cmd, cwd=folder, check=True)
        except sp.CalledProcessError as exc:
            # Native HIP failures can abort the child before Python can catch them.
            if (
                not os.environ.get("CINE_HIP")
                or script == "finish.py"
                or exc.returncode == 1
            ):
                raise
            print(
                f"{script} exited with {exc.returncode} on HIP. Retrying this pass on CPU.",
                file=sys.stderr,
                flush=True,
            )
            env = os.environ.copy()
            env.pop("CINE_HIP", None)
            sp.run(cmd, cwd=folder, check=True, env=env)

    proof = ["proof"] if args.mode == "proof" else []
    run("craft.py", "--", "type", str(index), *proof)
    run(builder, "--", scene, *proof)
    run("finish.py", str(index), *(["--proof"] if proof else audio))
    if not proof:
        sp.run(
            [
                os.getenv("FFMPEG", "ffmpeg"),
                "-v",
                "error",
                "-xerror",
                "-i",
                str(folder / (args.film + ".mp4")),
                "-f",
                "null",
                "-",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
