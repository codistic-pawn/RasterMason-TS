from pathlib import Path

from PIL import Image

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
        "head", "torso", "left_arm", "right_arm",
        "left_thigh", "right_thigh", "left_shin", "right_shin",
        "left_shoe", "right_shoe",
    }
    assert set(parts) == expected
    for part in parts.values():
        assert part.getchannel("A").getbbox() is not None


def test_walk_frame_changes_without_changing_canvas_size():
    image = Image.open(SOURCE).convert("RGB")
    parts, _ = build_parts(image)
    first = render_frame(parts, 0, FPS * 2)
    quarter = render_frame(parts, FPS // 2, FPS * 2)
    assert first.size == SOURCE_SIZE
    assert first.mode == "RGB"
    assert first.tobytes() != quarter.tobytes()
