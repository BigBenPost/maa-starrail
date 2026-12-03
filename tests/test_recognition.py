from pathlib import Path
import hashlib
import json

import cv2
import numpy as np
import pytest

from maa_starrail.domain import OrderState, decide
from maa_starrail.native import observe, validate_frame
from maa_starrail.models import ASSETS

FIXTURES = Path(__file__).parent / "fixtures"
UI = ["Ready11", "Restock", "Tofu", "Make", "Patience1", "Patience2", "Feed",
      "StorageInfo", "Store", "Slide1", "Slide2", "Slide3", "Slide4"]


def frame(name):
    image = cv2.imread(str(FIXTURES / f"{name}.webp"))
    assert image is not None, f"missing required real sample: {name}"
    return image


@pytest.mark.parametrize("name,expected", [
    ("step22", "Ready11"), ("step42", "Ready11"),
    ("step23", "Restock"), ("step43", "Restock"),
    ("step24", "Tofu"), ("step25", "Make"), ("step26", "Patience1"),
    ("step27", "Patience2"), ("step28", "Feed"), ("step29", "StorageInfo"),
    ("step30", "Store"), ("step31", "Store"), ("audit1", "Store"),
    ("step32", "Slide1"), ("step44", "Slide1"), ("audit5", "Slide1"),
    ("step33", "Slide2"), ("step34", "Slide3"), ("audit6", "Slide3"),
    ("step35", "Slide4"), ("audit7", "Slide4"),
    ("step1", None), ("step20", None), ("step38", None), ("audit26", None)])
def test_ui_positive_and_confusing_negative_frames(native, name, expected):
    image = frame(name)
    matches = [node for node in UI if native.read(node + "Visual", image).hit]
    assert matches == ([] if expected is None else [expected])


def test_native_same_frame_boxes_replace_report_coordinates(native):
    image = frame("audit26")
    frames = native.controller.frames
    result = observe(native.read, image)
    assert result.scene == "business" and result.score == 30 and result.making_mode
    assert [b.center[0] for b in result.parfait_orders] == [513, 920, 1327, 1734]
    assert result.products[0].center == (696, 680)
    assert result.tofu_stock and not result.unknown
    intent = decide(result, OrderState(), result.captured_at + .1).intent
    assert intent.begin == (696, 680) and intent.end == (513, 284)
    assert native.controller.frames == frames
    assert not native.controller.inputs


def test_arriving_customer_uses_observed_small_icon_boxes(native):
    result = observe(native.read, frame("audit12"))
    assert result.scene == "business" and result.score == 30
    assert len(result.parfait_orders) == len(result.tofu_orders) == 1
    assert 860 < result.parfait_orders[0].center[0] < 920


def test_failure_and_tutorial_are_not_business_success(native):
    assert observe(native.read, frame("step38")).scene == "failed"
    assert observe(native.read, frame("step23")).scene == "unknown"
    assert not native.read("TofuStock", frame("step24")).hit
    assert not native.read("Product", frame("step23")).hit


def test_victory_and_failed_titles_do_not_cross_match(native):
    failed_img = frame("step38")
    assert native.read("FailedTitle", failed_img).hit
    assert not native.read("VictoryTitle", failed_img).hit
    assert observe(native.read, failed_img).scene == "failed"

    victory_tpl = cv2.imread(str(ASSETS / "resource/image/victory.png"))
    assert victory_tpl is not None
    victory_img = failed_img.copy()
    h, w = victory_tpl.shape[:2]
    victory_img[80:80 + h, 800:800 + w] = victory_tpl
    assert native.read("VictoryTitle", victory_img).hit
    assert not native.read("FailedTitle", victory_img).hit
    assert observe(native.read, victory_img).scene == "victory"


@pytest.mark.parametrize("image", [np.zeros((1080, 1920, 3), np.uint8),
                                    np.zeros((720, 1280, 3), np.uint8), None])
def test_invalid_capture_rejected(image):
    with pytest.raises(ValueError):
        validate_frame(image)


def test_every_template_has_reviewed_provenance_and_current_digest():
    provenance = json.loads((ASSETS / "provenance.json").read_text())
    templates = list((ASSETS / "resource/image").glob("*.png"))
    assert templates
    assert {path.stem for path in templates} == set(provenance)
    for path in templates:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == provenance[path.stem]["template_sha256"]
