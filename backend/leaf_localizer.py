"""Multi-region plant leaf localization using foliage proposals + grid tiling +
batched MobileNetV2 leaf/non-leaf verification.

Designed so that a full camera frame containing a human, animal, building, phone,
or other objects alongside a plant leaf is NOT rejected or classified blindly as
a single whole frame. Only verified leaf region crops are passed to the disease
classifier.
"""

from __future__ import annotations

import numpy as np
from PIL import Image
import torch


def compute_iou(box_a, box_b) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw = max(0, ix2 - ix1)
    ih = max(0, iy2 - iy1)
    inter = iw * ih
    if inter == 0:
        return 0.0
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    denom = area_a + area_b - inter
    return inter / denom if denom > 0 else 0.0


def non_max_suppression(candidates, iou_threshold: float = 0.35, max_keep: int = 3):
    """Keep highest-confidence, spatially distinct leaf boxes."""
    ordered = sorted(candidates, key=lambda item: item["leaf_confidence"], reverse=True)
    kept = []
    for cand in ordered:
        # Also drop boxes that are heavily contained inside an already kept higher-confidence box
        keep = True
        for existing in kept:
            if compute_iou(cand["box"], existing["box"]) >= iou_threshold:
                keep = False
                break
            ax1, ay1, ax2, ay2 = cand["box"]
            ex1, ey1, ex2, ey2 = existing["box"]
            ix1, iy1 = max(ax1, ex1), max(ay1, ey1)
            ix2, iy2 = min(ax2, ex2), min(ay2, ey2)
            inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
            cand_area = max(1, (ax2 - ax1) * (ay2 - ay1))
            if inter / cand_area >= 0.72:
                keep = False
                break
        if keep:
            kept.append(cand)
            if len(kept) >= max_keep:
                break
    return kept


def _connected_component_boxes(mask: np.ndarray, min_cells: int = 3, max_boxes: int = 6):
    """Simple fast 4-connected BFS on a downsampled boolean foliage grid."""
    h, w = mask.shape
    visited = np.zeros_like(mask, dtype=bool)
    boxes = []

    for r in range(h):
        for c in range(w):
            if not mask[r, c] or visited[r, c]:
                continue
            stack = [(r, c)]
            visited[r, c] = True
            min_r = max_r = r
            min_c = max_c = c
            count = 0

            while stack:
                cr, cc = stack.pop()
                count += 1
                if cr < min_r:
                    min_r = cr
                if cr > max_r:
                    max_r = cr
                if cc < min_c:
                    min_c = cc
                if cc > max_c:
                    max_c = cc
                for nr, nc in ((cr - 1, cc), (cr + 1, cc), (cr, cc - 1), (cr, cc + 1)):
                    if 0 <= nr < h and 0 <= nc < w and mask[nr, nc] and not visited[nr, nc]:
                        visited[nr, nc] = True
                        stack.append((nr, nc))

            if count >= min_cells:
                boxes.append((count, min_c / w, min_r / h, (max_c + 1) / w, (max_r + 1) / h))

    boxes.sort(key=lambda item: item[0], reverse=True)
    return [item[1:] for item in boxes[:max_boxes]]


def _foliage_candidate_boxes(pil_image: Image.Image, width: int, height: int):
    """Propose regions with leaf-like chromaticity (green / olive / yellow-green).

    Excludes skin-like reddish hues, gray/white walls, blue sky, and very dark shadows.
    These are ONLY proposals — every crop is verified by the neural leaf_detector.pth model.
    """
    small_w, small_h = 64, 48
    hsv = np.asarray(pil_image.resize((small_w, small_h), Image.BILINEAR).convert("HSV"), dtype=np.uint8)
    hue = hsv[:, :, 0].astype(np.float32) * (360.0 / 255.0)
    sat = hsv[:, :, 1].astype(np.float32) / 255.0
    val = hsv[:, :, 2].astype(np.float32) / 255.0

    # Plant foliage hues: yellow-green/olive/emerald under indoor or outdoor webcam lighting.
    # Skin tones typically sit at 0-28 deg or 335-360 deg, so they are naturally excluded.
    foliage_mask = (hue >= 32.0) & (hue <= 175.0) & (sat >= 0.12) & (val >= 0.10) & (val <= 0.97)

    raw_boxes = _connected_component_boxes(foliage_mask, min_cells=4, max_boxes=6)
    proposals = []
    for nx1, ny1, nx2, ny2 in raw_boxes:
        bw = nx2 - nx1
        bh = ny2 - ny1
        # Ignore tiny noise speckles or pure full-frame blobs (covered separately)
        if bw < 0.08 or bh < 0.08:
            continue
        # Tight padding keeps leaf edges & borders without pulling in surrounding human/objects
        pad_x = max(0.02, bw * 0.10)
        pad_y = max(0.02, bh * 0.10)
        x1 = int(max(0, round((nx1 - pad_x) * width)))
        y1 = int(max(0, round((ny1 - pad_y) * height)))
        x2 = int(min(width, round((nx2 + pad_x) * width)))
        y2 = int(min(height, round((ny2 + pad_y) * height)))
        if (x2 - x1) >= 48 and (y2 - y1) >= 48:
            proposals.append((x1, y1, x2, y2, "foliage"))
    return proposals


