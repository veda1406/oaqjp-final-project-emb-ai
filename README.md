# Final project

An IBM Skills Network final project: a Flask web application that analyzes customer feedback with the Watson NLP EmotionPredict service.

## Features

- Returns anger, disgust, fear, joy, sadness, and the dominant emotion.
- Handles empty input with the course-required `Invalid text! Please try again!` message.
- Includes an importable `EmotionDetection` Python package and unit tests.
- Uses the Skills Network Watson endpoint by default; the endpoint is reachable from the Skills Network lab environment.

## Requirements

- Python 3.9 or newer
- Access to the Skills Network lab to call the hosted Watson emotion endpoint

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Open http://localhost:5000. To use another compatible endpoint, set `WATSON_EMOTION_URL`. The application listens on `127.0.0.1:5000` by default.

## Test and lint

```bash
python -m unittest discover -s tests -v
pylint server.py
```

Unit tests mock the external service, so they run without Skills Network connectivity. A live analysis request requires the Watson service to be reachable from your environment.

## Project layout

```text
.
├── EmotionDetection/
│   ├── __init__.py
│   └── emotion_detection.py
├── static/mywebscript.js
├── templates/index.html
├── tests/test_emotion_detection.py
├── requirements.txt
└── server.py
```

## Course submission note

The Skills Network lab is not persistent, and its hosted API is not generally reachable from a local computer. Keep a copy of this repository and run the live UI test inside the lab if you need the course's deployment screenshot. The lab screenshots and AI-grader output are not fabricated or included here.
