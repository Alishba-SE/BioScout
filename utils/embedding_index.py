# utils/embedding_index.py
import os
import pickle
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
from config import STORAGE_CONFIG

class RAGRetriever:
    def __init__(self):
        # Detect device once at initialization
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Initialize model safely
        self.embedder = self._initialize_model()
        
        # Setup paths and storage
        os.makedirs(STORAGE_CONFIG["EMBEDDING_FOLDER"], exist_ok=True)
        self.index_path = os.path.join(STORAGE_CONFIG["EMBEDDING_FOLDER"], "embeddings.npy")
        self.texts_path = os.path.join(STORAGE_CONFIG["EMBEDDING_FOLDER"], "texts.pkl")
        self.embeddings = None
        self.texts = []
        
        # Load existing index if available
        self.load_index()

    def _initialize_model(self):
        """Safely initialize the sentence transformer model"""
        model = SentenceTransformer(
            'sentence-transformers/all-MiniLM-L6-v2',
            device='cpu'  # Initial load on CPU
        )
        
        # Only move to GPU if available and not meta tensors
        if self.device.type == 'cuda':
            try:
                model.to(self.device)
            except NotImplementedError:
                # Fallback to CPU if GPU transfer fails
                self.device = torch.device('cpu')
        return model

    def build_index(self, df: pd.DataFrame = None):
        """Build or rebuild the search index"""
        if df is None:
            from database import query_db
            df = query_db("SELECT * FROM observations")
        
        # Prepare texts more efficiently
        self.texts = (
            df['common_name'].fillna('') + " " +
            df['species_name'].fillna('') + " " +
            df['notes'].fillna('')
        ).tolist()
        
        # Batch processing with proper device handling
        batch_size = 32  # Adjust based on your GPU memory
        self.embeddings = np.concatenate([
            self.embedder.encode(
                self.texts[i:i+batch_size],
                show_progress_bar=False,
                convert_to_numpy=True,
                device=self.device
            )
            for i in range(0, len(self.texts), batch_size)
        ])
        
        # More efficient normalization
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)  # Avoid division by zero
        self.embeddings = self.embeddings / norms
        
        # Save index
        self._save_index()

    def _save_index(self):
        """Save the index to disk with error handling"""
        try:
            np.save(self.index_path, self.embeddings)
            with open(self.texts_path, 'wb') as f:
                pickle.dump(self.texts, f)
        except Exception as e:
            print(f"Error saving index: {e}")

    def load_index(self):
        """Load index from disk with better error handling"""
        try:
            if os.path.exists(self.index_path):
                self.embeddings = np.load(self.index_path)
            if os.path.exists(self.texts_path):
                with open(self.texts_path, 'rb') as f:
                    self.texts = pickle.load(f)
        except Exception as e:
            print(f"Error loading index: {e}")
            self.embeddings = None
            self.texts = []

    def retrieve_context(self, question: str, top_k: int = 5) -> tuple:
        """Retrieve relevant context for a question with improved efficiency"""
        if not self.texts or self.embeddings is None:
            return [], []
        
        try:
            # Encode question
            q_emb = self.embedder.encode(
                question,
                show_progress_bar=False,
                convert_to_numpy=True,
                device=self.device
            )
            q_emb = q_emb / np.linalg.norm(q_emb)
            
            # Efficient similarity calculation
            sims = np.dot(self.embeddings, q_emb.T).flatten()
            top_indices = np.argpartition(-sims, top_k)[:top_k]  # More efficient than sort
            
            # Get top results
            contexts = [self.texts[i] for i in top_indices]
            sources = [{"type": "observation", "source": f"Record {i+1}"} for i in top_indices]
            
            return contexts, sources
            
        except Exception as e:
            print(f"Retrieval error: {e}")
            return [], []