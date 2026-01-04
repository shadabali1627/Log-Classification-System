from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import uvicorn
from classify import LogClassifier

app = FastAPI(title="Hybrid Log Classification System")

# Initialize Classifier
classifier = LogClassifier()

# Helper: Pre-train/Load dummy model if empty (for demo persistence)
dummy_logs = [
    "User login successful",
    "Payment processed successfully",
    "Data export completed",
    "User logout",
    "Payment declined",
    "Export failed"
]
dummy_labels = [
    "Auth Success",
    "Payment",
    "Export",
    "Auth Success",
    "Payment",
    "Export"
]
classifier.load_initial_model(dummy_logs, dummy_labels)


class LogIngestRequest(BaseModel):
    log: str

class ClusterAnalysisResponse(BaseModel):
    cluster_id: int
    size: int
    representative_log: str
    analysis: Dict[str, str]

@app.post("/ingest")
async def ingest_log(request: LogIngestRequest):
    if not request.log:
        raise HTTPException(status_code=400, detail="Log content cannot be empty")
    
    result = classifier.classify_log(request.log)
    return result

@app.get("/dashboard-stats")
async def get_stats():
    return classifier.get_stats()

@app.post("/analyze-clusters", response_model=List[ClusterAnalysisResponse])
async def analyze_clusters():
    results = await classifier.analyze_clusters()
    return results

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
