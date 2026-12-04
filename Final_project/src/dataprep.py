


"""This module contains data preparation functions for the fake news classification project.
It includes functions to load the dataset, clean the text data."""

import pandas as pd

def load_data_clean(filepath: str = None):
    """
    Load the dataset from a CSV file

    Args:
        file_path (str): Path to the CSV file containing the dataset."""

    df = pd.read_csv(filepath)
    
    df["Label"] = df["label"].map({
        'workload_pacing':0, 'lecture_clarity':1, 'grading_feedback':2,
        'course_materials_platform':3, 'instructor_support':4,
        'positive_overall':5, 'group_projects':6, 'facilities_schedule':7, "facilities_schedule|lecture_clarity": 8,
        "group_projects|grading_feedback":9, "positive_overall|workload_pacing":10,
        "lecture_clarity|course_materials_platform":11, "instructor_support|workload_pacing":12,
        "workload_pacing|grading_feedback":13
    })
    df = df.dropna(axis=0)
    label = df["Label"]
    print(df)

    return df, label

def load_data(filepath: str = None):
    df = pd.read_csv(filepath)
    print(df)
    return df



if __name__ == "__main__":
    load_data_clean("data/feedback.csv")