def _grid_candidate_boxes(width: int, height: int):
    """Multi-scale overlapping tiles so leaves of any size/color (including brown blighted leaves)
    anywhere in the frame are proposed independently of surrounding humans or objects."""
    boxes = []

    # 0. Tight inner center crop (person holding a leaf right in front of webcam)
    boxes.append((
        int(width * 0.25), int(height * 0.20),
        int(width * 0.75), int(height * 0.80),
        "inner_center",
    ))

    # 1. Center crop (hand-held leaf in front of camera)
    boxes.append((
        int(width * 0.18), int(height * 0.15),
        int(width * 0.82), int(height * 0.85),
        "center",
    ))

    # 2. 2x2 overlapping tiles
    step_x = int(width * 0.55)
    step_y = int(height * 0.55)
    for ox in (0, max(0, width - step_x)):
        for oy in (0, max(0, height - step_y)):
            boxes.append((ox, oy, min(width, ox + step_x), min(height, oy + step_y), "grid2"))

    # 3. Left / middle / right thirds (useful when a person stands beside a plant)
    third_w = int(width * 0.42)
    for start_frac in (0.0, 0.29, 0.58):
        ox = int(width * start_frac)
        boxes.append((ox, int(height * 0.10), min(width, ox + third_w), int(height * 0.90), "strip"))

    # 4. Full frame (only selected if it beats localized crops)
    boxes.append((0, 0, width, height, "full"))
    return boxes


def _dedupe_boxes(boxes, iou_threshold: float = 0.82):
    unique = []
    for x1, y1, x2, y2, source in boxes:
        if (x2 - x1) < 40 or (y2 - y1) < 40:
            continue
        box = (x1, y1, x2, y2)
        if all(compute_iou(box, (u[0], u[1], u[2], u[3])) < iou_threshold for u in unique):
            unique.append((x1, y1, x2, y2, source))
    return unique


def _foliage_ratio(pil_crop: Image.Image) -> float:
    hsv = np.asarray(pil_crop.resize((32, 32), Image.BILINEAR).convert("HSV"), dtype=np.uint8)
    hue = hsv[:, :, 0].astype(np.float32) * (360.0 / 255.0)
    sat = hsv[:, :, 1].astype(np.float32) / 255.0
    val = hsv[:, :, 2].astype(np.float32) / 255.0
    mask = (hue >= 30.0) & (hue <= 178.0) & (sat >= 0.10) & (val >= 0.10) & (val <= 0.97)
    return float(mask.mean())


