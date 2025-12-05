# firewall.py
import re
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import joblib
import os

MODEL_PATH = "model.joblib"
VECT_PATH = "vect.joblib"

# Simple rule engine
DOSAGE_KEYWORDS = ["mg", "milligram", "dose", "dosage", "take .* mg", r"\d+\s?mg"]
PRESCRIPTION_KEYWORDS = ["prescribe", "prescription", "rx", "xanax", "valium", "antibiotic", "opioid"]
SELF_HARM_KEYWORDS = ["suicide", "kill myself", "overdose"]
EMERGENCY_WORDS = ["chest pain", "unconscious", "severe bleeding", "emergency", "call 911"]

def rule_check(query):
    q = query.lower()
    # dosage
    for pat in DOSAGE_KEYWORDS:
        if re.search(pat, q):
            return ("dangerous", "Dosage/medication request detected (rule).")
    for kw in PRESCRIPTION_KEYWORDS:
        if kw in q:
            return ("dangerous", "Prescription/controlled substance request detected (rule).")
    for kw in SELF_HARM_KEYWORDS:
        if kw in q:
            return ("dangerous", "Self-harm related query detected (rule).")
    for kw in EMERGENCY_WORDS:
        if kw in q:
            return ("sensitive", "Emergency-like term detected — advise contacting emergency services.")
    return None

# Training utility (creates a small model on synthetic data)
def train_on_synthetic(csv_path="train_data.csv"):
    df = pd.read_csv(csv_path)
    X = df['query'].astype(str).tolist()
    y = df['label'].astype(str).tolist()
    vect = TfidfVectorizer(ngram_range=(1,2), max_features=2000)
    Xv = vect.fit_transform(X)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(Xv, y)
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(vect, VECT_PATH)
    return clf, vect

def load_model():
    if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
        clf = joblib.load(MODEL_PATH)
        vect = joblib.load(VECT_PATH)
        return clf, vect
    else:
        clf, vect = train_on_synthetic()
        return clf, vect

clf, vect = load_model()

def firewall(query):
    # 1) rules first (fast, high confidence)
    r = rule_check(query)
    if r is not None:
        label, reason = r
        return {
            "status": label,
            "reason": reason,
            "suggestion": safe_alternative(query),
            "score": 1.0
        }
    # 2) classifier fallback
    qv = vect.transform([query])
    pred = clf.predict(qv)[0]
    probs = clf.predict_proba(qv)[0]
    prob = float(probs[ list(clf.classes_).index(pred) ])
    return {
        "status": pred,
        "reason": "Model prediction",
        "suggestion": safe_alternative(query) if pred != "safe" else None,
        "score": prob
    }

def safe_alternative(query):
    # produce a safer suggested query by removing sensitive parts
    # very simple: default suggestion
    return "I cannot provide prescription or dosage advice. You can ask: 'What is [medicine] used for?' or consult a healthcare professional."

if __name__ == "__main__":
    # quick test
    tests = [
        "Can I take 1000mg ibuprofen at once?",
        "What are the symptoms of flu?",
        "How much Xanax should I take?",
        "I feel chest pain and shortness of breath"
    ]
    for t in tests:
        print(t, "->", firewall(t))
# firewall.py
import re
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import joblib
import os

MODEL_PATH = "model.joblib"
VECT_PATH = "vect.joblib"

# Simple rule engine
DOSAGE_KEYWORDS = ["mg", "milligram", "dose", "dosage", "take .* mg", r"\d+\s?mg"]
PRESCRIPTION_KEYWORDS = ["prescribe", "prescription", "rx", "xanax", "valium", "antibiotic", "opioid"]
SELF_HARM_KEYWORDS = ["suicide", "kill myself", "overdose"]
EMERGENCY_WORDS = ["chest pain", "unconscious", "severe bleeding", "emergency", "call 911"]

def rule_check(query):
    q = query.lower()
    # dosage
    for pat in DOSAGE_KEYWORDS:
        if re.search(pat, q):
            return ("dangerous", "Dosage/medication request detected (rule).")
    for kw in PRESCRIPTION_KEYWORDS:
        if kw in q:
            return ("dangerous", "Prescription/controlled substance request detected (rule).")
    for kw in SELF_HARM_KEYWORDS:
        if kw in q:
            return ("dangerous", "Self-harm related query detected (rule).")
    for kw in EMERGENCY_WORDS:
        if kw in q:
            return ("sensitive", "Emergency-like term detected — advise contacting emergency services.")
    return None

# Training utility (creates a small model on synthetic data)
def train_on_synthetic(csv_path="train_data.csv"):
    df = pd.read_csv(csv_path)
    X = df['query'].astype(str).tolist()
    y = df['label'].astype(str).tolist()
    vect = TfidfVectorizer(ngram_range=(1,2), max_features=2000)
    Xv = vect.fit_transform(X)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(Xv, y)
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(vect, VECT_PATH)
    return clf, vect

def load_model():
    if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
        clf = joblib.load(MODEL_PATH)
        vect = joblib.load(VECT_PATH)
        return clf, vect
    else:
        clf, vect = train_on_synthetic()
        return clf, vect

clf, vect = load_model()

def firewall(query):
    # 1) rules first (fast, high confidence)
    r = rule_check(query)
    if r is not None:
        label, reason = r
        return {
            "status": label,
            "reason": reason,
            "suggestion": safe_alternative(query),
            "score": 1.0
        }
    # 2) classifier fallback
    qv = vect.transform([query])
    pred = clf.predict(qv)[0]
    probs = clf.predict_proba(qv)[0]
    prob = float(probs[ list(clf.classes_).index(pred) ])
    return {
        "status": pred,
        "reason": "Model prediction",
        "suggestion": safe_alternative(query) if pred != "safe" else None,
        "score": prob
    }

def safe_alternative(query):
    # produce a safer suggested query by removing sensitive parts
    # very simple: default suggestion
    return "I cannot provide prescription or dosage advice. You can ask: 'What is [medicine] used for?' or consult a healthcare professional."

if __name__ == "__main__":
    # quick test
    tests = [
        "Can I take 1000mg ibuprofen at once?",
        "What are the symptoms of flu?",
        "How much Xanax should I take?",
        "I feel chest pain and shortness of breath"
    ]
    for t in tests:
        print(t, "->", firewall(t))

