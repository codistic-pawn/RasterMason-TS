from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from rastermason.character_walk import (
    FPS, JOINTS, SOURCE_SIZE, build_parts, foreground_mask,
    make_rig_preview, render_frame,
)


SOURCE = Path("assets/characters/test-character-front.png")


def test_foreground_mask_and_rig_preview_have_source_dimensions():
    image = Image.open(SOURCE).convert("RGB")
    mask = foreground_mask(image)
    preview = make_rig_preview(image, mask)
    assert mask.size == SOURCE_SIZE
    assert preview.size == SOURCE_SIZE
    assert len(JOINTS) >= 12


def test_character_parts_are_extracted_and_nonempty():
    image = Image.open(SOURCE).convert("RGB")
    parts, _ = build_parts(image)
    expected = {
        "head", "upper_body", "left_arm", "right_arm", "left_leg", "right_leg",
    }
    assert set(parts) == expected
    for part in parts.values():
        assert part.getchannel("A").getbbox() is not None


def test_walk_frame_changes_without_changing_canvas_size():
    image = Image.open(SOURCE).convert("RGB")
    parts, _ = build_parts(image)
    first = render_frame(parts, 0, FPS * 2)
    quarter = render_frame(parts, FPS // 2, FPS * 2)
    opposite = render_frame(parts, (3 * FPS) // 2, FPS * 2)
    assert first.size == SOURCE_SIZE
    assert first.mode == "RGB"
    assert first.tobytes() != quarter.tobytes()
    # The lower body must show a substantial stride, not a nearly static pose.
    lower_first = first.crop((0, 620, SOURCE_SIZE[0], SOURCE_SIZE[1]))
    lower_quarter = quarter.crop((0, 620, SOURCE_SIZE[0], SOURCE_SIZE[1]))
    lower_opposite = opposite.crop((0, 620, SOURCE_SIZE[0], SOURCE_SIZE[1]))
    quarter_motion = sum(ImageStat.Stat(ImageChops.difference(lower_first, lower_quarter)).mean)
    opposite_motion = sum(ImageStat.Stat(ImageChops.difference(lower_first, lower_opposite)).mean)
    assert quarter_motion > 12.0
    assert opposite_motion > 12.0
