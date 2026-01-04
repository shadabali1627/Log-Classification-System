import numpy as np
import os
from typing import Tuple, List, Dict
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import DBSCAN
from sentence_transformers import SentenceTransformer
import joblib

class BertProcessor:
    def __init__(self, model_path: str = "models/logistic_model.pkl"):
        # Load embedding model
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.model_path = model_path
        self.model = self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            return joblib.load(self.model_path)
        else:
            return LogisticRegression(max_iter=1000)

    def save_model(self):
        joblib.dump(self.model, self.model_path)

    def get_embedding(self, text: str) -> np.ndarray:
        return self.embedder.encode([text])[0]

    def train_model(self, texts: List[str], labels: List[str]):
        if not texts or not labels:
            return
        embeddings = self.embedder.encode(texts)
        self.model.fit(embeddings, labels)
        self.save_model()

    def predict(self, log_text: str, threshold: float = 0.7) -> Tuple[str, float]:
        if not hasattr(self.model, "classes_"): # Not fitted
            return None, 0.0
        
        embedding = self.get_embedding(log_text).reshape(1, -1)
        probs = self.model.predict_proba(embedding)[0]
        max_prob = np.max(probs)
        prediction = self.model.classes_[np.argmax(probs)]
        
        if max_prob >= threshold:
            return prediction, max_prob
        return None, max_prob

    def cluster_logs(self, logs: List[str]) -> Dict[int, List[str]]:
        if not logs:
            return {}
        
        embeddings = self.embedder.encode(logs)
        clustering = DBSCAN(eps=0.5, min_samples=2, metric='cosine').fit(embeddings)
        labels = clustering.labels_
        
        clusters = {}
        for log, label in zip(logs, labels):
            if label == -1:
                continue
            if int(label) not in clusters:
                clusters[int(label)] = []
            clusters[int(label)].append(log)
            
        return clusters
