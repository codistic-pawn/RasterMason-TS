from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw
import imageio_ffmpeg


WIDTH = 720
HEIGHT = 720
FPS = 24
DURATION_SECONDS = 4
BACKGROUND = (246, 244, 237)
INK = (43, 39, 35)
SKIN = (194, 137, 99)
SHIRT = (72, 125, 83)
TROUSERS = (55, 91, 137)
SHOES = (92, 61, 43)


def point(origin: tuple[float, float], length: float, angle: float) -> tuple[float, float]:
    return (origin[0] + math.sin(angle) * length, origin[1] + math.cos(angle) * length)


def draw_limb(draw: ImageDraw.ImageDraw, a: tuple[float, float],
              b: tuple[float, float], color: tuple[int, int, int],
              width: int, joint_radius: int = 10) -> None:
    draw.line((a, b), fill=INK, width=width + 5)
    draw.line((a, b), fill=color, width=width)
    for x, y in (a, b):
        draw.ellipse((x-joint_radius, y-joint_radius,
                      x+joint_radius, y+joint_radius), fill=INK)
        draw.ellipse((x-joint_radius+3, y-joint_radius+3,
                      x+joint_radius-3, y+joint_radius-3), fill=color)


def render_frame(frame_index: int, total_frames: int) -> Image.Image:
    phase = 2.0 * math.pi * frame_index / max(total_frames, 1)
    stride = math.sin(phase)
    lift = max(0.0, math.cos(phase)) * 17.0

    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw.ellipse((235, 620, 485, 660), fill=(222, 216, 202))

    hip = (360.0, 405.0 - abs(stride) * 5.0)
    shoulder = (360.0, 260.0 - abs(stride) * 5.0)
    neck = (360.0, 220.0)
    head_center = (360.0, 165.0 - abs(stride) * 5.0)

    # Rear arm first, then torso and front arm: deterministic painter order.
    rear_shoulder = (shoulder[0] + 48, shoulder[1] + 12)
    rear_elbow = point(rear_shoulder, 82, -0.55 + stride * 0.35)
    rear_hand = point(rear_elbow, 70, -0.35 - stride * 0.45)
    draw_limb(draw, rear_shoulder, rear_elbow, SKIN, 22, 11)
    draw_limb(draw, rear_elbow, rear_hand, SKIN, 18, 9)

    draw.rounded_rectangle((shoulder[0]-62, shoulder[1]-10,
                            shoulder[0]+62, hip[1]+18),
                           radius=28, fill=INK)
    draw.rounded_rectangle((shoulder[0]-57, shoulder[1]-5,
                            shoulder[0]+57, hip[1]+13),
                           radius=25, fill=SHIRT)
    draw.line((360, 270, 360, 390), fill=(45, 91, 58), width=4)

    # Head and simple original facial features.
    draw.line((360, 205, 360, 232), fill=INK, width=15)
    draw.ellipse((head_center[0]-48, head_center[1]-57,
                  head_center[0]+48, head_center[1]+57),
                 fill=INK)
    draw.ellipse((head_center[0]-44, head_center[1]-53,
                  head_center[0]+44, head_center[1]+53), fill=SKIN)
    draw.arc((head_center[0]-31, head_center[1]-5,
              head_center[0]+31, head_center[1]+42),
             start=5, end=175, fill=INK, width=8)
    draw.ellipse((head_center[0]-20, head_center[1]-7,
                  head_center[0]-12, head_center[1]+1), fill=INK)
    draw.ellipse((head_center[0]+12, head_center[1]-7,
                  head_center[0]+20, head_center[1]+1), fill=INK)
    draw.arc((head_center[0]-30, head_center[1]-45,
              head_center[0]+30, head_center[1]-10),
             start=185, end=355, fill=INK, width=10)

    front_shoulder = (shoulder[0]-48, shoulder[1]+12)
    front_elbow = point(front_shoulder, 82, 0.55 - stride * 0.35)
    front_hand = point(front_elbow, 70, 0.35 + stride * 0.45)
    draw_limb(draw, front_shoulder, front_elbow, SKIN, 22, 11)
    draw_limb(draw, front_elbow, front_hand, SKIN, 18, 9)

    # Alternating two-segment legs with a planted-foot phase.
    for side in (-1, 1):
        leg_phase = phase + (0 if side == -1 else math.pi)
        swing = math.sin(leg_phase)
        leg_lift = max(0.0, math.cos(leg_phase)) * 20.0
        hip_joint = (hip[0] + side * 27, hip[1])
        knee = (hip_joint[0] + swing * 35, hip_joint[1] + 88 - leg_lift * 0.35)
        ankle = (knee[0] + swing * 24, knee[1] + 90 - leg_lift)
        draw_limb(draw, hip_joint, knee, TROUSERS, 29, 13)
        draw_limb(draw, knee, ankle, TROUSERS, 25, 11)
        shoe_end = (ankle[0] + 27 + swing * 7, ankle[1] + 4)
        draw.line((ankle, shoe_end), fill=INK, width=22)
        draw.line((ankle, shoe_end), fill=SHOES, width=16)

    return image


def render_video(output: Path, duration: int = DURATION_SECONDS) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    total_frames = FPS * duration
    writer = imageio_ffmpeg.write_frames(
        str(output), (WIDTH, HEIGHT), fps=FPS,
        codec="libx264", pix_fmt_in="rgb24",
        pix_fmt_out="yuv420p",
        output_params=["-crf", "18", "-movflags", "+faststart"],
    )
    writer.send(None)
    try:
        for index in range(total_frames):
            frame = render_frame(index, total_frames)
            writer.send(frame.tobytes())
    finally:
        writer.close()
    if not output.is_file() or output.stat().st_size < 10_000:
        raise RuntimeError(f"MP4 output missing or unexpectedly small: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the original RasterMason example walk cycle.")
    parser.add_argument("--output", default="artifacts/rastermason-example.mp4")
    parser.add_argument("--duration", type=int, default=DURATION_SECONDS)
    args = parser.parse_args()
    if args.duration < 1 or args.duration > 20:
        raise SystemExit("--duration must be between 1 and 20 seconds")
    output = Path(args.output)
    render_video(output, args.duration)
    print(f"Rendered {FPS * args.duration} frames at {FPS} fps: {output} ({output.stat().st_size} bytes)")
    print(f"Encoder: {imageio_ffmpeg.get_ffmpeg_exe()}")


if __name__ == "__main__":
    main()
