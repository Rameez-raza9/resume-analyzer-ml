"""
train.py - Train the Resume Category Classifier

This script:
1. Loads resume_data.csv from the dataset/ folder
2. Cleans resume text
3. Converts text to numbers using TF-IDF Vectorizer
4. Trains a Logistic Regression classifier
5. Saves model.pkl and vectorizer.pkl to models/ folder

Run once before starting the web app:
    python train.py
"""

import os
import re
import pickle
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "resume_data.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "model.pkl"
VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"


def clean_text(text: str) -> str:
    """Lowercase text and remove special characters (keeps letters and spaces)."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_dataset(path: Path) -> pd.DataFrame:
    """Load CSV and validate required columns."""
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {path}\n"
            "Place your CSV file at dataset/resume_data.csv with columns: Resume, Category"
        )

    df = pd.read_csv(path)

    required_columns = {"Resume", "Category"}
    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"CSV must contain columns: {required_columns}. Found: {list(df.columns)}"
        )

    df = df.dropna(subset=["Resume", "Category"])
    df["Resume"] = df["Resume"].astype(str).apply(clean_text)
    df["Category"] = df["Category"].astype(str).str.strip()

    df = df[df["Resume"].str.len() > 0]
    df = df[df["Category"].str.len() > 0]

    if len(df) < 2:
        raise ValueError("Dataset needs at least 2 valid rows to train.")

    return df


def train_and_save():
    """Train TF-IDF + Logistic Regression and save pickle files."""
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading dataset...")
    df = load_dataset(DATASET_PATH)

    X = df["Resume"]
    y = df["Category"]

    print(f"Samples: {len(df)} | Categories: {df['Category'].nunique()}")
    print("Categories:", sorted(df["Category"].unique().tolist()))

    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

    print("Fitting TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=5000,
        stop_words="english",
        ngram_range=(1, 2),
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    print("Training Logistic Regression...")
    model = LogisticRegression(max_iter=1000, solver="lbfgs", random_state=42)
    model.fit(X_train_tfidf, y_train)

    y_pred = model.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {accuracy:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    with open(VECTORIZER_PATH, "wb") as f:
        pickle.dump(vectorizer, f)

    print(f"\nSaved model to: {MODEL_PATH}")
    print(f"Saved vectorizer to: {VECTORIZER_PATH}")
    print("Training complete! Run: python run.py")


if __name__ == "__main__":
    train_and_save()
