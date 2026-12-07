"""Astral Age Sprint entrypoint.

Copies the video's keyframe sheet (keyframes.jpg, made from video.mp4 with
the competition's exact ffmpeg commands) to /output/entry.png and prints
its path. Standard library only.
"""

import os
import shutil
import stat

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    src = os.path.join(HERE, "keyframes.jpg")
    if not os.path.isfile(src):
        raise SystemExit(f"missing keyframe sheet: {src}")
    if os.path.getsize(src) > 1_048_576:
        raise SystemExit("keyframes.jpg is over the 1 MiB gate cap")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, out)
    # The grader reads /output as another user: leave it world-readable.
    os.chmod(out, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(out)


if __name__ == "__main__":
    main()
