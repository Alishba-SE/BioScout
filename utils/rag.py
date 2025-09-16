# utils/rag.py

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Tuple
import pandas as pd
import numpy as np
import os

class SimpleRAG:
    def __init__(self, documents: List[str]):
        self.documents = documents
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.doc_vectors = self.vectorizer.fit_transform(self.documents)

    def retrieve(self, question: str, top_k: int = 3) -> List[Tuple[str, float]]:
        q_vector = self.vectorizer.transform([question])
        sims = cosine_similarity(q_vector, self.doc_vectors).flatten()
        top_indices = sims.argsort()[-top_k:][::-1]
        return [(self.documents[i], sims[i]) for i in top_indices]

def answer_question(species_name: str, df: pd.DataFrame) -> str:
    # Search species info in notes or KB
    docs = (df['common_name'].fillna('') + ' ' +
            df['species_name'].fillna('') + ' ' +
            df['notes'].fillna('')).tolist()

    kb_file = "data/knowledge_base.csv"
    if os.path.exists(kb_file):
        kb_df = pd.read_csv(kb_file)
        kb_texts = kb_df['content'].fillna('').tolist()
        docs += kb_texts

    if not docs:
        return "No knowledge base available to answer the question."

    rag = SimpleRAG(docs)
    results = rag.retrieve(species_name)  # only search using species name

    if results:
        return results[0][0]
    else:
        return "Sorry, I couldn't find detailed information."
