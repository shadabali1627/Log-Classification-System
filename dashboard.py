import streamlit as st
import httpx
import pandas as pd
import json
import time

# Configuration
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Hybrid Log System", layout="wide")
st.title("🛡️ Hybrid Log Classification System")

# Initialize Session State
if "stats" not in st.session_state:
    st.session_state.stats = {}
if "clusters" not in st.session_state:
    st.session_state.clusters = []
if "processing" not in st.session_state:
    st.session_state.processing = False

# Helper for robust requests
def make_request(method, endpoint, **kwargs):
    try:
        url = f"{API_URL}{endpoint}"
        # Bypass system proxies (common cause of localhost connection failures)
        with httpx.Client(trust_env=False) as client:
            if method == "GET":
                response = client.get(url, **kwargs)
            else:
                response = client.post(url, **kwargs)
        return response
    except httpx.ConnectError:
        st.error(f"❌ Connection refused to {url}. Is the backend running?")
        return None
    except Exception as e:
        st.error(f"❌ API Error: {e}")
        return None

# Sidebar - Ingest
st.sidebar.header("Log Ingestion")
uploaded_file = st.sidebar.file_uploader("Upload Log File (txt/log)", type=["txt", "log"])

if uploaded_file is not None:
    if st.sidebar.button("Process Logs"):
        logs = uploaded_file.getvalue().decode("utf-8").splitlines()
        progress_bar = st.sidebar.progress(0)
        
        count = 0
        with st.spinner(f"Ingesting {len(logs)} logs..."):
            for i, line in enumerate(logs):
                if line.strip():
                    res = make_request("POST", "/ingest", json={"log": line.strip()})
                    if not res:
                        break # Stop if connection fails
                progress_bar.progress((i + 1) / len(logs))
                count += 1
        st.sidebar.success(f"Successfully processed {count} logs!")
        # Clear cached stats to force refresh
        st.session_state.stats = {} 

# Main Dashboard
tab1, tab2 = st.tabs(["📊 Dashboard Stats", "🔍 Discovery (Clusters)"])

with tab1:
    col1, col2 = st.columns([8, 2])
    with col1:
        st.header("Classification Distribution")
    with col2:
        if st.button("🔄 Refresh Stats"):
            st.session_state.stats = {} # Force fetch

    # Fetch stats if empty or requested
    if not st.session_state.stats:
        response = make_request("GET", "/dashboard-stats")
        if response and response.status_code == 200:
            st.session_state.stats = response.json()

    # Display Stats
    if st.session_state.stats:
        df = pd.DataFrame(list(st.session_state.stats.items()), columns=["Category", "Count"])
        st.bar_chart(df.set_index("Category"))
        st.table(df)
    else:
        st.info("No logs classified yet or waiting for refresh.")

with tab2:
    st.header("Cluster Analysis (Tier 3 & 4)")
    st.markdown("Groups of unknown logs analyzed by **DBSCAN** and interpreted by **Gemini**.")
    
    if st.button("Run Cluster Analysis"):
        with st.spinner("Running DBSCAN and querying Gemini... (This make take a moment)"):
            response = make_request("POST", "/analyze-clusters", timeout=60.0)
            if response and response.status_code == 200:
                st.session_state.clusters = response.json()
            elif response:
                st.error(f"Analysis failed: {response.text}")

    # Display Clusters from Session State
    if st.session_state.clusters:
        for cluster in st.session_state.clusters:
            category = cluster['analysis'].get('category', 'Unknown')
            with st.expander(f"Cluster {cluster['cluster_id']} - {category} ({cluster['size']} logs)"):
                st.markdown(f"**Representative Log:** `{cluster['representative_log']}`")
                resolution = cluster['analysis'].get('resolution', 'No resolution provided')
                st.info(f"💡 **Resolution:** {resolution}")
    else:
        st.info("No clusters found or analysis not run yet.")

