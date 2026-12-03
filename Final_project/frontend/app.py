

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

# Where your FastAPI /predict endpoint lives. Override with: set API_URL=http://host:port/guess
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/guess")


def classify(raw_text: str) -> str:
    raw_text = (raw_text or "").strip()
    if not raw_text:
        return "Please enter a feedback."

    try:
        res = requests.post(API_URL, json={"Feedback": raw_text}, timeout=30)
        res.raise_for_status()
        return str(res.json()["True Theme"])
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
    inputs=gr.Textbox(label="raw_text", placeholder="e.g. Overall, I would like to understand why I lost marks on the final project!! Please consider this."),
    outputs=gr.Textbox(label="True Theme", info= "Prediction is subject to further research/training as feedback dataset increases"),
    title="Student Feedback Topic Modeling",
    description="Type your feedback and the model (served by FastAPI) output the true theme of the feedback.",
    examples=["Overall, I would like to understand why I lost marks on the final project!! Please consider this."],
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()