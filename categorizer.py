# ==============================================
# Smart Expense Categorizer - Inference Module (Fixed MPNet version)
# ==============================================

import os
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from functools import lru_cache


# === 1️⃣ CACHE MODEL & EMBEDDER LOADING ===
@lru_cache(maxsize=1)
def load_models():
    """
    Loads and caches the sentence embedder + classifier.
    """
    # ✅ Full path to your trained model
    model_path = r"C:\Users\swastik dasgupta\Desktop\finance project\notebooks\models\category_classifier_embeddings_v4.pkl"

    # ✅ Use the same embedder architecture used during training
    embedder = SentenceTransformer('multi-qa-mpnet-base-dot-v1')

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"❌ Model file not found at: {model_path}\nPlease train and save v4 model first.")

    print("🔄 Loading model and embedder (MPNet 768d)...")
    model = joblib.load(model_path)

    # ✅ Optional safety check — ensures embedder dimension matches model expectation
    if hasattr(model, "coef_") and model.coef_.shape[1] != 768:
        raise ValueError("❌ The model was not trained with MPNet embeddings (768d). Please retrain or align embedder.")

    print("✅ Model and embedder loaded successfully.")
    return model, embedder


# === 2️⃣ MAIN PREDICTION FUNCTION ===
def predict_category(texts):
    """
    Predicts expense categories for given transaction descriptions.
    Input: str or list[str]
    Output: list of tuples [(text, predicted_category)]
    """
    model, embedder = load_models()

    # Accept both single string and list
    if isinstance(texts, str):
        texts = [texts]

    # Clean input
    texts_cleaned = [t.strip().lower() for t in texts if t and isinstance(t, str)]
    if not texts_cleaned:
        return []

    # Generate embeddings
    embeddings = embedder.encode(texts_cleaned, show_progress_bar=False)
    preds = model.predict(embeddings)

    # Return paired results
    return list(zip(texts_cleaned, preds))


# === 3️⃣ TEST (optional standalone run) ===
if __name__ == "__main__":
    samples = [
        "uber ride to airport",
        "zomato lunch order",
        "salary credited from company",
        "electricity bill for october",
        "amazon purchase of headphones",
        "doctor consultation fee",
        "mutual fund investment",
        "donation to charity"
    ]
    results = predict_category(samples)

    print("\n🧾 Model Predictions:")
    for text, category in results:
        print(f"{text:<40} ➜  {category}")

