from sklearn.feature_extraction.text import TfidfVectorizer
from rank_bm25 import BM25Okapi
from rapidfuzz import process, fuzz
import numpy as np
from .embeddings import embed_texts

# Simple canonical skills list (expandable)
CANONICAL_SKILLS = [
    "python", "node.js", "node", "rest api", "docker", "pytorch", "tensorflow",
    "aws", "git", "html", "css", "javascript", "react"
]

def fuzzy_skill_match(text: str, top_k=5):
    results = process.extract(text, CANONICAL_SKILLS, scorer=fuzz.token_sort_ratio, limit=top_k)
    return results

def keyword_score(jd_text: str, resume_text: str):
    vect = TfidfVectorizer(ngram_range=(1,2), stop_words='english')
    docs = [jd_text, resume_text]
    tfidf = vect.fit_transform(docs)
    sims = (tfidf * tfidf.T).A
    return float(sims[0,1])

def bm25_score(jd_text: str, resume_text: str):
    tokenized = [r.split() for r in [jd_text, resume_text]]
    bm25 = BM25Okapi(tokenized)
    scores = bm25.get_scores(jd_text.split())
    return float(scores[1]) if len(scores) > 1 else 0.0

def semantic_score(jd_text: str, resume_text: str):
    emb = embed_texts([jd_text, resume_text])
    a = np.array(emb[0])
    b = np.array(emb[1])
    cos = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))
    return cos

def compute_final_score(jd_text: str, resume_text: str, must_have: list = None):
    if must_have is None:
        must_have = []
    ks = keyword_score(jd_text, resume_text)
    ss = semantic_score(jd_text, resume_text)
    missing = []
    for skill in must_have:
        r = process.extractOne(skill, resume_text.split(), scorer=fuzz.partial_ratio)
        if not r or r[1] < 70:
            missing.append(skill)
    hard_match = max(0.0, ks - 0.1 * len(missing))
    final_raw = 0.5 * hard_match + 0.25 * ss + 0.25 * ks
    final_score = int(max(0, min(100, round(final_raw * 100))))
    return {
        "final_score": final_score,
        "keyword_score": ks,
        "semantic_score": ss,
        "missing_skills": missing
    }
