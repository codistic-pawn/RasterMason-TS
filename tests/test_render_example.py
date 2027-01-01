from rastermason.render_example import FPS, HEIGHT, WIDTH, render_frame


def test_frame_dimensions_and_rgb_mode():
    frame = render_frame(0, FPS * 2)
    assert frame.size == (WIDTH, HEIGHT)
    assert frame.mode == "RGB"


def test_walk_cycle_changes_character_pose():
    total = FPS * 2
    first = render_frame(0, total)
    quarter = render_frame(FPS // 2, total)
    assert first.tobytes() != quarter.tobytes()
