

import pandas as pd
import joblib


def classify_feedback(feedback):
    df = pd.DataFrame([feedback])
    predictor = joblib.load("artifacts/feedback_model_mlp.pkl")
    prediction = predictor.predict(df)[0]
    probability = predictor.predict_proba(df)[0]
    if prediction == 0:
        output = "Workload Pacing"
    elif prediction == 1:
        output = "Lecture Clarity"
    elif prediction == 2:
        output = "Grading Feedback"
    elif prediction == 3:
        output = "Course Materials Platform"
    elif prediction == 4:
        output = "Instructor Support"
    elif prediction == 5:
        output = "Positive Overall"
    elif prediction == 6:
        output = "Group_Projects"
    elif prediction == 7:
        output = "Facilities Schedule"
    elif prediction == 8:
        output = "Facilities Schedule|Lecture Clarity"
    elif prediction == 9:
        output = "Group Projects|Grading Feedback"
    elif prediction == 10:
        output = "Positive Overall|Workload Pacing"
    elif prediction == 11:
        output = "Lecture Clarity|Course Materials Platform"
    elif prediction == 12:
        output = "Instructor Support|Workload Pacing"
    elif prediction == 13:
        output = "Workload Pacing|Grading Feedback"

    return {
        "Prediction": output,
        "Probability": probability.tolist()
    }

    