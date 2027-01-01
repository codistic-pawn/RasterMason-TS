from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg


SOURCE_SIZE = (768, 1376)
FPS = 24
DURATION = 4
BACKGROUND = (248, 247, 244)
INK = (35, 31, 28)
JOINTS = {
    "neck": (385, 300),
    "left_shoulder": (258, 338),
    "right_shoulder": (510, 338),
    "left_elbow": (190, 535),
    "right_elbow": (578, 535),
    "left_wrist": (132, 690),
    "right_wrist": (638, 690),
    "left_hip": (326, 646),
    "right_hip": (442, 646),
    "left_knee": (302, 935),
    "right_knee": (466, 935),
    "left_ankle": (300, 1224),
    "right_ankle": (466, 1224),
}


def foreground_mask(image: Image.Image) -> Image.Image:
    rgb = image.convert("RGB")
    pixels = rgb.load()
    mask = Image.new("L", rgb.size, 0)
    out = mask.load()
    for y in range(rgb.height):
        for x in range(rgb.width):
            r, g, b = pixels[x, y]
            # The supplied illustration has a clean near-white background.
            if min(r, g, b) < 242 or max(r, g, b) - min(r, g, b) > 8:
                out[x, y] = 255
    return mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))


def polygon_mask(size: tuple[int, int], points: list[tuple[int, int]],
                 foreground: Image.Image) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return Image.composite(mask, Image.new("L", size, 0), foreground)


def build_parts(image: Image.Image) -> tuple[dict[str, Image.Image], Image.Image]:
    image = image.convert("RGBA")
    fg = foreground_mask(image)
    w, h = image.size
    if (w, h) != SOURCE_SIZE:
        raise ValueError(f"Expected source image {SOURCE_SIZE}, received {(w, h)}")

    polygons = {
        "head": [(295,65),(360,62),(425,80),(470,130),(470,220),(445,275),(430,325),(340,325),(315,280),(290,220)],
        # Torso is deliberately confined to the central shirt/body; sleeves belong to the arm layers.
        "torso": [(325,295),(445,295),(505,325),(535,365),(520,425),(505,500),(500,575),(485,625),(465,650),(300,650),(280,625),(265,575),(260,500),(245,425),(230,365),(265,325)],
        # Each arm is one continuous source cutout from shoulder through hand, avoiding elbow seams.
        "left_arm": [(325,295),(280,305),(235,325),(205,350),(185,395),(172,450),(165,500),(150,530),(155,555),(178,570),(205,558),(225,520),(242,470),(260,420),(285,380),(340,345),(310,390),(285,445),(260,500),(230,555),(205,615),(180,675),(155,715),(125,735),(95,715),(70,710),(68,730),(88,750),(78,790),(96,812),(116,810),(132,765),(140,810),(160,812),(166,765),(182,785),(198,770),(180,730),(150,700),(168,650),(190,590),(215,555),(238,510),(258,455),(285,405),(340,345)],
        "right_arm": [(768-x,y) for x,y in [(325,295),(280,305),(235,325),(205,350),(185,395),(172,450),(165,500),(150,530),(155,555),(178,570),(205,558),(225,520),(242,470),(260,420),(285,380),(340,345),(310,390),(285,445),(260,500),(230,555),(205,615),(180,675),(155,715),(125,735),(95,715),(70,710),(68,730),(88,750),(78,790),(96,812),(116,810),(132,765),(140,810),(160,812),(166,765),(182,785),(198,770),(180,730),(150,700),(168,650),(190,590),(215,555),(238,510),(258,455),(285,405),(340,345)]],
        # Whole-leg cutouts keep knee-to-ankle pixels connected during this first walk pass.
        "left_leg": [(280,620),(390,620),(390,760),(380,900),(370,1040),(365,1180),(350,1245),(245,1240),(235,1180),(240,1040),(245,900),(245,760)],
        "right_leg": [(378,620),(488,620),(523,760),(523,900),(528,1040),(530,1180),(520,1240),(415,1245),(400,1180),(395,1040),(390,900),(380,760)],
        "left_shoe": [(215,1210),(350,1210),(355,1260),(345,1295),(300,1310),(215,1300),(205,1270)],
        "right_shoe": [(420,1210),(555,1210),(565,1270),(555,1300),(470,1310),(425,1295),(415,1260)],
    }
    parts: dict[str, Image.Image] = {}
    for name, points in polygons.items():
        mask = polygon_mask((w, h), points, fg)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        layer.paste(image, (0, 0), mask)
        # A small feather suppresses hard polygon edges without erasing outlines.
        alpha = layer.getchannel("A").filter(ImageFilter.GaussianBlur(0.35))
        layer.putalpha(alpha)
        parts[name] = layer
    return parts, fg


