import hashlib
import chromadb
from app.config import settings

_client = None
_collection = None

def collection():
    global _client, _collection
    if _collection is None:
        settings.chroma_path.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(settings.chroma_path))
        _collection = _client.get_or_create_collection("devops_knowledge")
    return _collection

def chunks(text, size=850, overlap=120):
    out=[]; start=0
    while start < len(text):
        end=min(start+size,len(text))
        if end < len(text):
            cut=text.rfind("\n",start,end)
            if cut > start+size//2: end=cut
        part=text[start:end].strip()
        if part: out.append(part)
        if end >= len(text): break
        start=max(end-overlap,start+1)
    return out

def reindex():
    global _collection
    base=settings.knowledge_path
    base.mkdir(parents=True,exist_ok=True)
    docs=[]; ids=[]; metas=[]
    paths=list(base.rglob("*.md"))+list(base.rglob("*.txt"))
    for path in paths:
        for i,part in enumerate(chunks(path.read_text(encoding="utf-8",errors="ignore"))):
            docs.append(part)
            ids.append(hashlib.sha1(f"{path}:{i}:{part}".encode()).hexdigest())
            metas.append({"source":str(path.relative_to(base)),"chunk":i})
    c=collection()
    c.delete(where={}) if c.count() else None
    if docs: c.add(documents=docs,ids=ids,metadatas=metas)
    return {"documents_indexed":len(docs),"files_scanned":len(paths)}

def retrieve(query, top_k=None):
    c=collection()
    if not c.count(): return []
    r=c.query(query_texts=[query],n_results=min(top_k or settings.rag_top_k,c.count()))
    return [{"content":d,"source":m.get("source","?"),"score":round(1-float(dist),3)}
            for d,m,dist in zip(r["documents"][0],r["metadatas"][0],r["distances"][0])]
