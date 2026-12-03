


"""This module contains data preparation functions for the fake news classification project.
It includes functions to load the dataset, clean the text data."""

import pandas as pd

def load_data_clean(filepath: str = None):
    """
    Load the dataset from a CSV file

    Args:
        file_path (str): Path to the CSV file containing the dataset."""

    df = pd.read_csv(filepath)
    
    df["label"] = df["true_theme"].map({
        'workload_pacing':0, 'lecture_clarity':1, 'grading_feedback':2,
        'course_materials_platform':3, 'instructor_support':4,
        'positive_overall':5, 'group_projects':6, 'facilities_schedule':7
    })
    df = df.dropna(axis=0)
    df = df.drop(columns=["comment_id", "course_code", "term", "submitted_date", "rating", "season", "true_theme"])
    print(df)
    return df

def load_data(filepath: str = None):
    df = pd.read_csv(filepath)
    print(df)
    return df

cat_feat = "clean_text"


if __name__ == "__main__":
    load_data_clean("data/feedback_mg.csv", "true_theme")