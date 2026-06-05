# All configuration and credentials in one place.
# In production, load from st.secrets or environment variables.

import os
from dotenv import load_dotenv


# ==================================================
# CREDENTIALS
# ==================================================

try:
    import streamlit as st
except ImportError:
    st = None

load_dotenv()

ASTRA_TOKEN = os.getenv("ASTRA_TOKEN")
ASTRA_ENDPOINT = os.getenv("ASTRA_ENDPOINT")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# fallback to Streamlit secrets when deployed
if st:
    ASTRA_TOKEN = ASTRA_TOKEN or st.secrets.get("ASTRA_TOKEN")
    ASTRA_ENDPOINT = ASTRA_ENDPOINT or st.secrets.get("ASTRA_ENDPOINT")
    GEMINI_API_KEY = GEMINI_API_KEY or st.secrets.get("GEMINI_API_KEY")

# ==================================================
# ASTRADB
# ==================================================

COLLECTION_NAME = "gitlab_docs"

# ==================================================
# RETRIEVAL
# ==================================================

TOP_K           = 5       # number of chunks to retrieve
EMBED_MODEL     = "BAAI/bge-base-en-v1.5"

# ==================================================
# GENERATION
# ==================================================

GEMINI_MODEL       = "gemini-2.5-flash-lite"
TEMPERATURE        = 0.2
MAX_OUTPUT_TOKENS  = 1024
RETRIES            = 5
RETRY_WAIT_BASE    = 20   # seconds - multiplied by attempt number

# ==================================================
# GUARDRAILS
# ==================================================

MIN_QUERY_WORDS         = 3      # reject queries shorter than this
RETRIEVAL_MIN_SCORE     = 0.05   # minimum keyword overlap to consider relevant

BLOCKED_TOPICS = [
    "violence", "hack", "exploit", "weapon",
    "drug", "illegal", "password", "credentials", "bypass",
]

GITLAB_TOPICS = [
    "gitlab", "handbook", "merge request", "issue", "pipeline",
    "ci/cd", "devops", "remote work", "all-remote", "values",
    "engineering", "product", "career", "hiring", "onboarding",
    "culture", "team", "manager", "review", "deploy", "release",
    "security", "compliance", "okr", "kpi", "iteration", "milestone",
    "epic", "sprint", "agile", "contribution", "open source", "git",
    "repository", "branch", "commit", "code review", "direction",
    "compensation", "benefits", "promotion", "performance", "feedback",
    "interview", "job", "role", "department", "policy", "process",
]