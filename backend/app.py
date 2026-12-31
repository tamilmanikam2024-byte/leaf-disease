
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from datetime import datetime
from email.message import EmailMessage
import hashlib
import html
import os
from pathlib import Path
import io
import json
import re
import smtplib
import ssl
import threading
import time
import uuid

import torch
import torch.nn as nn
from PIL import Image, UnidentifiedImageError
from dotenv import load_dotenv
from torchvision import models, transforms
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from itsdangerous import URLSafeSerializer, BadSignature
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage

try:
    from .care_tips import get_analysis_details
    from .leaf_localizer import detect_leaf_regions
except ImportError:
    from care_tips import get_analysis_details
    from leaf_localizer import detect_leaf_regions

MAX_IMAGE_SIZE = 100 * 1024
MAX_REQUEST_SIZE = 1024 * 1024

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path="",
)
app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_SIZE
CORS(app)


@app.after_request
def add_security_headers(response):
    # Allow Google Identity Services sign-in popup postMessage callback
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    return response

load_dotenv(Path(__file__).resolve().parent / ".env")

app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "leaf-doctor-local-development-only",
)
if os.getenv("RENDER"):
    # Keep CPU thread pools compact on Render's low-memory containers
    torch.set_num_threads(1)

if os.getenv("RENDER") and not os.getenv("FLASK_SECRET_KEY"):
    app.logger.warning(
        "FLASK_SECRET_KEY is not set on Render. Set it in Render Environment Variables for persistent secure sessions."
    )

session_serializer = URLSafeSerializer(
    app.config["SECRET_KEY"],
    salt="leaf-doctor-session",
)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465

BASE_DIR = Path(__file__).resolve().parent.parent

# Existing disease model - do not overwrite
MODEL_PATH = BASE_DIR / "ai_model" / "mobilenetv2_plant.pth"

# New Leaf / Non-Leaf detector
LEAF_MODEL_DIR = BASE_DIR / "ai_model" / "leaf_check"
LEAF_MODEL_PATH = LEAF_MODEL_DIR / "leaf_detector.pth"
LEAF_CLASS_PATH = LEAF_MODEL_DIR / "leaf_class_names.json"

# Tuned for real-world webcam frames (including a human holding a leaf in indoor lighting).
# Disease confidence >= 0.25 returns the real top model prediction (marked low_confidence if < 0.60);
# pure ambiguous noise (< 0.25) reports "Unable to identify disease".
LEAF_CONFIDENCE_THRESHOLD = 0.68
DISEASE_CONFIDENCE_THRESHOLD = 0.25
DISEASE_HIGH_CONFIDENCE_THRESHOLD = 0.60

# Prevent repeated Gmail alerts for the same continuous detection (default: 10 minutes)
DUPLICATE_ALERT_WINDOW_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", "600"))
_recent_alerts = {}
_alerts_lock = threading.Lock()
_model_lock = threading.Lock()

CLASS_NAMES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust",
    "Corn_(maize)___Northern_leaf_blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_measles)",
    "Grape___Leaf_blight_(Isariopsis_leaf_spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_spot",
    "Tomato___Tomato_Yellow_leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_Virus",
    "Tomato___healthy",
]

PREPROCESS = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])

disease_model = None
leaf_detector = None
leaf_class_names = None


def load_leaf_detector():
    global leaf_detector, leaf_class_names

    if leaf_detector is not None:
        return leaf_detector

    with _model_lock:
        if leaf_detector is not None:
            return leaf_detector

        if not LEAF_MODEL_PATH.exists():
            raise RuntimeError(
                f"Leaf detector not found: {LEAF_MODEL_PATH}"
            )

        if not LEAF_CLASS_PATH.exists():
            raise RuntimeError(
                f"Leaf class names not found: {LEAF_CLASS_PATH}"
            )

        with open(LEAF_CLASS_PATH, "r", encoding="utf-8") as file:
            loaded_classes = json.load(file)

        if loaded_classes != ["leaf", "non_leaf"]:
            raise RuntimeError(
                f"Unexpected leaf detector classes: {loaded_classes}"
            )

        model = models.mobilenet_v2(weights=None)
        model.classifier[1] = nn.Linear(
            model.last_channel, 2
        )

        state_dict = torch.load(
            LEAF_MODEL_PATH,
            map_location="cpu",
            weights_only=True,
        )

        model.load_state_dict(state_dict)
        model.eval()
        leaf_class_names = loaded_classes
        leaf_detector = model

    return leaf_detector


