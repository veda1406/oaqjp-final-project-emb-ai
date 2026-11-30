"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("emotion-form");
    const input = document.getElementById("textToAnalyze");
    const output = document.getElementById("system_response");

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        output.textContent = "Analyzing...";
        try {
            const query = new URLSearchParams({ textToAnalyze: input.value });
            const response = await fetch(`/emotionDetector?${query.toString()}`);
            output.textContent = await response.text();
        } catch (error) {
            output.textContent = "Unable to reach the emotion detection service. Please try again.";
        }
    });
});
