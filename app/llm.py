from app.config import settings

def generate(system: str, prompt: str):
    if not (settings.llm_api_key and settings.llm_model):
        return None
    try:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(model=settings.llm_model, api_key=settings.llm_api_key,
                           base_url=settings.llm_base_url or None, temperature=0.1)
        return str(model.invoke([("system",system),("human",prompt)]).content)
    except Exception:
        return None
