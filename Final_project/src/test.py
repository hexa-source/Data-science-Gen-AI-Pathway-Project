


import pandas as pd

from Final_project.src.utils import load_artifact
from Final_project.src.preprocessor import pipeline


FEATURE_ORDER = ["clean_text"]

def predict_one(model_path: str, record: dict) -> dict:
   
    model = load_artifact(model_path)
    X = pd.DataFrame([record], columns=FEATURE_ORDER)
    X["cleaned"] = X["clean_text"].apply(lambda t: pipeline(t, method= "lemmatize", spelling_correction=False,
                                                         ticon_method="convert", oji_method="convert"))
    # X = X.drop(columns=["clean_text"])
    prediction = model.predict(X)[0]
    return {
        "prediction": int(prediction)}


if __name__ == "__main__":
    example = {
        "clean_text": "Would take another course with this team without hesitation"
    }
    result = predict_one("artifacts/model__mlp1.pkl", example)
    print(result)