def load_disease_model():
    global disease_model

    if disease_model is not None:
        return disease_model

    with _model_lock:
        if disease_model is not None:
            return disease_model

        if not MODEL_PATH.exists():
            raise RuntimeError(f"Disease model not found: {MODEL_PATH}")

        model = models.mobilenet_v2(weights=None)
        model.classifier = nn.Sequential(
            nn.Dropout(p=0.2),
            nn.Linear(model.last_channel, len(CLASS_NAMES)),
        )

        state_dict = torch.load(
            MODEL_PATH,
            map_location="cpu",
            weights_only=True,
        )

        if "classifier.1.1.weight" in state_dict:
            state_dict = dict(state_dict)
            state_dict["classifier.1.weight"] = state_dict.pop(
                "classifier.1.1.weight"
            )
            state_dict["classifier.1.bias"] = state_dict.pop(
                "classifier.1.1.bias"
            )

        model.load_state_dict(state_dict)
        model.eval()
        disease_model = model

    return disease_model


PLACEHOLDER_SMTP_VALUES = {
    "your-account@gmail.com",
    "your-16-character-app-password",
}


def is_smtp_configured():
    sender = os.getenv("SMTP_EMAIL", "").strip()
    password = os.getenv("SMTP_APP_PASSWORD", "").replace(" ", "").strip()
    return bool(
        sender
        and password
        and sender.lower() not in PLACEHOLDER_SMTP_VALUES
        and password.lower() not in PLACEHOLDER_SMTP_VALUES
    )


def _prune_expired_alerts():
    now = time.time()
    expired = [
        key for key, ts in _recent_alerts.items()
        if now - ts > DUPLICATE_ALERT_WINDOW_SECONDS
    ]
    for key in expired:
        _recent_alerts.pop(key, None)


def is_duplicate_alert(recipient, image_data, label, live_mode=False):
    if live_mode:
        # In continuous live monitoring, deduplicate by recipient + disease label across frames
        alert_key = (recipient.lower(), "live", label)
    else:
        digest = hashlib.sha256(image_data).hexdigest()
        alert_key = (recipient.lower(), digest, label)
    with _alerts_lock:
        _prune_expired_alerts()
        return alert_key in _recent_alerts


def mark_alert_sent(recipient, image_data, label, live_mode=False):
    if live_mode:
        alert_key = (recipient.lower(), "live", label)
    else:
        digest = hashlib.sha256(image_data).hexdigest()
        alert_key = (recipient.lower(), digest, label)
    with _alerts_lock:
        _recent_alerts[alert_key] = time.time()


def _encode_jpeg_bytes(pil_image: Image.Image, quality: int = 85) -> bytes:
    buffer = io.BytesIO()
    pil_image.convert("RGB").save(buffer, format="JPEG", quality=quality)
    return buffer.getvalue()


