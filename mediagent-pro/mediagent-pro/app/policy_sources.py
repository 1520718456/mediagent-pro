import json
from app.config import POLICY_SOURCES_FILE

def load_sources():
    return json.loads(POLICY_SOURCES_FILE.read_text(encoding="utf-8")) if POLICY_SOURCES_FILE.exists() else []

def allowed_domains():
    return {d for s in load_sources() for d in s.get("domains",[])}
