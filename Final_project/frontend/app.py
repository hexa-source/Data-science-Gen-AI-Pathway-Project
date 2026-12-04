

"""Gradio demo front end that talks to the FastAPI server.

1. Start the API first (from the project root), e.g.:
       uvicorn main:app --reload --port 8000
2. Then run this demo:
       pip install gradio requests
       python app_gradio.py
"""


import os

import gradio as gr
import requests

# Where your FastAPI /predict endpoint lives. Override with: set API_URL=http://host:port/classify
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/classify")


def classify(course_code, season, rating, clean_feedback):
    clean_feedback = (clean_feedback or "").strip()
    if not clean_feedback:
        return "Please enter a feedback."

    try:
        res = requests.post(API_URL, json={"course_code":course_code,
                                           "season":season,
                                           "rating":rating,
                                           "clean_feedback": clean_feedback}, timeout=30)
        res.raise_for_status()
        return str(res.json()["label"])
    except requests.exceptions.ConnectionError:
        return f"Cannot reach the API at {API_URL}. Is the FastAPI server running?"
    except requests.exceptions.HTTPError:
        return f"API error {res.status_code}: {res.text}"
    except (KeyError, ValueError):
        return f"Unexpected response from the API: {res.text}"
    except Exception as e:
        return f"Error: {e}"


demo = gr.Interface(
    fn=classify,
    inputs=[
        gr.Textbox(label="Course Code", placeholder="Enter course code"),
        gr.Dropdown(choices=["Fall", "Spring", "Summer"], label="Season"),
        gr.Slider(minimum=1, maximum=5, step=1, value=3, label= "Rating(1 = Poor, 5 = Excellent)"),
        gr.Textbox(label="Feedback", placeholder="Enter feedback...")
        
        ],
    outputs=gr.Textbox(label="Theme", info= "Prediction is subject to further research/training as feedback dataset increases"),
    title="Student Feedback Topic Modelling",
    description="Type your feedback and the model (served by FastAPI) output the true theme of the feedback.",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()