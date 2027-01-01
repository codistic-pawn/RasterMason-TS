from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter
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
        # Keep torso, sleeves, forearms and hands as one continuous upper-body layer.
        "upper_body": [(0,280),(768,280),(768,830),(0,830)],
        # Separate arm silhouettes so the arms can counter-swing against the legs.
        "left_arm": [(255,330),(220,340),(195,365),(178,420),(164,485),(158,525),(140,565),(125,625),(108,680),(76,699),(68,713),(76,731),(92,741),(105,729),(116,708),(130,721),(141,699),(151,672),(172,615),(193,558),(220,530),(246,495),(264,440),(275,380)],
        "right_arm": [(768-x,y) for x,y in [(255,330),(220,340),(195,365),(178,420),(164,485),(158,525),(140,565),(125,625),(108,680),(76,699),(68,713),(76,731),(92,741),(105,729),(116,708),(130,721),(141,699),(151,672),(172,615),(193,558),(220,530),(246,495),(264,440)]],
        "left_leg": [(280,650),(390,650),(390,760),(380,900),(370,1040),(365,1180),(350,1232),(245,1232),(235,1180),(240,1040),(245,900),(245,760)],
        "right_leg": [(378,650),(488,650),(523,760),(523,900),(528,1040),(530,1180),(520,1232),(415,1232),(400,1180),(395,1040),(390,900),(380,760)],
        "left_shoe": [(215,1210),(350,1210),(355,1260),(345,1295),(300,1310),(215,1300),(205,1270)],
        "right_shoe": [(420,1210),(555,1210),(565,1270),(555,1300),(470,1310),(425,1295),(415,1260)],
    }
    masks = {name: polygon_mask((w, h), points, fg) for name, points in polygons.items()}
    # Preserve the original torso silhouette before subtracting the moving arms.
    torso_base_mask = masks["upper_body"].copy()
    arm_union = ImageChops.lighter(masks["left_arm"], masks["right_arm"])
    # Keep each shoe attached to its trouser leg as one rigid lower-body cutout.
    masks["left_leg"] = ImageChops.lighter(masks["left_leg"], masks["left_shoe"])
    masks["right_leg"] = ImageChops.lighter(masks["right_leg"], masks["right_shoe"])
    # Remove the arm cut-outs from the torso; the articulated arm layers are
    # composited back over the torso after its gait motion.
    masks["upper_body"] = ImageChops.subtract(
        masks["upper_body"],
        arm_union,
    )
    # Keep a 25px overlap at the waist: upper body is composited over the moving legs
    # so the belt/hip seam cannot open during rotation.
    lower_region = Image.new("L", (w, h), 0)
    ImageDraw.Draw(lower_region).rectangle((0, 675, w, h), fill=255)
    upper = masks["upper_body"]
    upper = ImageChops.subtract(upper, ImageChops.multiply(masks["left_leg"], lower_region))
    upper = ImageChops.subtract(upper, ImageChops.multiply(masks["right_leg"], lower_region))
    masks["upper_body"] = upper
    masks.pop("left_shoe")
    masks.pop("right_shoe")

    parts: dict[str, Image.Image] = {}
    for name, mask in masks.items():
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        # Slightly expand only the moving arm cut-outs. The torso remains
        # underneath this overlap, hiding hairline gaps at the shoulder seam.
        render_mask = mask
        if name in {"left_arm", "right_arm"}:
            render_mask = mask.filter(ImageFilter.MaxFilter(9))
        layer.paste(image, (0, 0), render_mask)
        # A small feather suppresses hard polygon edges without erasing outlines.
        alpha = layer.getchannel("A").filter(ImageFilter.GaussianBlur(0.35))
        layer.putalpha(alpha)
        parts[name] = layer

    # When a sleeve swings away, reveal reconstructed shirt fabric rather than
    # the white canvas. Restrict this patch to the torso's original silhouette
    # and the upper-arm zone; sample the actual shirt colour from this artwork.
    shirt_samples = []
    for sy in range(405, 435):
        for sx in range(300, 330):
            rr, gg, bb = image.getpixel((sx, sy))[:3]
            if gg > rr * 1.08 and gg > bb * 1.02:
                shirt_samples.append((rr, gg, bb))
    if shirt_samples:
        shirt_colour = tuple(
            sorted(channel)[len(channel) // 2]
            for channel in zip(*shirt_samples)
        )
        upper_arm_zone = Image.new("L", (w, h), 0)
        ImageDraw.Draw(upper_arm_zone).rectangle((0, 300, w, 585), fill=255)
        patch_mask = ImageChops.multiply(
            ImageChops.multiply(arm_union, torso_base_mask),
            upper_arm_zone,
        ).filter(ImageFilter.GaussianBlur(1.0))
        patch = Image.new("RGBA", (w, h), shirt_colour + (255,))
        parts["upper_body"].alpha_composite(
            Image.composite(patch, Image.new("RGBA", (w, h), (0, 0, 0, 0)), patch_mask)
        )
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
                      pivot: tuple[float, float], angle: float,
                      offset: tuple[int, int] = (0, 0)) -> None:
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
    canvas.alpha_composite(rotated, (left + offset[0], top + offset[1]))


def composite_shifted(canvas: Image.Image, layer: Image.Image, offset_y: int,
                      offset_x: int = 0) -> None:
    bounds = layer.getchannel("A").getbbox()
    if bounds is not None:
        canvas.alpha_composite(
            layer.crop(bounds),
            (bounds[0] + offset_x, bounds[1] + offset_y),
        )


def render_frame(parts: dict[str, Image.Image], frame_index: int, total_frames: int) -> Image.Image:
    phase = 2.0 * math.pi * frame_index / total_frames
    canvas = Image.new("RGBA", SOURCE_SIZE, BACKGROUND + (255,))

    # A full alternating stride: one leg swings forward while the other trails.
    # The raised foot travels visibly; at the opposite half-cycle the roles reverse.
    for prefix, hip, phase_side in [
        ("left",(326,646),phase),
        ("right",(442,646),phase + math.pi),
    ]:
        stride = math.sin(phase_side)
        lift = max(0.0, math.cos(phase_side))
        foot_lift = int(lift * 34.0)
        foot_travel = int(stride * 10.0)
        offset = (foot_travel, -foot_lift)
        # A single connected trouser+shoe layer prevents the foot separating at the cuff.
        composite_rotated(
            canvas, parts[f"{prefix}_leg"], hip,
            stride * 9.0, offset,
        )

    # The torso follows the gait with a small two-beat bounce and counter-sway.
    bounce = int(abs(math.sin(2.0 * phase)) * 9.0)
    sway = int(math.sin(phase) * 5.0)
    composite_shifted(canvas, parts["upper_body"], -bounce, sway)

    # Arms counter-swing: left arm moves opposite the left leg, right arm
    # opposite the right leg. Keep the swing deliberately restrained.
    composite_rotated(
        canvas, parts["left_arm"], (258,338),
        math.sin(phase + math.pi) * 6.0, (sway, -bounce),
    )
    composite_rotated(
        canvas, parts["right_arm"], (510,338),
        math.sin(phase) * 6.0, (sway, -bounce),
    )
    composite_rotated(canvas, parts["head"], (385,300), math.sin(phase) * 2.8,
                      (sway, -bounce))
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