def send_disease_email(
    recipient,
    plant,
    diagnosis,
    confidence,
    leaf_confidence=None,
    description=None,
    care_tips=None,
    is_healthy=False,
    detected_at=None,
    image_data=None,
    image_mimetype="image/jpeg",
):
    sender = os.getenv("SMTP_EMAIL", "").strip()
    password = os.getenv("SMTP_APP_PASSWORD", "").replace(" ", "").strip()

    if (
        not sender
        or not password
        or sender.lower() in PLACEHOLDER_SMTP_VALUES
        or password.lower() in PLACEHOLDER_SMTP_VALUES
    ):
        raise ValueError(
            "SMTP_EMAIL and SMTP_APP_PASSWORD must be configured in backend/.env."
        )

    tips = list(care_tips or [])
    status_label = "Healthy" if is_healthy else "Diseased"
    generated_at = detected_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary_text = (description or "").strip()

    subject = f"Leaf Doctor Disease Alert: {plant} - {diagnosis}"

    text_lines = [
        "----- LEAF DOCTOR DISEASE ALERT -----",
        "",
        f"Detection Date & Time: {generated_at}",
        f"Plant: {plant}",
        f"Disease: {diagnosis}",
        f"Status: {status_label}",
        f"Confidence: {confidence:.2f}%",
    ]
    if leaf_confidence is not None:
        text_lines.append(f"Leaf Check Confidence: {leaf_confidence:.2f}%")

    if summary_text:
        text_lines.extend(["", f"Summary: {summary_text}"])

    if tips:
        text_lines.extend(["", "Basic Treatment Suggestions:"])
        for index, tip in enumerate(tips, start=1):
            text_lines.append(f"{index}. {tip}")

    text_lines.extend([
        "",
        "Note: This result is an AI-assisted prediction, not a confirmed diagnosis.",
        "Please consult a local agricultural specialist before chemical treatment.",
    ])
    text_body = "\n".join(text_lines)

    leaf_check_row = ""
    if leaf_confidence is not None:
        leaf_check_row = (
            f"<tr><td style='padding:8px 0;color:#68766e'>Leaf Check</td>"
            f"<td style='padding:8px 0;font-weight:600'>{leaf_confidence:.2f}%</td></tr>"
        )

    summary_html = ""
    if summary_text:
        summary_html = (
            "<p style='margin:14px 0 0;color:#293730;font-size:14px;line-height:1.6'>"
            f"<strong>Summary:</strong> {html.escape(summary_text)}</p>"
        )

    tips_html = ""
    if tips:
        items = "".join(
            f"<li style='margin-bottom:8px;line-height:1.5'>{html.escape(tip)}</li>"
            for tip in tips
        )
        tips_html = (
            "<div style='margin-top:20px;padding:16px;background:#eef4f0;"
            "border-radius:10px;border:1px solid #d5e2da'>"
            "<h3 style='margin:0 0 10px;color:#183d32;font-size:15px'>"
            "Basic Treatment Suggestions</h3>"
            f"<ol style='margin:0;padding-left:20px;color:#293730;font-size:14px'>{items}</ol>"
            "</div>"
        )

    badge_bg = "#e6f5ec" if is_healthy else "#fff4e5"
    badge_color = "#1f6b43" if is_healthy else "#9a5b13"

    html_body = (
        "<html><body style='font-family:Arial,sans-serif;background:#f7faf8;padding:24px;color:#263b32'>"
        "<div style='max-width:560px;margin:0 auto;background:#ffffff;border:1px solid #dfe6e1;"
        "border-radius:14px;overflow:hidden'>"
        "<div style='background:#193b31;color:#ffffff;padding:20px 24px'>"
        "<h2 style='margin:0;font-size:20px'>Leaf Doctor Disease Alert</h2>"
        f"<p style='margin:6px 0 0;font-size:12px;color:#cfe2d8'>{html.escape(generated_at)}</p>"
        "</div>"
        "<div style='padding:24px'>"
        f"<span style='display:inline-block;padding:6px 12px;border-radius:999px;"
        f"background:{badge_bg};color:{badge_color};font-size:12px;font-weight:700'>"
        f"Status: {html.escape(status_label)}</span>"
        "<table style='width:100%;border-collapse:collapse;margin-top:16px;font-size:14px'>"
        f"<tr><td style='padding:8px 0;color:#68766e'>Plant</td>"
        f"<td style='padding:8px 0;font-weight:700'>{html.escape(plant)}</td></tr>"
        f"<tr><td style='padding:8px 0;color:#68766e'>Disease</td>"
        f"<td style='padding:8px 0;font-weight:700'>{html.escape(diagnosis)}</td></tr>"
        f"<tr><td style='padding:8px 0;color:#68766e'>Confidence</td>"
        f"<td style='padding:8px 0;font-weight:700'>{confidence:.2f}%</td></tr>"
        f"{leaf_check_row}"
        "</table>"
        f"{summary_html}"
        f"{tips_html}"
        "<p style='margin-top:20px;font-size:12px;color:#68766e;line-height:1.6'>"
        "This result is an AI-assisted prediction, not a confirmed diagnosis. "
        "Please confirm with an agricultural specialist before applying treatments."
        "</p></div></div></body></html>"
    )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(text_body)
    message.add_alternative(html_body, subtype="html")

    if image_data:
        mime = (image_mimetype or "image/jpeg").lower()
        subtype = mime.split("/", 1)[1] if "/" in mime else "jpeg"
        if subtype not in {"jpeg", "png", "webp"}:
            subtype = "jpeg"
        ext = "jpg" if subtype == "jpeg" else subtype
        message.add_attachment(
            image_data,
            maintype="image",
            subtype=subtype,
            filename=f"leaf-scan.{ext}",
        )

    with smtplib.SMTP_SSL(
        SMTP_HOST,
        SMTP_PORT,
        timeout=int(os.getenv("SMTP_TIMEOUT_SECONDS", "15")),
        context=ssl.create_default_context(),
    ) as server:
        server.login(sender, password)
        server.send_message(message, to_addrs=[recipient])