def make_rig_preview(image: Image.Image, foreground: Image.Image) -> Image.Image:
    base = image.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    tint = Image.new("RGBA", base.size, (42, 190, 115, 82))
    overlay.paste(tint, (0, 0), foreground)
    base = Image.alpha_composite(base, overlay)
    draw = ImageDraw.Draw(base)
    links = [
        ("neck","left_shoulder"),("neck","right_shoulder"),
        ("left_shoulder","left_elbow"),("left_elbow","left_wrist"),
        ("right_shoulder","right_elbow"),("right_elbow","right_wrist"),
        ("left_shoulder","left_hip"),("right_shoulder","right_hip"),
        ("left_hip","right_hip"),("left_hip","left_knee"),
        ("right_hip","right_knee"),("left_knee","left_ankle"),
        ("right_knee","right_ankle"),
    ]
    for a, b in links:
        draw.line((JOINTS[a], JOINTS[b]), fill=(20, 95, 240, 230), width=5)
    for name, (x, y) in JOINTS.items():
        r = 9
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(235,45,45,245), outline=(255,255,255,255), width=2)
        draw.text((x+11,y-9), name.replace("_"," "), fill=(20,20,20,255), stroke_width=2, stroke_fill=(255,255,255,220))
    return base.convert("RGB")


def composite_rotated(canvas: Image.Image, layer: Image.Image,
                      pivot: tuple[float, float], angle: float) -> None:
    # Rotate and composite only the padded local bounds; avoid full-canvas work per limb.
    bounds = layer.getchannel("A").getbbox()
    if bounds is None:
        return
    pad = 56
    left = max(0, min(bounds[0], int(pivot[0])) - pad)
    top = max(0, min(bounds[1], int(pivot[1])) - pad)
    right = min(layer.width, max(bounds[2], int(pivot[0])) + pad)
    bottom = min(layer.height, max(bounds[3], int(pivot[1])) + pad)
    crop = layer.crop((left, top, right, bottom))
    rotated = crop.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        center=(pivot[0] - left, pivot[1] - top),
        expand=False,
    )
    canvas.alpha_composite(rotated, (left, top))


def composite_shifted(canvas: Image.Image, layer: Image.Image, offset_y: int) -> None:
    bounds = layer.getchannel("A").getbbox()
    if bounds is not None:
        canvas.alpha_composite(layer.crop(bounds), (bounds[0], bounds[1] + offset_y))


def render_frame(parts: dict[str, Image.Image], frame_index: int, total_frames: int) -> Image.Image:
    phase = 2.0 * math.pi * frame_index / total_frames
    swing = math.sin(phase)
    lift = max(0.0, math.cos(phase))
    canvas = Image.new("RGBA", SOURCE_SIZE, BACKGROUND + (255,))

    # One continuous leg cutout per side prevents visible knee seams in this first rig.
    composite_rotated(canvas, parts["left_leg"], (326,646), -swing * 6.0)
    composite_rotated(canvas, parts["right_leg"], (442,646), swing * 6.0)
    composite_rotated(canvas, parts["left_shoe"], (300,1224), -swing * 2.0)
    composite_rotated(canvas, parts["right_shoe"], (466,1224), swing * 2.0)

    bob = int(abs(swing) * 4)
    composite_shifted(canvas, parts["torso"], -bob)
    composite_rotated(canvas, parts["head"], (385,300), swing * 1.8)

    # Arms swing opposite one another; each remains a continuous cutout from shoulder to hand.
    composite_rotated(canvas, parts["left_arm"], (258,338), swing * 9.0)
    composite_rotated(canvas, parts["right_arm"], (510,338), -swing * 9.0)
    return canvas.convert("RGB")


def render_walk(source: Path, output: Path, preview: Path, duration: int = DURATION) -> None:
    image = Image.open(source).convert("RGB")
    parts, foreground = build_parts(image)
    preview.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    make_rig_preview(image, foreground).save(preview, optimize=True)
    total = FPS * duration
    writer = imageio_ffmpeg.write_frames(
        str(output), SOURCE_SIZE, fps=FPS, codec="libx264",
        pix_fmt_in="rgb24", pix_fmt_out="yuv420p",
        output_params=["-crf","18","-movflags","+faststart"],
    )
    writer.send(None)
    try:
        for index in range(total):
            writer.send(render_frame(parts, index, total).tobytes())
    finally:
        writer.close()
    if not output.is_file() or output.stat().st_size < 10_000:
        raise RuntimeError(f"MP4 output missing or unexpectedly small: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Rig and animate the supplied front-view character.")
    parser.add_argument("--source", default="assets/characters/test-character-front.png")
    parser.add_argument("--output", default="artifacts/rastermason-checkpoint2-walk.mp4")
    parser.add_argument("--preview", default="artifacts/rastermason-checkpoint2-mask-joints.png")
    parser.add_argument("--duration", type=int, default=DURATION)
    args = parser.parse_args()
    if not 1 <= args.duration <= 12:
        raise SystemExit("--duration must be between 1 and 12 seconds")
    render_walk(Path(args.source), Path(args.output), Path(args.preview), args.duration)
    print(f"Rendered {FPS * args.duration} frames at {FPS} fps: {args.output} ({Path(args.output).stat().st_size} bytes)")
    print(f"Rig preview: {args.preview} ({Path(args.preview).stat().st_size} bytes)")


if __name__ == "__main__":
    main()
