"""Rebuild an editorial demo from exact verified picture sources."""

import argparse
import json
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rebuild import fetch, verify

EPISODES = {
    "magnetism": ("magnetic", "orrery", ["disk.webm", "nasa.m4v"]),
    "passage": ("type1", "pelagic", ["sea.mp4", "octopus.mp4", "expedition.mp4"]),
    "freefall": ("sports", "riser", ["jump.mp4"]),
}
MEDIA = json.loads((HERE / "episode_sources.json").read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", choices=EPISODES)
    parser.add_argument("folder", type=Path)
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--download", action="store_true")
    g.add_argument("--source-dir", type=Path)
    parser.add_argument(
        "--audio", type=Path, help="Cleared soundtrack covering the entire edit"
    )
    parser.add_argument("--mode", choices=["check", "proof", "final"], default="proof")
    args = parser.parse_args()
    title, body, files = EPISODES[args.film]
    audio = ["--audio", str(args.audio.resolve(strict=True))] if args.audio else []
    out = args.folder.resolve()
    out.mkdir(exist_ok=False, parents=True)
    for key in files:
        target = out / key
        if args.download:
            fetch(MEDIA[key], target)
        else:
            shutil.copyfile(args.source_dir / key, target)
        verify(target, MEDIA[key])
    if args.mode == "check":
        return
    proof = args.mode == "proof"

    def run(script, *opts):
        cmd = [sys.executable, str(HERE / (script + ".py")), *opts]
        try:
            sp.run(cmd, cwd=out, check=True)
        except sp.CalledProcessError as exc:
            if (
                os.environ.get("CINE_HIP") != "1"
                or script not in ("craft", "reef", "cards")
                or exc.returncode == 1
            ):
                raise
            env = dict(os.environ)
            env.pop("CINE_HIP")
            print("Retrying interrupted Blender pass on CPU", flush=True)
            sp.run(cmd, cwd=out, check=True, env=env)

    preview = ["proof"] if proof else []
    sample = ["--proof"] if proof else []
    if body == "pelagic":
        run("craft", "--", "type", "1", *preview)
        run("reef", "--", "reef", *preview)
        run("finish", "1", "--pelagic", *sample)
    else:
        run("cards", "--", title, *preview)
        run("rig", "--", body)
        run("camera", body, *sample)
    if not proof:
        run("assemble", args.film, *audio)
        sp.run(
            [
                os.getenv("FFMPEG", "ffmpeg"),
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(out / (args.film + ".mp4")),
                "-f",
                "null",
                "-",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
