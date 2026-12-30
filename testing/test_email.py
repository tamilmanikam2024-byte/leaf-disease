import io
import smtplib
import unittest
from unittest.mock import patch

from PIL import Image
import torch

from backend import app as leaf_app
from backend.care_tips import get_analysis_details


class FakeHealthyModel:
    def __call__(self, input_tensor):
        n = input_tensor.shape[0]
        scores = torch.zeros((n, len(leaf_app.CLASS_NAMES)))
        scores[:, 3] = 8  # Apple___healthy (> 99%)
        return scores


class FakeDiseaseModel:
    def __call__(self, input_tensor):
        n = input_tensor.shape[0]
        scores = torch.zeros((n, len(leaf_app.CLASS_NAMES)))
        scores[:, 29] = 8  # Tomato___Early_blight (> 99%)
        return scores


class FakeLowConfidenceDiseaseModel:
    def __call__(self, input_tensor):
        n = input_tensor.shape[0]
        return torch.zeros((n, len(leaf_app.CLASS_NAMES)))


def make_detection_result(regions=None, uncertain=False):
    return {
        "regions": regions or [],
        "max_leaf_confidence": 0.99 if regions else (0.55 if uncertain else 0.05),
        "max_non_leaf_confidence": 0.05 if regions else 0.95,
        "full_frame_leaf_confidence": 0.99 if regions else 0.05,
        "full_frame_non_leaf_confidence": 0.05 if regions else 0.95,
        "uncertain": uncertain,
    }


def make_region(x1=0.1, y1=0.1, w=0.4, h=0.5, conf=0.99):
    return {
        "box": (int(x1 * 640), int(y1 * 480), int((x1 + w) * 640), int((y1 + h) * 480)),
        "norm_box": {"x": x1, "y": y1, "w": w, "h": h},
        "leaf_confidence": conf,
        "non_leaf_confidence": 1.0 - conf,
        "source": "foliage",
        "crop": Image.new("RGB", (64, 64), "green"),
    }


def make_jpeg_bytes(color="green"):
    buf = io.BytesIO()
    Image.new("RGB", (64, 48), color).save(buf, format="JPEG")
    buf.seek(0)
    return buf


