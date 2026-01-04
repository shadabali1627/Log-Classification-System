# 🛡️ Hybrid Log Classification System

An intelligent, 4-tier system designed to automate the categorization of system logs. It combines the speed of Regex, the semantic understanding of BERT/Machine Learning, the discovery capabilities of Clustering, and the reasoning power of Large Language Models (Gemini).

## 🚀 Key Features

The system processes every log through a **4-Tier Pipeline**:

1.  **Tier 1: Regex (Rule-Based)**
    *   **Goal:** Instant checking for known, critical errors.
    *   **Tech:** Python `re` module with patterns defined in `resources/regex_patterns.json`.
    *   **Speed:** < 1ms.

2.  **Tier 2: Machine Learning (BERT + Logistic Regression)**
    *   **Goal:** Classify logs that represent known issues but vary in wording.
    *   **Tech:** `SentenceTransformer` (all-MiniLM-L6-v2) for embeddings + `scikit-learn` Logistic Regression.
    *   **Outcome:** Assigns a category if confidence > 90%.

3.  **Tier 3: Clustering (DBSCAN)**
    *   **Goal:** Group unknown/new errors together.
    *   **Tech:** DBSCAN (Density-Based Spatial Clustering of Applications with Noise).
    *   **Outcome:** Identifies "Cluster 0", "Cluster 1" etc. from the pool of unclassified logs.

4.  **Tier 4: Generative AI (Gemini 2.5 Flash)**
    *   **Goal:** Explain the unknown clusters.
    *   **Tech:** Google Gemini API (`google-genai` SDK).
    *   **Outcome:** Analyzes a representative log from each cluster to generate a human-readable **Category** and **Suggested Resolution**.

---

## 📂 Project Structure

```
Log Classification/
├── classify.py          # Main orchestrator logic (The "Brain")
├── dashboard.py         # Streamlit Frontend (The UI)
├── server.py            # FastAPI Backend (The API)
├── processor_regex.py   # Tier 1 Logic
├── processor_bert.py    # Tier 2 & 3 Logic (Embeddings/ML)
├── processor_llm.py     # Tier 4 Logic (Gemini Client)
├── resources/
│   └── regex_patterns.json  # Configurable regex rules
├── models/
│   └── logistic_model.pkl   # Saved ML model (auto-generated)
├── training/            # Training scripts and datasets
└── requirements.txt     # Python dependencies
```

---

## 🛠️ Setup & Installation

### Prerequisites
*   Python 3.8+
*   A Google Gemini API Key ([Get one here](https://aistudio.google.com/app/apikey))

### 1. Clone & Install Dependencies
```bash
git clone <repository-url>
cd "Log Classification"
python -m venv venv
# Windows:
.\venv\Scripts\Activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the root directory and add your API key:
```ini
GEMINI_API_KEY=AIzaSy...YourKeyHere
```

---

## ▶️ Usage

### 1. Start the Backend API
This runs the FastAPI server which handles the logic and ML processing.
```powershell
uvicorn server:app --reload
```
*   API Docs will be available at: `http://127.0.0.1:8000/docs`

### 2. Start the Frontend Dashboard
Open a new terminal (keep the backend running) and launch Streamlit:
```powershell
streamlit run dashboard.py
```
*   The dashboard will open automatically in your browser (usually `http://localhost:8501`).

---

## 📊 How to Use the Dashboard

1.  **Ingest Logs**:
    *   Go to the sidebar.
    *   Upload a `.txt` or `.log` file (or use the provided `random_logs.txt` for testing).
    *   Click **Process Logs**.
2.  **View Stats**:
    *   The "Dashboard Stats" tab will show a breakdown of all logs by category (e.g., "Database Error", "Auth Success").
    *   These include results from Tier 1 (Regex) and Tier 2 (ML).
3.  **Analyze Unknowns (Discovery)**:
    *   Go to the "Discovery (Clusters)" tab.
    *   This shows logs that the system *didn't* recognize.
    *   Click **Run Cluster Analysis**.
    *   The system will group them and use **Gemini** to tell you exactly what they are and how to fix them.