@app.route("/", methods=["GET"])
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({
        "status": "error",
        "message": "Request body is too large. Images must be under 100 KB."
    }), 413


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "message": "Leaf Doctor backend is connected.",
        "leaf_model_ready": LEAF_MODEL_PATH.exists() and LEAF_CLASS_PATH.exists(),
        "disease_model_ready": MODEL_PATH.exists(),
        "email_configured": is_smtp_configured(),
    })


@app.route("/api/auth/google", methods=["POST"])
def google_auth():
    credential = (
        request.get_json(silent=True) or {}
    ).get("credential", "").strip()

    if not credential:
        return jsonify({
            "status": "error",
            "message": "Google credential is missing."
        }), 400

    try:
        client_id = os.getenv(
            "GOOGLE_CLIENT_ID",
            "389961395380-60j8dq2j6ci4bscuql6ujcqiqsnkfrpt.apps.googleusercontent.com",
        )

        identity = id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            audience=client_id,
        )

        email = identity.get("email", "").strip()

        if not identity.get("email_verified") or not email:
            raise ValueError("Google account email could not be verified.")

        return jsonify({
            "status": "success",
            "session_token": session_serializer.dumps(email),
            "email": email,
        })

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": f"Google verification failed: {error}",
        }), 401


def _resolve_recipient_and_image():
    recipient = request.form.get("recipient_email", "").strip()
    session_token = request.form.get("session_token", "").strip()

    if session_token:
        try:
            token_email = session_serializer.loads(session_token)
            # Always send report to the verified Google Sign-In email.
            recipient = token_email
        except BadSignature:
            return None, None, None, (jsonify({
                "status": "error",
                "message": "Your session is invalid. Please sign in again."
            }), 401)

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", recipient):
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Enter a valid email address for the disease report."
        }), 400)

    if "leaf_image" not in request.files:
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Captured camera image is missing."
        }), 400)

    uploaded_image = request.files["leaf_image"]
    mimetype = (uploaded_image.mimetype or "").lower()
    if mimetype == "image/jpg":
        mimetype = "image/jpeg"
    if mimetype not in ["image/jpeg", "image/png", "image/webp"]:
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Unsupported camera image format."
        }), 400)

    image_data = uploaded_image.read()
    if not image_data:
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Captured image is empty."
        }), 400)

    if len(image_data) > MAX_IMAGE_SIZE:
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Captured image must be under 100 KB."
        }), 413)

    try:
        pil_image = Image.open(io.BytesIO(image_data)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        return None, None, None, (jsonify({
            "status": "error",
            "message": "Invalid image. Please capture again."
        }), 400)

    return recipient, image_data, (pil_image, mimetype), None


def _analyze_frame(pil_image, image_data, recipient, live_mode=False):
    # STAGE 1: Multi-region leaf localization & verification
    # Never rejects or classifies a whole frame just because a human or object is visible.
    detector = load_leaf_detector()
    detection = detect_leaf_regions(
        pil_image,
        detector,
        PREPROCESS,
        leaf_class_names,
        confidence_threshold=LEAF_CONFIDENCE_THRESHOLD,
        max_regions=3,
    )

    regions = detection["regions"]

    if not regions:
        if detection["uncertain"]:
            return jsonify({
                "status": "uncertain",
                "leaf_check": "uncertain",
                "prediction": "uncertain",
                "confidence": round(detection["max_leaf_confidence"] * 100, 2),
                "result": "No plant leaf detected clearly.",
                "message": "Please point the camera clearly at a plant leaf.",
                "leaf_confidence": round(detection["max_leaf_confidence"] * 100, 2),
                "non_leaf_confidence": round(detection["full_frame_non_leaf_confidence"] * 100, 2),
                "detections": [],
            }), 422

        return jsonify({
            "status": "rejected",
            "leaf_check": "rejected",
            "prediction": "non_leaf",
            "confidence": round(detection["full_frame_non_leaf_confidence"] * 100, 2),
            "result": "No plant leaf detected.",
            "message": "No plant leaf detected.",
            "leaf_confidence": round(detection["max_leaf_confidence"] * 100, 2),
            "non_leaf_confidence": round(detection["full_frame_non_leaf_confidence"] * 100, 2),
            "detections": [],
        }), 422

    # STAGE 2: Disease classification ONLY on the isolated cropped leaf region(s)
    classifier = load_disease_model()
    crop_batch = torch.stack([PREPROCESS(region["crop"]) for region in regions], dim=0)

    with torch.inference_mode():
        probabilities_batch = torch.softmax(classifier(crop_batch), dim=1)

    detected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    analyzed_detections = []

    for region, probabilities in zip(regions, probabilities_batch):
        confidence, index = torch.max(probabilities, dim=0)
        label = CLASS_NAMES[index.item()]
        details = get_analysis_details(label)
        confidence_percent = round(confidence.item() * 100, 2)
        leaf_confidence_percent = round(region["leaf_confidence"] * 100, 2)

        if confidence.item() < DISEASE_CONFIDENCE_THRESHOLD:
            item = {
                "bbox": region["norm_box"],
                "source": region["source"],
                "leaf_prediction": "leaf",
                "leaf_confidence": leaf_confidence_percent,
                "disease_identified": False,
                "label": label,
                "plant": details["plant"],
                "plant_ta": details["plant_ta"],
                "prediction": "Unable to identify disease",
                "prediction_ta": "நோயை அடையாளம் காண முடியவில்லை",
                "leaf_status": "Unknown",
                "leaf_status_ta": "தெரியவில்லை",
                "is_healthy": False,
                "confidence": confidence_percent,
                "description": (
                    "A plant leaf was detected, but the disease could not be identified confidently. "
                    "Hold the camera steady in clear light."
                ),
                "description_ta": (
                    "தாவர இலை கண்டறியப்பட்டது, ஆனால் நோயை உறுதியாக அடையாளம் காண முடியவில்லை. "
                    "நல்ல வெளிச்சத்தில் கேமராவை நிலையாகப் பிடிக்கவும்."
                ),
                "care_tips": [
                    "Move closer to the leaf in clear natural daylight.",
                    "Consult a local agricultural specialist if symptoms persist.",
                ],
                "care_tips_ta": [
                    "இயற்கை வெளிச்சத்தில் இலைக்கு அருகில் சென்று தெளிவாகக் காட்டவும்.",
                    "அறிகுறிகள் தொடர்ந்தால் அருகிலுள்ள வேளாண் நிபுணரை அணுகவும்.",
                ],
                "email_status": "not_required",
                "email_message": "Uncertain disease prediction. No alert email sent.",
            }
        else:
            email_status = "not_required"
            email_message = "Healthy leaf detected. No alert email required."

            if not details["is_healthy"]:
                if is_duplicate_alert(recipient, image_data, label, live_mode=live_mode):
                    email_status = "skipped_duplicate"
                    email_message = "Alert email already sent recently for this disease."
                else:
                    try:
                        # Attach ONLY the cropped leaf region image (not surrounding humans/objects)
                        crop_jpeg = _encode_jpeg_bytes(region["crop"], quality=85)
                        send_disease_email(
                            recipient,
                            details["plant"],
                            details["diagnosis"],
                            confidence_percent,
                            leaf_confidence=leaf_confidence_percent,
                            description=details["description_en"],
                            care_tips=details["tips_en"],
                            is_healthy=False,
                            detected_at=detected_at,
                            image_data=crop_jpeg,
                            image_mimetype="image/jpeg",
                        )
                        mark_alert_sent(recipient, image_data, label, live_mode=live_mode)
                        email_status = "sent"
                        email_message = "Email sent successfully."
                    except ValueError:
                        app.logger.warning("SMTP settings are missing.")
                        email_status = "failed"
                        email_message = (
                            "Email sending failed: configure SMTP_EMAIL and SMTP_APP_PASSWORD in backend/.env."
                        )
                    except smtplib.SMTPAuthenticationError:
                        app.logger.exception("Gmail SMTP authentication failed")
                        email_status = "failed"
                        email_message = (
                            "Email sending failed: Gmail authentication failed. "
                            "Verify SMTP_EMAIL and the 16-character App Password in backend/.env."
                        )
                    except Exception:
                        app.logger.exception("Disease report email delivery failed")
                        email_status = "failed"
                        email_message = "Email sending failed. Check backend SMTP settings."

            item = {
                "bbox": region["norm_box"],
                "source": region["source"],
                "leaf_prediction": "leaf",
                "leaf_confidence": leaf_confidence_percent,
                "disease_identified": True,
                "label": label,
                "plant": details["plant"],
                "plant_ta": details["plant_ta"],
                "prediction": "None" if details["is_healthy"] else details["diagnosis"],
                "prediction_ta": "இல்லை" if details["is_healthy"] else details["diagnosis_ta"],
                "leaf_status": details["status"],
                "leaf_status_ta": details["status_ta"],
                "is_healthy": details["is_healthy"],
                "confidence": confidence_percent,
                "low_confidence": confidence.item() < DISEASE_HIGH_CONFIDENCE_THRESHOLD,
                "description": details["description_en"],
                "description_ta": details["description_ta"],
                "care_tips": details["tips_en"],
                "care_tips_ta": details["tips_ta"],
                "email_status": email_status,
                "email_message": email_message,
            }

        analyzed_detections.append(item)

    # Pick primary detection: prioritize a confirmed diseased leaf over healthy/uncertain
    primary = next(
        (d for d in analyzed_detections if d["disease_identified"] and not d["is_healthy"]),
        analyzed_detections[0],
    )

    return jsonify({
        "status": "success",
        "message": "Leaf analysis completed.",
        "image_size_kb": round(len(image_data) / 1024, 2),
        "ai_model": "leaf_localizer + leaf_detector + mobilenetv2_plant",
        "leaf_check": "passed",
        "leaf_prediction": "leaf",
        "leaf_confidence": primary["leaf_confidence"],
        "disease_identified": primary["disease_identified"],
        "label": primary["label"],
        "plant": primary["plant"],
        "plant_ta": primary["plant_ta"],
        "prediction": primary["prediction"],
        "prediction_ta": primary["prediction_ta"],
        "leaf_status": primary["leaf_status"],
        "leaf_status_ta": primary["leaf_status_ta"],
        "is_healthy": primary["is_healthy"],
        "confidence": primary["confidence"],
        "low_confidence": primary.get("low_confidence", False),
        "description": primary["description"],
        "description_ta": primary["description_ta"],
        "care_tips": primary["care_tips"],
        "care_tips_ta": primary["care_tips_ta"],
        "detected_at": detected_at,
        "recipient_email": recipient,
        "email_status": primary["email_status"],
        "email_message": primary["email_message"],
        "bbox": primary["bbox"],
        "detections_count": len(analyzed_detections),
        "detections": analyzed_detections,
    })


@app.route("/api/analyze", methods=["POST"])
def analyze_leaf():
    recipient, image_data, image_info, error_response = _resolve_recipient_and_image()
    if error_response is not None:
        return error_response
    pil_image, _mimetype = image_info

    try:
        return _analyze_frame(pil_image, image_data, recipient, live_mode=False)
    except Exception as error:
        app.logger.exception("Leaf analysis failed")
        return jsonify({
            "status": "error",
            "message": f"Unable to analyze the captured image: {error}",
        }), 500


def _parse_report_tips(value):
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        return [item.strip() for item in value.splitlines() if item.strip()]


def _registered_report_font():
    font_candidates = (
        (r"C:\Windows\Fonts\Nirmala.ttc", 0),
        (r"C:\Windows\Fonts\latha.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf", None),
        ("/usr/share/fonts/truetype/lohit-tamil/Lohit-Tamil.ttf", None),
        (r"C:\Windows\Fonts\segoeui.ttf", None),
        (r"C:\Windows\Fonts\arial.ttf", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", None),
    )
    for font_path, subfont_index in font_candidates:
        if os.path.exists(font_path):
            try:
                if subfont_index is not None:
                    pdfmetrics.registerFont(
                        TTFont("LeafDoctorFont", font_path, subfontIndex=subfont_index)
                    )
                else:
                    pdfmetrics.registerFont(TTFont("LeafDoctorFont", font_path))
                return "LeafDoctorFont"
            except Exception:
                continue
    return "Helvetica"


@app.route("/api/report/pdf", methods=["POST"])
def download_report_pdf():
    recipient, image_data, image_info, error_response = _resolve_recipient_and_image()
    if error_response is not None:
        return error_response
    form = request.form
    report_id = re.sub(r"[^A-Za-z0-9_-]", "", form.get("report_id", "").strip()) or f"LD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
    font_name = _registered_report_font()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="LeafTitle", parent=styles["Title"], fontName=font_name,
        fontSize=24, leading=30, textColor=colors.HexColor("#0B2927"),
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name="LeafHeading", parent=styles["Heading2"], fontName=font_name,
        fontSize=14, leading=18, textColor=colors.HexColor("#17645F"),
    ))
    styles.add(ParagraphStyle(
        name="LeafBody", parent=styles["BodyText"], fontName=font_name,
        fontSize=10, leading=15, textColor=colors.HexColor("#293730"),
    ))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm,
                            leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm)
    language = form.get("language", "en")
    story = [
        Paragraph("LEAF DOCTOR", styles["LeafTitle"]),
        Paragraph(
            "Plant Health Diagnosis Report" if language == "en"
            else "தாவர ஆரோக்கிய நோயறிதல் அறிக்கை",
            styles["LeafHeading"],
        ),
        Spacer(1, 5*mm),
    ]
    try:
        report_image = RLImage(
            io.BytesIO(image_data),
            width=150*mm,
            height=75*mm,
            kind="proportional",
        )
        report_image.hAlign = "CENTER"
        story.append(Paragraph(
            "Your Scanned Leaf" if language == "en"
            else "உங்கள் ஸ்கேன் செய்யப்பட்ட இலை",
            styles["LeafHeading"],
        ))
        story.append(report_image)
        story.append(Spacer(1, 5*mm))
    except Exception:
        app.logger.exception("Could not embed scan image in PDF")

    metrics = [
        ["Report ID", report_id],
        ["Scan Date & Time", form.get("detected_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))],
        ["Plant", form.get("plant", "Unknown")],
        ["Disease", form.get("disease", "Unable to identify")],
        ["Health Status", form.get("status", "Leaf assessment")],
        ["AI Confidence", f"{form.get('confidence', '0')}%"],
    ]
    table = Table([
        [
            Paragraph(html.escape(str(a)), styles["LeafBody"]),
            Paragraph(html.escape(str(b)), styles["LeafBody"]),
        ]
        for a, b in metrics
    ])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3EEE8")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#17645F")),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#17645F")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph(
        "Plant Health Analysis" if language == "en" else "தாவர ஆரோக்கிய பகுப்பாய்வு",
        styles["LeafHeading"],
    ))
    description_text = form.get("description", "") or (
        "AI-assisted assessment. Confirm with an agricultural specialist."
        if language == "en"
        else "AI உதவியாளர் மதிப்பீடு. வேளாண் நிபுணரிடம் உறுதிப்படுத்தவும்."
    )
    story.append(Paragraph(html.escape(description_text), styles["LeafBody"]))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        "Recommended Plant Care" if language == "en" else "பரிந்துரைக்கப்பட்ட தாவரப் பராமரிப்பு",
        styles["LeafHeading"],
    ))
    tips = _parse_report_tips(form.get("care_tips", ""))
    for tip in tips:
        story.append(Paragraph(f"- {html.escape(str(tip))}", styles["LeafBody"]))
    story.append(Spacer(1, 5*mm))
    encouragement = (
        "Keep Your Plant Healthy!<br/>Your plant needs proper care and regular monitoring."
        if language == "en"
        else "உங்கள் செடியை ஆரோக்கியமாக வைத்திருங்கள்!<br/>சரியான பராமரிப்பும் தொடர்ச்சியான கண்காணிப்பும் அவசியம்."
    )
    story.append(Paragraph(encouragement, styles["LeafHeading"]))
    doc.build(story)
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"leaf-doctor-report-{report_id}.pdf",
    )


