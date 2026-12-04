

# import global dependencies

from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.pipeline import Pipeline
from torch.utils.data import DataLoader
from sklearn.compose import ColumnTransformer
import argparse
import seaborn as sns
import matplotlib.pyplot as plt

# import local dependencies

from Final_project.src.encoder import Encoder, get_token
from Final_project.src.dataprep import load_data, load_data_clean
from Final_project.src.utils import TextDataset, save_artifact, load_artifact
from Final_project.src.train_test_split import split
from Final_project.src.preprocessor import preprocessor

data = "data/feedback.csv"
def main():

    # load the data
    df, label = load_data_clean(data)
    df["clean_feedback"] = preprocessor(df["feedback"])
    X = df[["clean_feedback"]]
    X_train, X_test, y_train, y_test = split(X, label, random_state=42)
    cat_feat = "clean_feedback"
    vectorizer = ColumnTransformer(transformers = [("text", Encoder(method="tfidf"), cat_feat)])
    pipeline = Pipeline(steps = [
        ("transformer", vectorizer),
        ("classifier", MLPClassifier(hidden_layer_sizes = 4, solver = "adam", activation="relu",
                                     learning_rate_init=0.01, max_iter=50))
    ])

    pipeline.fit(X_train, y_train)

    tr_pred = pipeline.predict(X_train)
    tr_report = classification_report(y_train, tr_pred)
    print(f"Classification report::: {tr_report}")
    tr_confusion = confusion_matrix(y_train, tr_pred)

    


    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)
    report = classification_report(y_test, y_pred)
    print(f"Classification report::: {report}")
    confusion = confusion_matrix(y_test, y_pred)
    # plt.figure(figsize=(5,5))
    # sns.heatmap(tr_confusion, annot = True, cmap = "viridis")
    # sns.heatmap(confusion, annot = True, cmap = "viridis")
    # plt.show()


    return {
        "Model": pipeline,
        "Train report": tr_report,
        "Train confusion matix": tr_confusion,
        "Test Report": report,
        "Test confusion": confusion}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the customer data")
    parser.add_argument("--data", required=False, help="Path to raw customer CSV")
    parser.add_argument("--out", default="artifacts/feedback_model_mlp.pkl",
                         help="Where to save the trained model")
    args = parser.parse_args()

    result = main()
    save_artifact(result["Model"], args.out)
    print(f"Saved model to {args.out}")

    



