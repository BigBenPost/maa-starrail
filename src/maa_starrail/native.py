"""MaaFramework adapter. The memory backend cannot send desktop input."""

from importlib.metadata import version
import json
from pathlib import Path
import re
import time
from types import SimpleNamespace
from uuid import uuid4

import cv2
import numpy as np
from maa.controller import CustomController
from maa.library import Library
from maa.resource import Resource
from maa.tasker import Tasker

from .domain import Box, Observation
from .lifecycle import wait_job
from .models import ASSETS, check_models


class MemoryController(CustomController):
    def __init__(self):
        super().__init__()
        self.image = np.zeros((1080, 1920, 3), np.uint8)
        self.inputs = []
        self.frames = 0

    def connect(self):
        return True

    def request_uuid(self):
        return "maa-starrail-memory-no-desktop"

    def get_features(self):
        return 0

    def screencap(self):
        self.frames += 1
        return self.image.copy()

    def reject_input(self, *args):
        self.inputs.append(args)
        return False

    click = swipe = touch_down = touch_move = touch_up = reject_input
    click_key = input_text = key_down = key_up = reject_input
    start_app = stop_app = reject_input


def configure_sdk(log_dir: str = ""):
    if version("maafw").removeprefix("v") != "5.16.1" or Library.version() != "v5.16.1":
        raise RuntimeError(f"unexpected SDK: binding={version('maafw')}, library={Library.version()}")
    if not Tasker.set_log_dir(log_dir) or not Tasker.set_save_draw(False):
        raise RuntimeError("cannot configure SDK evidence options")


def load_resource(models: Path, budget=None):
    check_models(models)
    resource = Resource()
    if not resource.use_cpu():
        raise RuntimeError("cannot select CPU inference")
    for bundle in (models, ASSETS / "resource"):
        wait_job(resource.post_bundle(str(bundle)), seconds=20, budget=budget)
    return resource


def validate_frame(image):
    if image is None or image.dtype != np.uint8 or image.shape != (1080, 1920, 3):
        raise ValueError("expected 1920x1080 uint8 BGR client pixels")
    if float(image.std()) < 3:
        raise ValueError("blank or near-uniform frame")


def _load_template_specs():
    pipeline = json.loads((ASSETS / "resource" / "pipeline" / "kitchen.json").read_text(encoding="utf-8"))
    specs = {}
    for name, node in pipeline.items():
        if node.get("recognition") != "TemplateMatch" or node.get("green_mask"):
            continue
        tpls = node["template"] if isinstance(node["template"], list) else [node["template"]]
        threshs = node.get("threshold", 0.7)
        if not isinstance(threshs, list):
            threshs = [threshs] * len(tpls)
        roi = tuple(node["roi"])
        loaded = []
        for rel, thr in zip(tpls, threshs):
            img = cv2.imread(str(ASSETS / "resource" / "image" / rel))
            if img is not None:
                loaded.append((img, float(thr)))
        if loaded:
            specs[name] = (roi, tuple(loaded))
    return specs


