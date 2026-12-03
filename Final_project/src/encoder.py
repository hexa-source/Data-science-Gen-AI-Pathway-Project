import os
import torch
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from torch import nn
from torchtext.data.utils import get_tokenizer
from sklearn.preprocessing import OneHotEncoder

from Final_project.src.utils import Parser
from Final_project.src.train_test_split import split

    # vocab = sorted(set(
    #     word
    #     for token in df["clean_text"]
    #     for word in token
    # ))
    # vocab_size = len(vocab)
def get_token(text: str) -> str:
    tokenizer = get_tokenizer("basic_english")
    tokens = tokenizer(text)
    return tokens
# function for OneHot encoding method
def OneHotencoder(text_doc=None):

    token = get_token(text_doc)
    print(f"Tokens: {token}")
    token_size = len(token)
    one_hot_vector = torch.eye(token_size)
    one_hot_dict = {word: one_hot_vector[i] for i, word in enumerate(token)}
    print(one_hot_dict)
    return one_hot_dict

# function for Bag of Word encoding method
def BoWE_Encoder(text_doc = None):

    tok = get_tokenizer("basic_english")
    vectorizer = CountVectorizer(tokenizer=tok, token_pattern=None, lowercase=False)
    X = vectorizer.fit_transform(text_doc)
    X = torch.tensor(X.toarray(), dtype = torch.float32)
    name = vectorizer.get_feature_names_out()
    print(f"Bag Counts: {X}")
    print(f"Words: {name}")
    return X, name

# function for TF-IDF encoding method
def TFIDF_Encoder(text_doc = None):
    tok = get_tokenizer("basic_english")
    vectorizer = TfidfVectorizer(tokenizer=tok, token_pattern=None, lowercase=False)
    X = vectorizer.fit_transform(text_doc)
    X = torch.tensor(X.toarray(), dtype = torch.float32)
    name = vectorizer.get_feature_names_out()
    print(X)
    print(name)
    return X

# function for Embedding encoding method
def EmbeddingEncode(text_doc = None):

    token = get_token(text_doc)
    print(f"Tokens: {token}")
    token_to_idx = {tokens: i for i, tokens in enumerate(token)}
    inputs = torch.LongTensor([token_to_idx[t] for t in token])
    embedding = nn.Embedding(num_embeddings=len(token), embedding_dim=10)
    output = embedding(inputs)
    print(output)

    return output


def Encoder(method: str = "tfidf"):
    
    if method == "BoW":
        tok = get_tokenizer("basic_english")
        vectorizer = CountVectorizer(tokenizer=tok, token_pattern=None, lowercase=False)

    elif method == "tfidf":
        tok = get_tokenizer("basic_english")
        vectorizer = TfidfVectorizer(tokenizer=tok, token_pattern=None, lowercase=False)      
        
    return vectorizer




if __name__ == "__main__":
    X_train, X_test, y_train, y_test = split()
    encoded_text = Encoder(X_train["clean_text"], method=Parser()["encode"])
    print(encoded_text)