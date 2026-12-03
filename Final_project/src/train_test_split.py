"""This module contains functionality for splitting data into training and testing sets."""


from sklearn.model_selection import train_test_split

import pandas as pd



def split(df:pd.DataFrame, test_size: float = 0.25, random_state: int = 42):

    X = df[["clean_text"]]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = test_size,
                                                        random_state = random_state,
                                                        )
    return X_train, X_test, y_train, y_test