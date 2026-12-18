from typing import TypedDict
from langgraph.graph import StateGraph, END
from app.analyzer import analyze_logs
from app.rag import retrieve
from app.llm import generate

class State(TypedDict, total=False):
    logs:str; service:str; environment:str; analysis:dict
    documents:list; diagnosis:str; remediation:str; status:str; llm_used:bool

def analyze_node(s): return {"analysis":analyze_logs(s["logs"])}
def retrieve_node(s):
    return {"documents":retrieve(f"{s['service']} {s['analysis']['category_label']} {s['logs'][:1000]}")}

def diagnosis_node(s):
    a=s["analysis"]; context="\n\n".join(d["content"] for d in s.get("documents",[]))
    prompt=f"Service={s['service']}\nEnvironnement={s['environment']}\nAnalyse={a}\nLogs={s['logs'][:6000]}\nDocumentation={context}"
    answer=generate("You are an SRE engineer. Diagnose in English, distinguish facts from hypotheses, and do not invent information.",prompt)
    if answer: return {"diagnosis":answer,"llm_used":True}
    signals=", ".join(a["signals"][0]["evidence"]) or "no recognized signal"
    return {"diagnosis":f"Category: {a['category_label']}. Signals: {signals}. Estimated severity: {a['severity']}. Review events, metrics, and recent changes before taking action.","llm_used":False}

def resolution_node(s):
    a=s["analysis"]; context="\n".join(d["content"] for d in s.get("documents",[]))
    answer=generate("You are an SRE engineer. Propose an ordered, reversible, and cautious remediation plan in English. Do not execute commands.",f"Diagnostic={s['diagnosis']}\nDocumentation={context}\nLogs={s['logs'][:4000]}")
    plans={
    "database":"1. Check database availability, DNS, and connectivity.\n2. Review active connections and connection-pool limits.\n3. Verify credentials and network rules.\n4. Obtain approval before changing settings or restarting services.",
    "memory":"1. Review memory metrics and container limits.\n2. Check for memory leaks or regressions.\n3. Compare memory usage with available capacity.\n4. Obtain approval before changing resource limits.",
    "network":"1. Check DNS, routing, proxy, and firewall rules.\n2. Review latency and timeout settings.\n3. Test connectivity from the service environment.\n4. Apply an approved fix and monitor the service.",
    "disk":"1. Identify volumes that are running out of space.\n2. Review log rotation and retention policies.\n3. Do not delete data without a backup and approval.\n4. Follow the approved storage-management procedure.",
    "deployment":"1. Review container events and logs.\n2. Verify the image, environment variables, and secrets.\n3. Compare with the last known stable version.\n4. Obtain approval before performing a rollback.",
    "authentication":"1. Check token expiration.\n2. Review roles and permissions.\n3. Verify recent secret changes.\n4. Rotate credentials through the approved secrets manager."
    }
    return {"remediation":answer or plans.get(a["category"],"1. Correlate logs, metrics, and events.\n2. Identify recent changes.\n3. Reproduce the issue in a test environment.\n4. Obtain approval for a reversible fix."),"status":"pending_approval"}

g=StateGraph(State)
for name,fn in [("log_analyzer",analyze_node),("rag_retriever",retrieve_node),("diagnose_step",diagnosis_node),("resolution_step",resolution_node)]: g.add_node(name,fn)
g.set_entry_point("log_analyzer")
g.add_edge("log_analyzer","rag_retriever"); g.add_edge("rag_retriever","diagnose_step"); g.add_edge("diagnose_step","resolution_step"); g.add_edge("resolution_step",END)
workflow=g.compile()

def run_workflow(logs,service,environment):
    return workflow.invoke({"logs":logs,"service":service,"environment":environment})