class LeafDoctorLiveTests(unittest.TestCase):
    def setUp(self):
        leaf_app._recent_alerts.clear()

    def test_send_disease_email_includes_details_and_attachment(self):
        img_bytes = make_jpeg_bytes("darkgreen").getvalue()
        with patch.dict(
            "os.environ",
            {
                "SMTP_EMAIL": "sender@example.com",
                "SMTP_APP_PASSWORD": "test-app-password",
            },
        ), patch.object(leaf_app.smtplib, "SMTP_SSL") as smtp_ssl:
            server = smtp_ssl.return_value.__enter__.return_value

            leaf_app.send_disease_email(
                "farmer@example.com",
                "Tomato",
                "Early blight",
                97.5,
                leaf_confidence=99.2,
                description="Fungal disease with ring spots.",
                care_tips=["Remove lower infected leaves."],
                is_healthy=False,
                detected_at="2026-12-26 23:30:00",
                image_data=img_bytes,
                image_mimetype="image/jpeg",
            )

        server.login.assert_called_once_with("sender@example.com", "test-app-password")
        sent_msg = server.send_message.call_args.args[0]
        plain_body = sent_msg.get_body(preferencelist=("plain",)).get_content()
        self.assertIn("2026-12-26 23:30:00", plain_body)
        self.assertIn("Fungal disease with ring spots.", plain_body)
        self.assertIn("Remove lower infected leaves.", plain_body)
        attachments = list(sent_msg.iter_attachments())
        self.assertEqual(len(attachments), 1)
        self.assertEqual(attachments[0].get_content_type(), "image/jpeg")

    def test_placeholder_smtp_credentials_raise_value_error(self):
        with patch.dict(
            "os.environ",
            {
                "SMTP_EMAIL": "your-account@gmail.com",
                "SMTP_APP_PASSWORD": "your-16-character-app-password",
            },
        ):
            self.assertFalse(leaf_app.is_smtp_configured())
            with self.assertRaises(ValueError):
                leaf_app.send_disease_email("farmer@example.com", "Tomato", "Early blight", 95.0)

    def test_live_monitor_deduplicates_across_different_frames_same_disease(self):
        token = leaf_app.session_serializer.dumps("verified@gmail.com")
        det = make_detection_result([make_region()])

        with patch.object(leaf_app, "load_leaf_detector"), \
                patch.object(leaf_app, "leaf_class_names", ["leaf", "non_leaf"]), \
                patch.object(leaf_app, "detect_leaf_regions", return_value=det), \
                patch.object(leaf_app, "load_disease_model", return_value=FakeDiseaseModel()), \
                patch.object(leaf_app, "send_disease_email") as send_email:
            client = leaf_app.app.test_client()
            r1 = client.post(
                "/api/monitor/frame",
                data={
                    "session_token": token,
                    "recipient_email": "spoofed@example.com",
                    "leaf_image": (make_jpeg_bytes("green"), "f1.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            ).get_json()
            # Different frame bytes, same disease in live monitoring -> cooldown skips duplicate!
            r2 = client.post(
                "/api/monitor/frame",
                data={
                    "session_token": token,
                    "leaf_image": (make_jpeg_bytes("olive"), "f2.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            ).get_json()

        self.assertEqual(r1["leaf_status"], "Diseased")
        self.assertEqual(r1["email_status"], "sent")
        self.assertEqual(r1["recipient_email"], "verified@gmail.com")
        self.assertEqual(r1["detections_count"], 1)
        self.assertIn("bbox", r1)
        self.assertEqual(r2["email_status"], "skipped_duplicate")
        self.assertEqual(send_email.call_count, 1)

    def test_healthy_leaf_returns_disease_none_and_no_email(self):
        det = make_detection_result([make_region()])
        with patch.object(leaf_app, "load_leaf_detector"), \
                patch.object(leaf_app, "leaf_class_names", ["leaf", "non_leaf"]), \
                patch.object(leaf_app, "detect_leaf_regions", return_value=det), \
                patch.object(leaf_app, "load_disease_model", return_value=FakeHealthyModel()), \
                patch.object(leaf_app, "send_disease_email") as send_email:
            resp = leaf_app.app.test_client().post(
                "/api/monitor/frame",
                data={
                    "recipient_email": "farmer@example.com",
                    "leaf_image": (make_jpeg_bytes("green"), "healthy.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            )

        d = resp.get_json()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(d["leaf_prediction"], "leaf")
        self.assertEqual(d["prediction"], "None")
        self.assertEqual(d["leaf_status"], "Healthy")
        self.assertEqual(d["email_status"], "not_required")
        send_email.assert_not_called()

    def test_low_confidence_disease_returns_unable_to_identify_and_no_email(self):
        det = make_detection_result([make_region()])
        with patch.object(leaf_app, "load_leaf_detector"), \
                patch.object(leaf_app, "leaf_class_names", ["leaf", "non_leaf"]), \
                patch.object(leaf_app, "detect_leaf_regions", return_value=det), \
                patch.object(leaf_app, "load_disease_model", return_value=FakeLowConfidenceDiseaseModel()), \
                patch.object(leaf_app, "send_disease_email") as send_email:
            resp = leaf_app.app.test_client().post(
                "/api/analyze",
                data={
                    "recipient_email": "farmer@example.com",
                    "leaf_image": (make_jpeg_bytes("brown"), "unclear.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            )

        d = resp.get_json()
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(d["disease_identified"])
        self.assertEqual(d["prediction"], "Unable to identify disease")
        self.assertEqual(d["email_status"], "not_required")
        send_email.assert_not_called()

    def test_non_leaf_frame_returns_no_plant_leaf_detected_and_no_email(self):
        det = make_detection_result(regions=[], uncertain=False)
        with patch.object(leaf_app, "load_leaf_detector"), \
                patch.object(leaf_app, "leaf_class_names", ["leaf", "non_leaf"]), \
                patch.object(leaf_app, "detect_leaf_regions", return_value=det), \
                patch.object(leaf_app, "load_disease_model") as load_disease, \
                patch.object(leaf_app, "send_disease_email") as send_email:
            resp = leaf_app.app.test_client().post(
                "/api/monitor/frame",
                data={
                    "recipient_email": "farmer@example.com",
                    "leaf_image": (make_jpeg_bytes("gray"), "human.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            )

        d = resp.get_json()
        self.assertEqual(resp.status_code, 422)
        self.assertEqual(d["prediction"], "non_leaf")
        self.assertEqual(d["result"], "No plant leaf detected.")
        self.assertEqual(d["detections"], [])
        load_disease.assert_not_called()
        send_email.assert_not_called()

    def test_smtp_auth_error_reported_cleanly(self):
        det = make_detection_result([make_region()])
        with patch.object(leaf_app, "load_leaf_detector"), \
                patch.object(leaf_app, "leaf_class_names", ["leaf", "non_leaf"]), \
                patch.object(leaf_app, "detect_leaf_regions", return_value=det), \
                patch.object(leaf_app, "load_disease_model", return_value=FakeDiseaseModel()), \
                patch.object(
                    leaf_app,
                    "send_disease_email",
                    side_effect=smtplib.SMTPAuthenticationError(535, b"Bad credentials"),
                ):
            resp = leaf_app.app.test_client().post(
                "/api/monitor/frame",
                data={
                    "recipient_email": "farmer@example.com",
                    "leaf_image": (make_jpeg_bytes("olive"), "diseased.jpg", "image/jpeg"),
                },
                content_type="multipart/form-data",
            )

        d = resp.get_json()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(d["email_status"], "failed")
        self.assertIn("authentication failed", d["email_message"].lower())

    def test_invalid_recipient_rejected_before_models(self):
        with patch.object(leaf_app, "load_leaf_detector") as ld:
            resp = leaf_app.app.test_client().post(
                "/api/monitor/frame",
                data={"recipient_email": "invalid"},
            )
        self.assertEqual(resp.status_code, 400)
        ld.assert_not_called()

    def test_all_class_names_have_descriptions_tips_and_tamil_labels(self):
        for label in leaf_app.CLASS_NAMES:
            details = get_analysis_details(label)
            self.assertNotIn("_", details["plant"])
            self.assertNotIn("_", details["diagnosis"])
            self.assertIn(details["status"], {"Healthy", "Diseased"})
            self.assertTrue(details["description_en"])
            self.assertTrue(details["description_ta"])
            self.assertTrue(len(details["tips_en"]) >= 3)
            self.assertTrue(len(details["tips_ta"]) >= 3)

    def test_health_and_live_ui_elements(self):
        client = leaf_app.app.test_client()
        health = client.get("/api/health").get_json()
        self.assertEqual(health["status"], "success")
        self.assertTrue(health["leaf_model_ready"])
        self.assertTrue(health["disease_model_ready"])

        index_resp = client.get("/")
        self.assertEqual(index_resp.status_code, 200)
        self.assertIn(b"startMonitorButton", index_resp.data)
        self.assertIn(b"stopMonitorButton", index_resp.data)
        self.assertIn(b"detectionOverlay", index_resp.data)
        self.assertIn(b"leafFileInput", index_resp.data)
        index_resp.close()