@app.route("/api/report/gmail", methods=["POST"])
def send_report_gmail():
    recipient, image_data, image_info, error_response = _resolve_recipient_and_image()
    if error_response is not None:
        return error_response
    form = request.form
    status = form.get("status", "Diseased").strip()
    is_healthy_param = form.get("is_healthy", "").strip().lower()
    if is_healthy_param in {"true", "false"}:
        is_healthy = is_healthy_param == "true"
    else:
        is_healthy = status.lower() in {"healthy", "ஆரோக்கியமானது"}
    care_tips = _parse_report_tips(form.get("care_tips", ""))
    try:
        confidence_value = max(0.0, min(100.0, float(form.get("confidence", "0") or 0)))
    except ValueError:
        return jsonify({"status": "error", "message": "Invalid confidence value."}), 400
    try:
        send_disease_email(
            recipient,
            form.get("plant", "Unknown"),
            form.get("disease", "Unable to identify"),
            confidence_value,
            description=form.get("description", ""),
            care_tips=care_tips,
            is_healthy=is_healthy,
            detected_at=form.get("detected_at"),
            image_data=image_data,
            image_mimetype=image_info[1],
        )
        return jsonify({"status": "success", "message": "Email sent successfully."})
    except ValueError as error:
        return jsonify({"status": "error", "message": str(error)}), 503
    except Exception:
        app.logger.exception("Manual Gmail report delivery failed")
        return jsonify({"status": "error", "message": "Email sending failed."}), 502


@app.route("/api/monitor/frame", methods=["POST"])
def monitor_frame():
    recipient, image_data, image_info, error_response = _resolve_recipient_and_image()
    if error_response is not None:
        return error_response
    pil_image, _mimetype = image_info

    try:
        return _analyze_frame(pil_image, image_data, recipient, live_mode=True)
    except Exception as error:
        app.logger.exception("Live frame monitoring failed")
        return jsonify({
            "status": "error",
            "message": f"Unable to monitor frame: {error}",
        }), 500


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
    )