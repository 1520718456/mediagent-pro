import requests
from app.config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL

def maybe_rewrite_note(draft, payload):
    if not (LLM_BASE_URL and LLM_API_KEY and LLM_MODEL):
        return draft
    system = ("你是临床文书语言整理助手。只可润色输入事实，不得新增病史、诊断、体征、检查、药物或医嘱。"
              "缺失项必须保留为未提供、需医生补充/核实。输出中文结构化草稿。")
    try:
        r = requests.post(LLM_BASE_URL + "/chat/completions",
            headers={"Authorization":"Bearer "+LLM_API_KEY},
            json={"model":LLM_MODEL,"temperature":0.1,"messages":[
                {"role":"system","content":system},
                {"role":"user","content":"原始字段："+str(payload)+"\\n模板草稿："+draft}]}, timeout=60)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return draft