def detect_leaf_regions(
    pil_image: Image.Image,
    detector,
    preprocess,
    leaf_class_names,
    confidence_threshold: float = 0.85,
    max_regions: int = 3,
):
    """Locate verified plant leaf regions inside a full camera frame.

    Returns a dict:
        {
            "regions": [
                {
                    "box": (x1, y1, x2, y2),
                    "norm_box": {"x": ..., "y": ..., "w": ..., "h": ...},
                    "leaf_confidence": float (0..1),
                    "non_leaf_confidence": float (0..1),
                    "source": str,
                    "crop": PIL.Image,
                },
                ...
            ],
            "max_leaf_confidence": float,
            "max_non_leaf_confidence": float,
            "full_frame_leaf_confidence": float,
            "full_frame_non_leaf_confidence": float,
            "uncertain": bool,
        }
    """
    width, height = pil_image.size
    leaf_index = leaf_class_names.index("leaf")
    non_leaf_index = leaf_class_names.index("non_leaf")

    # Prefer tight foliage proposals first, then multi-scale grid tiles
    raw_proposals = _foliage_candidate_boxes(pil_image, width, height) + _grid_candidate_boxes(width, height)
    proposals = _dedupe_boxes(raw_proposals)[:18]

    crops = [pil_image.crop((x1, y1, x2, y2)) for (x1, y1, x2, y2, _) in proposals]

    # Run inference in tiny micro-batches to keep peak RAM low on constrained hosts (e.g. Render 512 MB)
    # while preserving identical MobileNetV2 predictions.
    prob_chunks = []
    chunk_size = 2
    with torch.inference_mode():
        for start in range(0, len(crops), chunk_size):
            batch = torch.stack([preprocess(crop) for crop in crops[start:start + chunk_size]], dim=0)
            outputs = detector(batch)
            prob_chunks.append(torch.softmax(outputs, dim=1))
            del batch, outputs
    probs = torch.cat(prob_chunks, dim=0)

    verified = []
    max_leaf_conf = 0.0
    max_non_leaf_conf = 0.0
    full_leaf_conf = 0.0
    full_non_leaf_conf = 1.0

    for (x1, y1, x2, y2, source), crop, prob in zip(proposals, crops, probs):
        leaf_conf = float(prob[leaf_index].item())
        non_leaf_conf = float(prob[non_leaf_index].item())

        if source == "full":
            full_leaf_conf = leaf_conf
            full_non_leaf_conf = non_leaf_conf

        if leaf_conf > max_leaf_conf:
            max_leaf_conf = leaf_conf
        if non_leaf_conf > max_non_leaf_conf:
            max_non_leaf_conf = non_leaf_conf

        if leaf_conf < confidence_threshold:
            continue

        area_frac = ((x2 - x1) * (y2 - y1)) / max(1, width * height)
        # Small background corners/clothing patches need higher confidence to avoid false positives
        if area_frac < 0.04 and leaf_conf < 0.92:
            continue

        # Bonus check: avoid large mixed full-frame/grid tiles with almost no plant color
        # unless the leaf detector is very confident (supports dried/brown leaves too).
        if source != "foliage":
            ratio = _foliage_ratio(crop)
            if ratio < 0.04 and leaf_conf < 0.90:
                continue

        # Slightly prefer localized crops over full-frame when confidence is comparable
        rank_score = leaf_conf + (0.04 if source == "foliage" else (0.015 if source != "full" else 0.0))

        verified.append({
            "box": (x1, y1, x2, y2),
            "norm_box": {
                "x": round(x1 / width, 4),
                "y": round(y1 / height, 4),
                "w": round((x2 - x1) / width, 4),
                "h": round((y2 - y1) / height, 4),
            },
            "leaf_confidence": leaf_conf,
            "non_leaf_confidence": non_leaf_conf,
            "rank_score": rank_score,
            "source": source,
            "crop": crop,
        })

    # If localized crops were found, drop the "full" box so we always analyze tight leaf regions
    localized_only = [item for item in verified if item["source"] != "full"]
    pool = localized_only if localized_only else verified

    # Rank by localized preference + confidence before NMS
    pool.sort(key=lambda item: item["rank_score"], reverse=True)
    kept = []
    for cand in pool:
        if any(compute_iou(cand["box"], existing["box"]) >= 0.35 for existing in kept):
            continue
        # Drop boxes mostly nested inside OR loosely wrapping an already-kept tighter box
        ax1, ay1, ax2, ay2 = cand["box"]
        cand_area = max(1, (ax2 - ax1) * (ay2 - ay1))
        overlaps_existing = False
        for existing in kept:
            ex1, ey1, ex2, ey2 = existing["box"]
            existing_area = max(1, (ex2 - ex1) * (ey2 - ey1))
            inter = max(0, min(ax2, ex2) - max(ax1, ex1)) * max(0, min(ay2, ey2) - max(ay1, ey1))
            if inter / cand_area >= 0.72:
                overlaps_existing = True
                break
            if existing["source"] == "foliage" and cand["source"] != "foliage" and inter / existing_area >= 0.72:
                overlaps_existing = True
                break
        if not overlaps_existing:
            kept.append(cand)
            if len(kept) >= max_regions:
                break

    # Remove helper key before returning
    for item in kept:
        item.pop("rank_score", None)

    uncertain = (not kept) and (max_leaf_conf >= 0.40)

    return {
        "regions": kept,
        "max_leaf_confidence": max_leaf_conf,
        "max_non_leaf_confidence": max_non_leaf_conf,
        "full_frame_leaf_confidence": full_leaf_conf,
        "full_frame_non_leaf_confidence": full_non_leaf_conf,
        "uncertain": uncertain,
    }
