import json
from fastapi import FastAPI,HTTPException
from app.config import APP_NAME,POLICY_DIR
from app.db import init_db,save_note,save_policy_doc,audit
from app.schemas import NoteRequest,PolicySearchRequest,PolicyImportRequest
from app.orchestrator import AgentOrchestrator

app=FastAPI(title=APP_NAME,version="2.0.0")
agents=AgentOrchestrator()

@app.on_event("startup")
def startup():
    init_db(); POLICY_DIR.mkdir(parents=True,exist_ok=True)

@app.get("/health")
def health(): return {"status":"ok","app":APP_NAME,"version":"2.0.0"}

@app.post("/api/notes/draft")
def draft_note(req:NoteRequest):
    result=agents.draft_note(req.model_dump())
    draft_id=save_note(req.note_type,json.dumps(result,ensure_ascii=False))
    audit("note_draft_created",f"id={draft_id};type={req.note_type}")
    result["draft_id"]=draft_id
    return result

@app.post("/api/policies/search")
def policy_search(req:PolicySearchRequest):
    result=agents.search_policy(req.model_dump())
    audit("policy_search",f"region={req.region};query={req.query[:180]}")
    return result

@app.post("/api/policies/import")
def import_policy(req:PolicyImportRequest):
    name=req.filename.replace("/","_").replace(chr(92),"_")
    if not name.lower().endswith((".md",".txt",".html")): raise HTTPException(400,"Only .md, .txt, .html")
    POLICY_DIR.mkdir(parents=True,exist_ok=True)
    (POLICY_DIR/name).write_text(req.content,encoding="utf-8")
    title=req.content.splitlines()[0].lstrip("# ").strip()[:300] or name
    save_policy_doc({"title":title,"filename":name,"region":req.region,"source_url":req.source_url,
      "published_date":req.published_date or None,"effective_date":req.effective_date or None,"content":req.content})
    audit("policy_imported",f"file={name};region={req.region}")
    return {"ok":True,"filename":name,"title":title,"message":"已导入本地检索库；请核实原文真实性和有效期。"}

@app.get("/api/policies/sources")
def sources():
    from app.policy_sources import load_sources
    return {"sources":load_sources()}
