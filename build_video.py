#!/usr/bin/env python3
"""Build Astral Age pilot video (60 s, vertical 1080x1920) from 8 AI-generated
frames, plus an original synth-pad soundtrack.

Run:  python3 build_video.py
Needs: ffmpeg + ffprobe on PATH. Reads assets/shot-*.webp, writes video.mp4.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "video.mp4")

SHOTS = [
    "media-generation-shot-1-opening-0-08b63934-6e98-4604-afc0-f4b14cc3d532.webp",
    "media-generation-shot-2-crystal-forest-0-232bd467-1666-4732-832a-44e0c9eb6673.webp",
    "media-generation-shot-3-sigils-0-aafb6b7c-555d-4ada-9f68-82e8d9f44ecb.webp",
    "media-generation-shot-4-temple-0-e9dcd38a-baaa-4bde-bc6b-0a6bea418b4c.webp",
    "media-generation-shot-5-oracle-0-b69b3099-2a99-4ccc-88ae-acd8d33fcdd2.webp",
    "media-generation-shot-6-stargate-0-e9f36451-6d04-4563-8ada-a380fcc4daa9.webp",
    "media-generation-shot-7-dawn-0-73851d92-dfb7-4073-bdc1-737863500ca6.webp",
    "media-generation-shot-8-return-0-77648b5c-6ad6-4265-9c70-910b2b94e924.webp",
]

FPS = 30
W, H = 1080, 1920
TOTAL = 60.0
XFADE = 0.75
N = len(SHOTS)
SHOT_DUR = (TOTAL + (N - 1) * XFADE) / N  # 8.15625 s each
FRAMES = int(round(SHOT_DUR * FPS))

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
GOLD = (255, 217, 138, 255)
WHITE = (255, 255, 255, 255)
SHADOW = (0, 0, 0, 160)

# Chords for the original synth pad (Am - F - C - G), 15 s each.
CHORDS = [
    [110.00, 220.00, 261.63, 329.63],  # Am
    [87.31, 174.61, 220.00, 261.63],   # F
    [130.81, 196.00, 261.63, 329.63],  # C
    [98.00, 196.00, 246.94, 293.66],   # G
]


def run(cmd, **kw):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, **kw)


def make_title_pngs():
    """Render the two title cards as transparent PNGs (PIL)."""
    from PIL import Image, ImageDraw, ImageFont

    def card(text, size, fill, path):
        font = ImageFont.truetype(FONT, size)
        tmp = Image.new("RGBA", (10, 10))
        d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), text, font=font)
        w, h = bbox[2] - bbox[0] + 24, bbox[3] - bbox[1] + 24
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        x, y = 12 - bbox[0], 12 - bbox[1]
        for dx, dy in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
            d.text((x + dx, y + dy), text, font=font, fill=SHADOW)
        d.text((x, y), text, font=font, fill=fill)
        img.save(path)
        return path

    t1 = os.path.join(HERE, "title-main.png")
    t2 = os.path.join(HERE, "title-sub.png")
    card("ASTRAL AGE", 84, GOLD, t1)
    card("EPISODE ONE", 44, WHITE, t2)
    return t1, t2


def build_video():
    t1, t2 = make_title_pngs()
    # One zoompan clip per shot, alternating zoom in / out.
    inputs = []
    filters = []
    for i, name in enumerate(SHOTS):
        path = os.path.join(ASSETS, name)
        inputs += ["-i", path]  # single still; zoompan emits FRAMES from it
        zin = i % 2 == 0
        z0, z1 = (1.00, 1.12) if zin else (1.12, 1.00)
        # Scale 2x so the zoom stays sharp, then zoompan down to 1080x1920.
        filters.append(
            f"[{i}:v]scale=2160:3840,zoompan=z='({z0})+({z1}-{z0})*on/{FRAMES}':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s={W}x{H}:fps={FPS},"
            f"format=yuv420p,settb=AVTB[v{i}]"
        )
    # Cross-dissolve chain. xfade i starts at i*(SHOT_DUR-XFADE).
    chain = "[v0]"
    for i in range(1, N):
        offset = i * (SHOT_DUR - XFADE)
        filters.append(
            f"{chain}[v{i}]xfade=transition=fade:duration={XFADE}:offset={offset:.4f}[x{i}]"
        )
        chain = f"[x{i}]"
    # Title overlays: transparent PNGs faded in/out, overlaid at set times.
    # Inputs 8,9 = main title (opening + end card), 10 = subtitle.
    inputs += ["-loop", "1", "-t", "60", "-i", t1,
               "-loop", "1", "-t", "60", "-i", t1,
               "-loop", "1", "-t", "60", "-i", t2]
    filters.append(
        "[8:v]format=rgba,fade=t=in:st=1.5:d=1:alpha=1,"
        "fade=t=out:st=6:d=1:alpha=1[ti1];"
        "[9:v]format=rgba,fade=t=in:st=54:d=1:alpha=1[ti2];"
        "[10:v]format=rgba,fade=t=in:st=55.5:d=1:alpha=1[ti3]"
    )
    filters.append(
        f"{chain}[ti1]overlay=(W-w)/2:H*0.78:enable='between(t,1.5,7)'[o1];"
        f"[o1][ti2]overlay=(W-w)/2:H*0.70:enable='gte(t,54)'[o2];"
        f"[o2][ti3]overlay=(W-w)/2:H*0.70+130:enable='gte(t,55.5)',format=yuv420p[vout]"
    )
    fc = ";".join(filters)
    cmd = [
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", fc,
        "-map", "[vout]", "-c:v", "libx264", "-preset", "medium",
        "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-an", os.path.join(HERE, "video_nosound.mp4"),
    ]
    run(cmd)


def build_audio():
    # One 15 s pad per chord: layered sines + slow tremolo + echo space.
    segs = []
    for ci, freqs in enumerate(CHORDS):
        parts = []
        for fi, f in enumerate(freqs):
            vol = 0.22 if fi < 2 else 0.12
            parts.append(
                f"sine=frequency={f}:sample_rate=44100"
            )
        seg = os.path.join(HERE, f"pad_{ci}.wav")
        # Mix the chord's sines, tremolo, echo, fade edges.
        filt = (
            "".join(f"[{k}:a]" for k in range(len(freqs)))
            + f"amix=inputs={len(freqs)}:normalize=0,"
            f"volume={0.55},tremolo=f=0.12:d=0.35,"
            f"aecho=0.8:0.7:60|90:0.25|0.18,"
            f"afade=t=in:st=0:d=1.5,afade=t=out:st=13.5:d=1.5[a{ci}]"
        )
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for f in freqs:
            cmd += ["-f", "lavfi", "-t", "15", "-i", f"sine=frequency={f}:sample_rate=44100"]
        cmd += ["-filter_complex", filt, "-map", f"[a{ci}]", seg]
        run(cmd)
        segs.append(seg)
    # Shimmer: a soft high sine an octave above the pad, drifting.
    shim = os.path.join(HERE, "shimmer.wav")
    run([
        "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", "60",
        "-i", "sine=frequency=1318.5:sample_rate=44100",
        "-af", "volume=0.05,tremolo=f=0.1:d=0.5,aecho=0.8:0.7:120:0.2",
        shim,
    ])
    # Crossfade chords 1 s, mix shimmer, master fade + loudness.
    filt = (
        "[0:a][1:a]acrossfade=d=1:c1=tri:c2=tri[x0];"
        "[x0][2:a]acrossfade=d=1:c1=tri:c2=tri[x1];"
        "[x1][3:a]acrossfade=d=1:c1=tri:c2=tri[x2];"
        "[x2][4:a]amix=inputs=2:normalize=0,"
        "afade=t=in:st=0:d=2,afade=t=out:st=58:d=2,"
        "loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    )
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for s in segs:
        cmd += ["-i", s]
    cmd += ["-i", shim, "-filter_complex", filt, "-map", "[aout]",
            "-c:a", "aac", "-b:a", "128k", os.path.join(HERE, "pad.m4a")]
    run(cmd)


def mux():
    run([
        "ffmpeg", "-v", "error", "-y",
        "-i", os.path.join(HERE, "video_nosound.mp4"),
        "-i", os.path.join(HERE, "pad.m4a"),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "copy",
        "-movflags", "+faststart", "-shortest", OUT,
    ])
    for tmp in ["video_nosound.mp4", "pad.m4a", "shimmer.wav",
              "title-main.png", "title-sub.png"] + [
        f"pad_{i}.wav" for i in range(len(CHORDS))
    ]:
        p = os.path.join(HERE, tmp)
        if os.path.exists(p):
            os.remove(p)
    print("WROTE", OUT)


def main():
    for name in SHOTS:
        p = os.path.join(ASSETS, name)
        if not os.path.exists(p):
            sys.exit(f"missing frame: {p}")
    build_video()
    build_audio()
    mux()


if __name__ == "__main__":
    main()
