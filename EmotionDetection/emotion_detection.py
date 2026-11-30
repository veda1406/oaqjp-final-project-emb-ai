"""Call the Skills Network Watson NLP emotion prediction service."""

import json
import os

import requests

EMOTION_KEYS = ("anger", "disgust", "fear", "joy", "sadness")
DEFAULT_URL = (
    "https://sn-watson-emotion.labs.skills.network/"
    "v1/watson.runtime.nlp.v1/NlpService/EmotionPredict"
)
MODEL_ID = "emotion_aggregated-workflow_lang_en_stock"
REQUEST_TIMEOUT = 20


def _empty_result():
    """Return the course-required response for a blank or rejected input."""
    result = dict.fromkeys(EMOTION_KEYS)
    result["dominant_emotion"] = None
    return result


def emotion_detector(text_to_analyze):
    """Analyze text and return five emotion scores plus the dominant emotion.

    Args:
        text_to_analyze: Customer feedback to analyze.

    Returns:
        A dictionary of emotion scores and dominant emotion. Blank or
        service-rejected input returns the same keys with ``None`` values.

    Raises:
        requests.RequestException: If the service cannot be reached.
        ValueError: If the service response is not valid emotion JSON.
    """
    if not isinstance(text_to_analyze, str) or not text_to_analyze.strip():
        return _empty_result()

    response = requests.post(
        os.getenv("WATSON_EMOTION_URL", DEFAULT_URL),
        headers={"grpc-metadata-mm-model-id": MODEL_ID},
        json={"raw_document": {"text": text_to_analyze}},
        timeout=REQUEST_TIMEOUT,
    )

    if response.status_code == 400:
        return _empty_result()
    response.raise_for_status()

    try:
        payload = json.loads(response.text)
        scores = payload["emotionPredictions"][0]["emotion"]
        result = {key: scores[key] for key in EMOTION_KEYS}
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise ValueError("Watson returned an unexpected emotion response") from error

    result["dominant_emotion"] = max(EMOTION_KEYS, key=result.__getitem__)
    return result
