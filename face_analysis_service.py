"""
face_analysis_service.py - Computer Vision Service for Face, Eye Movement & Head Pose Telemetry
Uses OpenCV Haar Cascades and iris/pupil luminance localization to measure:
- Single vs multiple face detection with bounding boxes
- Face presence & framing centering
- Eye detection & gaze direction / eye contact estimation
- Eye movement shifts across sampled interview frames
- Head stability (posture fidgeting) & facial composure (smile presence)
- Lighting quality assessment
"""

import math
from typing import Dict, Any, List, Optional, Tuple
import cv2
import numpy as np


# Load OpenCV pre-trained Haar cascades once at module import
_CASCADE_DIR = cv2.data.haarcascades
_FRONTAL_FACE_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_frontalface_default.xml")
_ALT_FACE_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_frontalface_alt2.xml")
_PROFILE_FACE_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_profileface.xml")
_EYE_GLASSES_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_eye_tree_eyeglasses.xml")
_EYE_BASIC_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_eye.xml")
_SMILE_CASCADE = cv2.CascadeClassifier(_CASCADE_DIR + "haarcascade_smile.xml")


def _rect_iou(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> float:
    """Computes Intersection-over-Union between two (x, y, w, h) rectangles."""
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh

    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    if inter == 0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / max(1.0, float(union))


def _deduplicate_faces(rects: List[Tuple[int, int, int, int]], iou_thresh: float = 0.3) -> List[Tuple[int, int, int, int]]:
    """Removes overlapping face boxes, keeping largest boxes first."""
    sorted_rects = sorted([tuple(int(v) for v in r) for r in rects], key=lambda r: r[2] * r[3], reverse=True)
    kept: List[Tuple[int, int, int, int]] = []
    for r in sorted_rects:
        if all(_rect_iou(r, k) < iou_thresh for k in kept):
            kept.append(r)
    return kept


def _detect_all_faces(gray: np.ndarray) -> Tuple[List[Tuple[int, int, int, int]], str]:
    """
    Detects all candidate faces in a grayscale frame.
    Returns: (list of (x, y, w, h) sorted largest-first, primary_orientation).
    """
    faces = _FRONTAL_FACE_CASCADE.detectMultiScale(
        gray, scaleFactor=1.12, minNeighbors=5, minSize=(44, 44)
    )
    if len(faces) == 0:
        faces = _ALT_FACE_CASCADE.detectMultiScale(
            gray, scaleFactor=1.12, minNeighbors=5, minSize=(44, 44)
        )

    if len(faces) > 0:
        kept = _deduplicate_faces(list(faces), iou_thresh=0.25)
        return kept, "frontal"

    # Check if candidate turned head sideways (profile)
    prof_left = _PROFILE_FACE_CASCADE.detectMultiScale(
        gray, scaleFactor=1.15, minNeighbors=5, minSize=(48, 48)
    )
    if len(prof_left) > 0:
        kept = _deduplicate_faces(list(prof_left), iou_thresh=0.25)
        return kept, "profile_left"

    flipped = cv2.flip(gray, 1)
    prof_right = _PROFILE_FACE_CASCADE.detectMultiScale(
        flipped, scaleFactor=1.15, minNeighbors=5, minSize=(48, 48)
    )
    if len(prof_right) > 0:
        img_w = gray.shape[1]
        converted = [(img_w - int(fx) - int(fw), int(fy), int(fw), int(fh)) for fx, fy, fw, fh in prof_right]
        kept = _deduplicate_faces(converted, iou_thresh=0.25)
        return kept, "profile_right"

    return [], "none"


def _estimate_eye_gaze(eye_gray: np.ndarray) -> Tuple[float, float]:
    """
    Estimates normalized pupil/iris centroid (rx, ry) in [0.0, 1.0] inside an eye bounding box.
    Center is (0.5, 0.5). Uses intensity inversion on the central eye band to avoid eyebrows/corners.
    """
    eh, ew = eye_gray.shape[:2]
    if eh < 10 or ew < 10:
        return 0.5, 0.5

    # Crop out top 28% (eyebrow/eyelid) and outer 15% corners to isolate sclera + iris
    y1, y2 = int(eh * 0.28), int(eh * 0.85)
    x1, x2 = int(ew * 0.15), int(ew * 0.85)
    inner = eye_gray[y1:y2, x1:x2]
    if inner.size == 0:
        return 0.5, 0.5

    blurred = cv2.GaussianBlur(inner, (5, 5), 0)
    # Invert so darkest pixels (pupil/iris) carry highest weight
    inv = 255.0 - blurred.astype(np.float32)
    # Suppress background sclera noise below median
    thresh = np.percentile(inv, 72)
    weights = np.maximum(0.0, inv - thresh)

    total_w = float(np.sum(weights))
    if total_w <= 1e-3:
        min_loc = cv2.minMaxLoc(blurred)[2]
        cx_inner = min_loc[0] / max(1.0, float(inner.shape[1] - 1))
        cy_inner = min_loc[1] / max(1.0, float(inner.shape[0] - 1))
        return round(cx_inner, 3), round(cy_inner, 3)

    ys, xs = np.mgrid[0:inner.shape[0], 0:inner.shape[1]]
    cx_inner = float(np.sum(xs * weights) / total_w) / max(1.0, float(inner.shape[1] - 1))
    cy_inner = float(np.sum(ys * weights) / total_w) / max(1.0, float(inner.shape[0] - 1))
    return round(cx_inner, 3), round(cy_inner, 3)


def analyze_frame_bytes(image_bytes: bytes) -> Dict[str, Any]:
    """
    Analyzes a single webcam JPEG/PNG frame for face count, bounding boxes,
    eye contact, gaze direction, head framing, facial composure, and lighting.
    """
    if not image_bytes:
        return {"valid": False, "reason": "Empty image frame"}

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        return {"valid": False, "reason": "Could not decode image frame"}

    img_h, img_w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray_eq = cv2.equalizeHist(gray)

    brightness = float(np.mean(gray))
    if brightness < 45:
        lighting = "Too Dark"
    elif brightness > 215:
        lighting = "Too Bright"
    else:
        lighting = "Good"

    all_faces, orientation = _detect_all_faces(gray_eq)
    face_count = len(all_faces)
    multiple_faces_detected = face_count > 1
    face_boxes = [
        {
            "x": round(bx / max(1.0, float(img_w)), 4),
            "y": round(by / max(1.0, float(img_h)), 4),
            "w": round(bw / max(1.0, float(img_w)), 4),
            "h": round(bh / max(1.0, float(img_h)), 4),
        }
        for (bx, by, bw, bh) in all_faces
    ]

    if face_count == 0:
        return {
            "valid": True,
            "face_detected": False,
            "face_count": 0,
            "multiple_faces_detected": False,
            "face_boxes": [],
            "orientation": "none",
            "eye_contact": False,
            "gaze_direction": "Face Not Visible",
            "gaze_x": 0.5,
            "gaze_y": 0.5,
            "eyes_detected": 0,
            "face_cx": None,
            "face_cy": None,
            "face_centered": False,
            "smiling": False,
            "brightness": round(brightness, 1),
            "lighting": lighting
        }

    fx, fy, fw, fh = all_faces[0]
    face_cx = round((fx + fw / 2.0) / max(1.0, float(img_w)), 3)
    face_cy = round((fy + fh / 2.0) / max(1.0, float(img_h)), 3)
    face_centered = (0.28 <= face_cx <= 0.72) and (0.22 <= face_cy <= 0.78)

    if orientation != "frontal":
        gaze_dir = "Looking Left" if orientation == "profile_left" else "Looking Right"
        return {
            "valid": True,
            "face_detected": True,
            "face_count": face_count,
            "multiple_faces_detected": multiple_faces_detected,
            "face_boxes": face_boxes,
            "orientation": orientation,
            "eye_contact": False,
            "gaze_direction": gaze_dir,
            "gaze_x": 0.2 if orientation == "profile_left" else 0.8,
            "gaze_y": 0.5,
            "eyes_detected": 0,
            "face_cx": face_cx,
            "face_cy": face_cy,
            "face_centered": face_centered,
            "smiling": False,
            "brightness": round(brightness, 1),
            "lighting": lighting
        }

    # Upper 55% of face ROI for eye detection
    upper_h = max(20, int(fh * 0.55))
    face_upper = gray[fy : fy + upper_h, fx : fx + fw]

    eyes = _EYE_GLASSES_CASCADE.detectMultiScale(
        face_upper, scaleFactor=1.08, minNeighbors=4, minSize=(int(fw * 0.12), int(fh * 0.1))
    )
    if len(eyes) == 0:
        eyes = _EYE_BASIC_CASCADE.detectMultiScale(
            face_upper, scaleFactor=1.1, minNeighbors=4, minSize=(int(fw * 0.12), int(fh * 0.1))
        )

    # Filter overlapping eye detections and keep at most 2 clearest eyes
    sorted_eyes = sorted(eyes, key=lambda e: e[2] * e[3], reverse=True)
    kept_eyes = []
    for ex, ey, ew, eh in sorted_eyes:
        ecx = ex + ew / 2.0
        if all(abs(ecx - (kx + kw / 2.0)) > fw * 0.18 for kx, ky, kw, kh in kept_eyes):
            kept_eyes.append((int(ex), int(ey), int(ew), int(eh)))
        if len(kept_eyes) == 2:
            break

    gaze_xs = []
    gaze_ys = []
    for ex, ey, ew, eh in kept_eyes:
        eye_roi = face_upper[ey : ey + eh, ex : ex + ew]
        gx, gy = _estimate_eye_gaze(eye_roi)
        gaze_xs.append(gx)
        gaze_ys.append(gy)

    if gaze_xs:
        avg_gx = round(float(np.mean(gaze_xs)), 3)
        avg_gy = round(float(np.mean(gaze_ys)), 3)
        dx = avg_gx - 0.5
        dy = avg_gy - 0.5

        if abs(dx) <= 0.16 and abs(dy) <= 0.18:
            gaze_direction = "Centered (Camera)"
            eye_contact = True
        elif abs(dx) > abs(dy):
            gaze_direction = "Looking Left" if dx < 0 else "Looking Right"
            eye_contact = False
        else:
            gaze_direction = "Looking Up" if dy < 0 else "Looking Down"
            eye_contact = False
    else:
        # Frontal face is visible; eye cascade may miss momentarily during blinks or glare
        avg_gx, avg_gy = 0.5, 0.5
        gaze_direction = "Frontal (Eyes Partially Occluded)"
        eye_contact = face_centered

    # Lower 45% of face ROI for smile / relaxed expression
    lower_y = fy + int(fh * 0.55)
    face_lower = gray[lower_y : fy + fh, fx : fx + fw]
    smiles = _SMILE_CASCADE.detectMultiScale(
        face_lower, scaleFactor=1.4, minNeighbors=18, minSize=(int(fw * 0.25), int(fh * 0.12))
    )
    smiling = len(smiles) > 0

    return {
        "valid": True,
        "face_detected": True,
        "face_count": face_count,
        "multiple_faces_detected": multiple_faces_detected,
        "face_boxes": face_boxes,
        "orientation": "frontal",
        "eye_contact": bool(eye_contact),
        "gaze_direction": gaze_direction,
        "gaze_x": avg_gx,
        "gaze_y": avg_gy,
        "eyes_detected": len(kept_eyes),
        "face_cx": face_cx,
        "face_cy": face_cy,
        "face_centered": bool(face_centered),
        "smiling": bool(smiling),
        "brightness": round(brightness, 1),
        "lighting": lighting
    }


def aggregate_face_telemetry(frame_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregates per-frame webcam measurements across a question or full session
    into objective visual communication metrics and observations.
    """
    valid_frames = [f for f in (frame_results or []) if f and f.get("valid")]
    total = len(valid_frames)

    if total == 0:
        return {
            "frames_analyzed": 0,
            "face_detected_pct": 0.0,
            "eye_contact_pct": 0.0,
            "head_stability_score": 0.0,
            "smile_composure_pct": 0.0,
            "eye_movement_shifts": 0,
            "centered_framing_pct": 0.0,
            "dominant_gaze": "Unavailable",
            "lighting_quality": "Unavailable",
            "multiple_faces_frames": 0,
            "multiple_faces_pct": 0.0,
            "max_faces_detected": 0,
            "visual_score": 0.0,
            "visual_pros": [],
            "visual_cons": ["No camera frames were captured during this answer."],
            "gaze_breakdown": {}
        }

    frontal_frames = [f for f in valid_frames if f.get("face_detected") and f.get("orientation") == "frontal"]
    any_face_frames = [f for f in valid_frames if f.get("face_detected")]
    eye_contact_frames = [f for f in valid_frames if f.get("eye_contact")]
    centered_frames = [f for f in valid_frames if f.get("face_centered")]
    smiling_frames = [f for f in valid_frames if f.get("smiling")]
    multi_face_frames = [f for f in valid_frames if f.get("multiple_faces_detected") or f.get("face_count", 0) > 1]

    multiple_faces_frames = len(multi_face_frames)
    multiple_faces_pct = round((multiple_faces_frames / total) * 100.0, 1)
    max_faces_detected = max([int(f.get("face_count", 1 if f.get("face_detected") else 0)) for f in valid_frames])

    face_detected_pct = round((len(frontal_frames) / total) * 100.0, 1)
    eye_contact_pct = round((len(eye_contact_frames) / total) * 100.0, 1)
    centered_framing_pct = round((len(centered_frames) / total) * 100.0, 1)
    smile_composure_pct = round((len(smiling_frames) / max(1, len(frontal_frames))) * 100.0, 1) if frontal_frames else 0.0

    # Head stability from variance of face center across frames
    cxs = [f["face_cx"] for f in any_face_frames if f.get("face_cx") is not None]
    cys = [f["face_cy"] for f in any_face_frames if f.get("face_cy") is not None]
    if len(cxs) >= 2:
        motion_std = math.sqrt(float(np.var(cxs)) + float(np.var(cys)))
        # Ideal minimal natural movement <= 0.03; high fidgeting >= 0.14
        head_stability_score = round(max(25.0, min(100.0, 100.0 - max(0.0, motion_std - 0.015) * 600.0)), 1)
    elif len(cxs) == 1:
        head_stability_score = 80.0
    else:
        head_stability_score = 0.0

    # Count eye movement / gaze direction transitions
    gaze_labels = [f.get("gaze_direction", "Unknown") for f in valid_frames]
    eye_shifts = 0
    for i in range(1, len(gaze_labels)):
        if gaze_labels[i] != gaze_labels[i - 1]:
            eye_shifts += 1

    gaze_breakdown: Dict[str, int] = {}
    for g in gaze_labels:
        gaze_breakdown[g] = gaze_breakdown.get(g, 0) + 1
    dominant_gaze = max(gaze_breakdown.items(), key=lambda x: x[1])[0]

    # Lighting consensus
    lightings = [f.get("lighting", "Good") for f in valid_frames]
    lighting_quality = max(set(lightings), key=lightings.count)

    # Composite Visual Presence Score (0-100)
    # Weights: Eye Contact 45%, Face Presence & Framing 25%, Head Stability 20%, Facial Composure 10%
    framing_component = (face_detected_pct * 0.6 + centered_framing_pct * 0.4)
    composure_component = min(100.0, 55.0 + smile_composure_pct * 0.9) if frontal_frames else 0.0

    visual_score = round(
        eye_contact_pct * 0.45 +
        framing_component * 0.25 +
        head_stability_score * 0.20 +
        composure_component * 0.10,
        1
    )
    visual_score = max(0.0, min(100.0, visual_score))

    # Factual pros & cons derived directly from measured telemetry
    visual_pros = []
    visual_cons = []

    if eye_contact_pct >= 70:
        visual_pros.append(f"Strong camera eye contact maintained across {eye_contact_pct}% of sampled frames.")
    elif eye_contact_pct >= 45:
        visual_cons.append(f"Moderate eye contact ({eye_contact_pct}%); gaze drifted away from the camera lens periodically.")
    else:
        visual_cons.append(f"Low direct camera eye contact ({eye_contact_pct}%); practice looking directly at the webcam lens while speaking.")

    if head_stability_score >= 78:
        visual_pros.append(f"Composed, steady posture and minimal head fidgeting ({head_stability_score}/100 stability).")
    elif head_stability_score > 0:
        visual_cons.append(f"Noticeable head movement during delivery ({head_stability_score}/100 stability); try keeping shoulders & head steady.")

    if face_detected_pct < 70:
        visual_cons.append(f"Frontal face visibility dropped to {face_detected_pct}% — avoid turning away from the screen.")
    elif centered_framing_pct >= 75:
        visual_pros.append(f"Well-framed camera posture ({centered_framing_pct}% centered).")

    if smile_composure_pct >= 12:
        visual_pros.append("Warm, approachable facial composure observed during responses.")
    elif frontal_frames:
        visual_cons.append("Expression appeared tense/neutral throughout; brief natural smiles convey confidence.")

    if lighting_quality != "Good":
        visual_cons.append(f"Camera lighting flagged as '{lighting_quality}' — improve front-facing lighting for clearer presence.")

    shift_rate = eye_shifts / max(1, total - 1)
    if total >= 4 and shift_rate > 0.55:
        visual_cons.append(f"Frequent eye-gaze shifts detected ({eye_shifts} transitions across {total} samples), suggesting note-reading or distraction.")

    if multiple_faces_frames > 0:
        visual_cons.insert(
            0,
            f"⚠️ Multiple faces detected in {multiple_faces_frames}/{total} frames ({multiple_faces_pct}%, max {max_faces_detected} faces) — interviews should be conducted alone in frame."
        )
        visual_score = max(0.0, round(visual_score - min(20.0, multiple_faces_pct * 0.25), 1))

    return {
        "frames_analyzed": total,
        "face_detected_pct": face_detected_pct,
        "eye_contact_pct": eye_contact_pct,
        "head_stability_score": head_stability_score,
        "smile_composure_pct": smile_composure_pct,
        "eye_movement_shifts": eye_shifts,
        "centered_framing_pct": centered_framing_pct,
        "dominant_gaze": dominant_gaze,
        "lighting_quality": lighting_quality,
        "multiple_faces_frames": multiple_faces_frames,
        "multiple_faces_pct": multiple_faces_pct,
        "max_faces_detected": max_faces_detected,
        "visual_score": visual_score,
        "visual_pros": visual_pros,
        "visual_cons": visual_cons,
        "gaze_breakdown": gaze_breakdown
    }
