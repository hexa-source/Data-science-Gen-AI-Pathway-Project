

"""In this module, we define the Preprocessor class, which is responsible
for preprocessing the input data for machine learning tasks. The class includes
methods for text cleaning step (lowercasing, removing HTML tags, etc.), tokenization, and lemmatization.
It also provides functionality to handle missing values and encode categorical variables."""

import re
import pandas as pd
import string
import time
import nltk
from torchtext.data.utils import get_tokenizer
from nltk.corpus import stopwords
from nltk.probability import FreqDist
from nltk.stem import WordNetLemmatizer, PorterStemmer
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from spellchecker import SpellChecker

# Local module
from Final_project.src.dataprep import load_data
from Final_project.src.utils import Parser
from Final_project.src.utils import EMO_UNICODE, EMOTICONS, UNICODE_EMO


# One-time downloads (safe to re-run)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)

STOP_WORDS = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()
stemmer = PorterStemmer()


# Individual cleaning functions (each does exactly one job)

def rm_rareword(text: str, threshold: int = 2) -> str:
    fred_dist = FreqDist(text)
    common_tokens = [token for token in text if fred_dist[token] > threshold]
    return common_tokens


def get_token(text: str) -> str:
    tokenizer = get_tokenizer("basic_english")
    tokens = tokenizer(text)
    return tokens

def to_lowercase(text: str) -> str:
    return text.lower()


def remove_html(text: str) -> str:
    """Remove HTML tags like <p>, <br/>, <a href=...>."""
    return re.sub(r"<.*?>", " ", text)


def remove_urls(text: str) -> str:
    """Remove http(s):// links and www. links."""
    return re.sub(r"http\S+|www\.\S+", " ", text)


def remove_source_tags(text: str) -> str:
    """Remove the 'WASHINGTON (Reuters) -' prefix to avoid data leakage.
    Expects lowercase text, so run it after to_lowercase."""
    return re.sub(r"^.{0,60}?\(reuters\)\s*-\s*", "", text)


def remove_punctuation(text: str) -> str:
    PUNC_TO_REMOVE = string.punctuation
    """Keep only letters and spaces (drops punctuation, digits, symbols)."""
    return text.translate(str.maketrans("", "", PUNC_TO_REMOVE))


def remove_stopwords(text: str) -> str:
    return " ".join(word for word in text.split() if word not in STOP_WORDS)


def lemmatize_text(text: str) -> str:
    """Reduce words to dictionary form: 'studies' -> 'study', 'countries' -> 'country'."""
    return " ".join(lemmatizer.lemmatize(word) for word in text.split())


def stem_text(text: str) -> str:
    """Chop words to a crude root: 'running' -> 'run', 'political' -> 'polit'."""
    return " ".join(stemmer.stem(word) for word in text.split())

def correct_spelling(text: str) -> str:
    """Correct spelling mistakes in the text."""
    spell = SpellChecker()
    corrected_text = []
    misspelled_words = spell.unknown(text.split())
    for word in text.split():
        if word in misspelled_words:
            corrected_text.append(spell.correction(word))
        else:
            corrected_text.append(word)
    return " ".join(corrected_text)

def remove_emoji(string):
    emoji_pattern = re.compile("["
                           u"\U0001F600-\U0001F64F"  # emoticons
                           u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                           u"\U0001F680-\U0001F6FF"  # transport & map symbols
                           u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                           u"\U00002702-\U000027B0"
                           u"\U000024C2-\U0001F251"
                           "]+", flags=re.UNICODE)
    return emoji_pattern.sub(r'', string)

def convert_emojis(text):
    for emot in UNICODE_EMO:
        text = re.sub(r'('+emot+')', "_".join(UNICODE_EMO[emot].replace(",","").replace(":","").split()), text)
    return text

def remove_emoticons(text):
    emoticon_pattern = re.compile(u'(' + u'|'.join(k for k in EMOTICONS) + u')')
    return emoticon_pattern.sub(r'', text)

def convert_emoticons(text):
    for emot in EMOTICONS:
        text = re.sub(u'('+emot+')', "_".join(EMOTICONS[emot].replace(",","").split()), text)
    return text


# Pipeline:

def pipeline(text: str, method: str = "lemmatize", spelling_correction: bool = False,
             ticon_method: str = "remove", oji_method:str = "remove", rare_words: bool = False,
             tokenize: bool = False) -> str:
    """method: 'lemmatize', 'stem', or None (skip normalization)."""
    
    text = to_lowercase(text)
    print(f"After lowercase: {text[:60]}...")
    text = remove_html(text)
    print(f"After html: {text[:60]}...")
    text = remove_urls(text)
    print(f"After Url: {text[:60]}...")
    text = remove_source_tags(text)
    print(f"After source_tag: {text[:60]}...")
    text = remove_punctuation(text)
    print(f"After punctuation: {text[:60]}...")
    text = remove_stopwords(text)
    print(f"After stopwords: {text[:60]}...")
    if oji_method == "remove":
        text = remove_emoji(text)
        print(f"After Emoji: {text}")
    elif oji_method == "convert":
        text = convert_emojis(text)
        print(f"After Emoji: {text}")
    if ticon_method == "remove":
        text = remove_emoticons(text)
        print(f"After Ticons: {text}")
    elif ticon_method == "convert":
        text = convert_emoticons(text)
        print(f"After Ticons: {text}")

    if spelling_correction:
        text = correct_spelling(text)
        print(f"After spelling correction: {text[:60]}...")
    if method == "lemmatize":
        text = lemmatize_text(text)
        print(f"After lematized: {text[:60]}...")
    elif method == "stem":
        text = stem_text(text)
        print(f"After stemmer: {text[:60]}...")
    if tokenize:
        text = get_token(text)
        print(f"Tokens: {text}")
    if rare_words:

        text = rm_rareword(text)
        print(f"Remove Rarewords From Tokens{text}")
    
    return text


def preprocessor():
    df = load_data(Parser()["root"])
    df["clean_text"] = df["text_raw"].apply(lambda t: pipeline(t, method= "lemmatize", spelling_correction=False,
                                                     ticon_method="convert", oji_method="convert"))
    df = df[df["clean_text"] != ""].reset_index(drop=True)
    df = df.drop(columns=["text_raw"])
    print("Text processing completed successfuly...")
    print(df)
    df.to_csv("data/feedback_prep.csv", index = False)
    return df


if __name__ == "__main__":
    preprocessor()