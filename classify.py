from typing import Dict, List, Any
from processor_regex import RegexProcessor
from processor_bert import BertProcessor
from processor_llm import LLMProcessor

class LogClassifier:
    def __init__(self):
        self.regex_proc = RegexProcessor()
        self.bert_proc = BertProcessor()
        self.llm_proc = LLMProcessor()
        
        self.logs_storage = []
        self.review_pool = []

    def load_initial_model(self, texts: List[str], labels: List[str]):
        """Facade for initial training/loading."""
        self.bert_proc.train_model(texts, labels)

    def classify_log(self, log_text: str) -> Dict[str, Any]:
        # Tier 1: Regex
        regex_cat = self.regex_proc.classify(log_text)
        if regex_cat:
            result = {"log": log_text, "category": regex_cat, "source": "Tier 1 (Regex)", "confidence": 1.0}
            self.logs_storage.append(result)
            return result

        # Tier 2: ML
        ml_cat, confidence = self.bert_proc.predict(log_text)
        if ml_cat:
            result = {"log": log_text, "category": ml_cat, "source": "Tier 2 (ML)", "confidence": float(confidence)}
            self.logs_storage.append(result)
            return result

        # Tier 3: Review Pool
        result = {"log": log_text, "category": "Unclassified", "source": "Tier 3 (Review Pool)", "confidence": float(confidence)}
        self.logs_storage.append(result)
        self.review_pool.append(log_text)
        return result

    async def analyze_clusters(self) -> List[Dict]:
        if not self.review_pool:
            return []

        clusters = self.bert_proc.cluster_logs(self.review_pool)
        
        results = []
        for label, group_logs in clusters.items():
            representative_log = group_logs[0]
            llm_analysis = await self.llm_proc.analyze_cluster(representative_log, len(group_logs))
            results.append({
                "cluster_id": label,
                "size": len(group_logs),
                "representative_log": representative_log,
                "analysis": llm_analysis
            })
            
        return results

    def get_stats(self) -> Dict[str, int]:
        stats = {}
        for entry in self.logs_storage:
            cat = entry['category']
            stats[cat] = stats.get(cat, 0) + 1
        return stats
