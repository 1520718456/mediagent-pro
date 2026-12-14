import re
from urllib.parse import urlparse
from datetime import datetime,timezone
import requests
from app.config import BING_SEARCH_ENDPOINT,BING_SEARCH_API_KEY
from app.db import get_policy_docs
from app.policy_sources import load_sources,allowed_domains

def terms(s):
    return set(re.findall(r"[\\u4e00-\\u9fff]{2,}|[a-zA-Z]{3,}",s.lower()))

def official(url):
    try:
        host=(urlparse(url).hostname or "").lower()
        return any(host==d or host.endswith("."+d) for d in allowed_domains())
    except Exception:
        return False

def local_search(query,region,category,top_k):
    ts=terms(query+" "+category); hits=[]
    for d in get_policy_docs():
        if region not in ("全国","全国及地方") and region not in d["region"] and d["region"]!="国家级":
            continue
        hay=(d["title"]+" "+d["content"]).lower()
        score=sum(1 for t in ts if t in hay)
        if score:
            hits.append({"title":d["title"],"url":d["source_url"] or "","region":d["region"],
              "published_date":d["published_date"],"effective_date":d["effective_date"],
              "snippet":d["content"][:1400],"source_type":"本地导入文档","score":score,
              "retrieved_at":datetime.now(timezone.utc).isoformat()})
    return sorted(hits,key=lambda x:x["score"],reverse=True)[:top_k]

def live_search(query,region,top_k):
    if not (BING_SEARCH_ENDPOINT and BING_SEARCH_API_KEY):
        return [],"未配置实时搜索服务；当前仅检索本地导入政策文档。"
    domain_clause=" OR ".join("site:"+d for d in sorted(allowed_domains()))
    try:
        r=requests.get(BING_SEARCH_ENDPOINT,headers={"Ocp-Apim-Subscription-Key":BING_SEARCH_API_KEY},
          params={"q":f"{query} {region} ({domain_clause})","count":min(top_k,20),"mkt":"zh-CN"},
          timeout=25); r.raise_for_status()
        out=[]
        for x in r.json().get("webPages",{}).get("value",[]):
            if official(x.get("url","")):
                out.append({"title":x.get("name","官方政策页面"),"url":x["url"],"region":region,
                  "published_date":None,"effective_date":None,"snippet":x.get("snippet",""),
                  "source_type":"官方域名网页搜索结果","score":None,
                  "retrieved_at":datetime.now(timezone.utc).isoformat(),
                  "date_note":"搜索摘要不能证明政策生效状态，请打开原文核实。"})
            if len(out)>=top_k: break
        return out,None
    except Exception as e:
        return [],"实时搜索暂不可用："+type(e).__name__

def search_policies(query,region,category,top_k):
    live,warning=live_search(query,region,top_k)
    local=local_search(query,region,category,top_k)
    merged=[]; seen=set()
    for x in live+local:
        k=x.get("url") or x["title"]
        if k not in seen: seen.add(k); merged.append(x)
    return {"query":query,"region":region,"category":category,"results":merged[:top_k],
      "live_search_configured":bool(BING_SEARCH_ENDPOINT and BING_SEARCH_API_KEY),
      "warning":warning or "检索命中不等于报销结论。需核对参保地、险种、医疗机构级别、限定支付范围及文件有效期。",
      "official_source_registry":load_sources()}
