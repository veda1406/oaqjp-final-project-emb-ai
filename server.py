"""Run the Flask web application for Watson emotion detection."""

from flask import Flask, render_template, request

from EmotionDetection import emotion_detector

app = Flask(__name__)


@app.get("/")
def home():
    """Render the emotion detection form."""
    return render_template("index.html")


@app.get("/emotionDetector")
def emotion_detector_route():
    """Analyze submitted text and return a readable result."""
    text_to_analyze = request.args.get("textToAnalyze", "")
    result = emotion_detector(text_to_analyze)
    if result["dominant_emotion"] is None:
        return "Invalid text! Please try again!", 200

    emotion_summary = ", ".join(
        f"'{emotion}': {result[emotion]}" for emotion in
        ("anger", "disgust", "fear", "joy")
    )
    return (
        f"For the given statement, the system response is {emotion_summary} "
        f"and 'sadness': {result['sadness']}. The dominant emotion is "
        f"{result['dominant_emotion']}."
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
