"""Unit tests for the emotion detector and Flask routes."""

import json
import unittest
from unittest.mock import Mock, patch

from EmotionDetection import emotion_detector
from server import app


def response_for(dominant_emotion):
    """Build a Watson response fixture with the requested top emotion."""
    scores = {
        "anger": 0.1,
        "disgust": 0.1,
        "fear": 0.1,
        "joy": 0.1,
        "sadness": 0.1,
    }
    scores[dominant_emotion] = 0.9
    response = Mock(status_code=200, text=json.dumps({
        "emotionPredictions": [{"emotion": scores}],
    }))
    response.raise_for_status.return_value = None
    return response


class EmotionDetectorTests(unittest.TestCase):
    """Verify emotion mapping and invalid-input handling."""

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_required_course_examples(self, post):
        """Recognize each expected dominant emotion in the course examples."""
        examples = (
            ("I am glad this happened", "joy"),
            ("I am really mad about this", "anger"),
            ("I feel disgusted just hearing about this", "disgust"),
            ("I am so sad about this", "sadness"),
            ("I am really afraid that this will happen", "fear"),
        )
        for statement, dominant in examples:
            with self.subTest(statement=statement):
                post.return_value = response_for(dominant)
                self.assertEqual(
                    emotion_detector(statement)["dominant_emotion"], dominant
                )

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_request_contract(self, post):
        """Send the expected payload and Watson model header."""
        post.return_value = response_for("joy")
        emotion_detector("I am so happy I am doing this.")
        args, kwargs = post.call_args
        self.assertIn("EmotionPredict", args[0])
        self.assertEqual(
            kwargs["headers"]["grpc-metadata-mm-model-id"],
            "emotion_aggregated-workflow_lang_en_stock",
        )
        self.assertEqual(
            kwargs["json"],
            {"raw_document": {"text": "I am so happy I am doing this."}},
        )

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_blank_text_does_not_call_service(self, post):
        """Return null emotion values for blank text without a network call."""
        result = emotion_detector("  ")
        self.assertEqual(result["dominant_emotion"], None)
        self.assertTrue(all(result[key] is None for key in (
            "anger", "disgust", "fear", "joy", "sadness"
        )))
        post.assert_not_called()

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_service_rejects_blank_text(self, post):
        """Convert a service HTTP 400 response to the required null result."""
        post.return_value = Mock(status_code=400, text="")
        result = emotion_detector("text rejected by service")
        self.assertEqual(result["dominant_emotion"], None)


class WebApplicationTests(unittest.TestCase):
    """Verify the user-facing Flask routes."""

    def setUp(self):
        """Create a Flask test client."""
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_homepage_loads(self):
        """Serve the web form at the root URL."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Emotion Detection", response.data)

    @patch("server.emotion_detector")
    def test_blank_result_message(self, detector):
        """Show the required error message for invalid text."""
        detector.return_value = {
            "anger": None,
            "disgust": None,
            "fear": None,
            "joy": None,
            "sadness": None,
            "dominant_emotion": None,
        }
        response = self.client.get("/emotionDetector")
        self.assertIn(b"Invalid text! Please try again!", response.data)

    @patch("server.emotion_detector")
    def test_result_summary(self, detector):
        """Return all five scores and the dominant emotion in the response."""
        detector.return_value = {
            "anger": 0.01,
            "disgust": 0.02,
            "fear": 0.03,
            "joy": 0.9,
            "sadness": 0.04,
            "dominant_emotion": "joy",
        }
        response = self.client.get("/emotionDetector?textToAnalyze=hello")
        self.assertIn(b"'sadness': 0.04", response.data)
        self.assertIn(b"dominant emotion is joy", response.data)


if __name__ == "__main__":
    unittest.main()
