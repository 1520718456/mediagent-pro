import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
APP_NAME = os.getenv("APP_NAME", "MediAgent Pro")
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/mediagent.db")
POLICY_DIR = Path(os.getenv("POLICY_DIR", "data/policies"))
POLICY_SOURCES_FILE = Path(os.getenv("POLICY_SOURCES_FILE", "data/policy_sources.json"))
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").rstrip("/")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
BING_SEARCH_ENDPOINT = os.getenv("BING_SEARCH_ENDPOINT", "")
BING_SEARCH_API_KEY = os.getenv("BING_SEARCH_API_KEY", "")