def _fast_template_match(roi, templates, image):
    rx, ry, rw, rh = roi
    patch = image[ry:ry + rh, rx:rx + rw]
    hits = []
    for tpl, thr in templates:
        th, tw = tpl.shape[:2]
        if patch.shape[0] < th or patch.shape[1] < tw:
            continue
        res = cv2.matchTemplate(patch, tpl, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where(res >= thr)
        if not len(xs):
            continue
        scores = res[ys, xs]
        order = np.argsort(-scores)
        dx_lim = max(15, tw // 2)
        dy_lim = max(15, th // 2)
        for idx in order:
            px, py = int(xs[idx]), int(ys[idx])
            bx, by = rx + px, ry + py
            if not any(abs(bx - h.box[0]) < dx_lim and abs(by - h.box[1]) < dy_lim for h in hits):
                hits.append(SimpleNamespace(box=(bx, by, tw, th), score=float(scores[idx])))
    return SimpleNamespace(hit=bool(hits), filtered_results=hits, all_results=hits)


class Reader:
    def __init__(self, resource, tasker, budget=None):
        self.resource = resource
        self.tasker = tasker
        self.budget = budget
        self._templates = _load_template_specs()

    def __call__(self, name, image):
        if self.budget:
            self.budget.check()
        spec = self._templates.get(name)
        if spec is not None:
            return _fast_template_match(spec[0], spec[1], image)
        node = self.resource.get_node_object(name)
        if node is None:
            raise ValueError(f"missing recognition node: {name}")
        job = wait_job(self.tasker.post_recognition(node.recognition.type,
                       node.recognition.param, image), budget=self.budget, require_success=False)
        detail = job.get()
        if not detail or not detail.nodes or detail.nodes[-1].recognition is None:
            raise RuntimeError(f"recognition unavailable: {name}")
        return detail.nodes[-1].recognition


def boxes(detail):
    return tuple(Box(*result.box) for result in detail.filtered_results)


_SCORE_TARGETS = r"[1-9]\d{1,3}00|18888|400|800"


def score_pair(detail):
    pairs = []
    for item in detail.filtered_results:
        text = item.text.replace(" ", "").replace("／", "/")
        match = (
            re.fullmatch(r"(\d{1,5})/(\d{3,5})", text)
            or re.fullmatch(rf"(\d{{1,5}}?)1({_SCORE_TARGETS})", text)
            or re.fullmatch(rf"(\d{{1,5}})({_SCORE_TARGETS})", text)
        )
        if match and item.score >= .78:
            pairs.append((int(match[1]), int(match[2])))
    return pairs[0] if len(pairs) == 1 else None


def score_value(detail):
    pair = score_pair(detail)
    return pair[0] if pair is not None else None


def check_identity(read, image, uid):
    detail = read("Identity", image)
    return any(item.score >= .9 and re.fullmatch(r"UID[:：]?" + re.escape(uid),
               item.text.replace(" ", ""), re.IGNORECASE) for item in detail.all_results)


def _dedupe_boxes(items, dist=25):
    kept = []
    for box in items:
        if not any(abs(box.center[0] - k.center[0]) < dist and abs(box.center[1] - k.center[1]) < dist for k in kept):
            kept.append(box)
    return tuple(kept)


def _cooked_taiyaki(image, detail):
    out = []
    for box in boxes(detail):
        cx, cy = box.center
        patch = image[max(0, cy - 12):cy + 12, max(0, cx - 12):cx + 12]
        if patch.size and float(patch[:, :, 2].mean()) > 160 and float(patch[:, :, 2].mean() - patch[:, :, 0].mean()) > 135:
            out.append(box)
    return tuple(out)


def _measure_patience(image, orders) -> tuple[tuple[int, float], ...]:
    clusters: list[int] = []
    for box in orders:
        cx = box.center[0]
        if not any(abs(cx - c) < 60 for c in clusters):
            clusters.append(cx)
    out: list[tuple[int, float]] = []
    for cx in clusters:
        x0, x1 = max(0, cx - 115), min(image.shape[1], cx - 85)
        if x1 <= x0:
            continue
        row = image[425, x0:x1]
        sat = row.max(axis=1).astype(int) - row.min(axis=1).astype(int)
        bx = x0 + int(np.argmax(sat))
        col = image[200:440, max(0, bx - 2):min(image.shape[1], bx + 3)].mean(axis=1)
        col_sat = col.max(axis=1) - col.min(axis=1)
        filled = int((col_sat > 35).sum())
        out.append((cx, round(filled / 240.0, 3)))
    return tuple(out)


def observe(read, image, *, frame_id=None, captured_at=None, cached_score=None):
    validate_frame(image)
    when = time.monotonic() if captured_at is None else captured_at
    identity = frame_id or uuid4().hex
    if read("FailedTitle", image).hit:
        return Observation(identity, when, "failed", None)
    if read("VictoryTitle", image).hit:
        return Observation(identity, when, "victory", None)
    if not read("BusinessClock", image).hit:
        if score_pair(read("Score", image)) is None:
            return Observation(identity, when, "unknown", None, unknown=("business_clock_absent",))
    names = ["MakingMode", "FeverMode", "Product", "ParfaitOrder", "TofuOrder", "TofuStock",
             "TaiyakiOrder", "TaiyakiStock", "DoudoudouOrder", "QiuqiuqiuOrder",
             "YuyuyuOrder", "DouyudouOrder", "MatabingdouOrder",
             "StrawberryOrder", "BlueberryOrder", "TofuBowlOrder",
             "DoudoudouProduct", "YuyuyuProduct",
             "QiuqiuqiuProduct", "DouyudouProduct", "MatabingdouProduct"]
    if cached_score is None:
        names.append("Score")
    facts = {name: read(name, image) for name in names}
    pair = cached_score if cached_score is not None else score_pair(facts["Score"])
    score = pair[0] if pair is not None else None
    target_score = pair[1] if pair is not None else None
    tub = image[780:840, 320:420]
    ice_cream_ready = bool(float(tub[:, :, 2].mean()) > float(tub[:, :, 0].mean()) + 20)
    tofu_stock = boxes(facts["TofuStock"])
    taiyaki_stock = _cooked_taiyaki(image, facts["TaiyakiStock"])
    auto_restock = not facts["MakingMode"].hit and (bool(tofu_stock) or bool(taiyaki_stock))
    parfait_orders = _dedupe_boxes(boxes(facts["ParfaitOrder"]))
    tofu_orders = boxes(facts["TofuOrder"])
    taiyaki_orders = boxes(facts["TaiyakiOrder"])
    doudoudou_orders = _dedupe_boxes(boxes(facts["DoudoudouOrder"]))
    qiuqiuqiu_orders = _dedupe_boxes(boxes(facts["QiuqiuqiuOrder"]))
    yuyuyu_orders = _dedupe_boxes(boxes(facts["YuyuyuOrder"]))
    douyudou_orders = _dedupe_boxes(boxes(facts["DouyudouOrder"]))
    matabingdou_orders = _dedupe_boxes(boxes(facts["MatabingdouOrder"]))
    strawberry_orders = _dedupe_boxes(boxes(facts["StrawberryOrder"]))
    blueberry_orders = _dedupe_boxes(boxes(facts["BlueberryOrder"]))
    tofu_bowl_orders = _dedupe_boxes(boxes(facts["TofuBowlOrder"]))
    all_orders = (
        parfait_orders + tofu_orders + taiyaki_orders + doudoudou_orders
        + qiuqiuqiu_orders + yuyuyu_orders + douyudou_orders + matabingdou_orders
        + strawberry_orders + blueberry_orders + tofu_bowl_orders
    )
    return Observation(identity, when, "business", score,
                       products=boxes(facts["Product"]),
                       parfait_orders=parfait_orders,
                       tofu_orders=tofu_orders,
                       tofu_stock=tofu_stock,
                       taiyaki_orders=taiyaki_orders,
                       taiyaki_stock=taiyaki_stock,
                       doudoudou_orders=doudoudou_orders,
                       qiuqiuqiu_orders=qiuqiuqiu_orders,
                       yuyuyu_orders=yuyuyu_orders,
                       douyudou_orders=douyudou_orders,
                       matabingdou_orders=matabingdou_orders,
                       strawberry_orders=strawberry_orders,
                       blueberry_orders=blueberry_orders,
                       tofu_bowl_orders=tofu_bowl_orders,
                       doudoudou_products=boxes(facts["DoudoudouProduct"]),
                       yuyuyu_products=boxes(facts["YuyuyuProduct"]),
                       qiuqiuqiu_products=boxes(facts["QiuqiuqiuProduct"]),
                       douyudou_products=boxes(facts["DouyudouProduct"]),
                       matabingdou_products=boxes(facts["MatabingdouProduct"]),
                       making_mode=facts["MakingMode"].hit or auto_restock,
                       unknown=() if score is not None else ("score_unreadable",),
                       target_score=target_score,
                       ice_cream_ready=ice_cream_ready,
                       auto_restock=auto_restock,
                       fever_mode=facts["FeverMode"].hit,
                       customer_patience=_measure_patience(image, all_orders))


class OfflineSession:
    def __init__(self, models: Path):
        configure_sdk()
        self.resource = load_resource(models)
        self.controller = MemoryController()
        if not self.controller.set_screenshot_use_raw_size(True):
            raise RuntimeError("raw client coordinates unavailable")
        wait_job(self.controller.post_connection())
        self.tasker = Tasker()
        if not self.tasker.bind(self.resource, self.controller) or not self.tasker.inited:
            raise RuntimeError("memory tasker failed to initialize")
        self.read = Reader(self.resource, self.tasker)

    def close(self):
        wait_job(self.tasker.post_stop())
        if self.tasker.running or self.controller.inputs:
            raise RuntimeError("offline session sent unexpected input or did not stop")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
