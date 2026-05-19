"""
app/ml/predictor.py — Job category prediction using TF-IDF + Logistic Regression.
"""

from typing import Any, Dict

from app.utils.text_cleaner import clean_text


def predict_category(
    resume_text: str,
    model: Any,
    vectorizer: Any,
) -> Dict:
    """
    Predict job category and confidence scores for all classes.

    Args:
        resume_text: Raw text from PDF
        model: Trained LogisticRegression classifier
        vectorizer: Fitted TfidfVectorizer

    Returns:
        dict with category, confidence, all_scores
    """
    cleaned = clean_text(resume_text)
    if len(cleaned) < 20:
        raise ValueError(
            "Resume text is too short after extraction. "
            "Please upload a complete resume PDF."
        )

    features = vectorizer.transform([cleaned])
    prediction = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    classes = model.classes_

    confidence_scores = {
        str(classes[i]): round(float(probabilities[i]) * 100, 2)
        for i in range(len(classes))
    }
    sorted_scores = dict(
        sorted(confidence_scores.items(), key=lambda x: x[1], reverse=True)
    )
    top_confidence = sorted_scores.get(str(prediction), 0.0)

    return {
        "category": str(prediction),
        "confidence": top_confidence,
        "all_scores": sorted_scores,
    }
