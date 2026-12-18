import re

RULES = [
 ("database","Database connectivity",["database","sql","postgres","mysql","connection pool","deadlock"]),
 ("memory","Memory pressure",["out of memory","oom","heap","memory limit"]),
 ("deployment","Deployment failure",["deployment failed","imagepullbackoff","crashloopbackoff","build failed"]),
 ("network","Network / timeout",["timeout","connection refused","dns","network unreachable","502","503","504"]),
 ("disk","Disk capacity",["no space left","disk full","filesystem"]),
 ("authentication","Authentication / permissions",["unauthorized","forbidden","401","403","permission denied","token expired"])
]
def analyze_logs(logs: str) -> dict:
    low = logs.lower()
    found = [{"category": k, "label": label, "evidence": [x for x in terms if x in low]}
             for k,label,terms in RULES if any(x in low for x in terms)]
    if not found: found = [{"category":"unknown","label":"Unclassified incident","evidence":[]}]
    errors = [line.strip() for line in logs.splitlines()
              if re.search(r"\b(error|fatal|critical|exception|failed)\b", line, re.I)]
    severity = "critical" if any(x["category"] in ("memory","disk") for x in found) else ("high" if len(errors)>=3 else ("medium" if errors else "low"))
    return {"category":found[0]["category"],"category_label":found[0]["label"],
            "severity":severity,"signals":found,"error_lines":errors[:12],
            "log_line_count":len(logs.splitlines())}
