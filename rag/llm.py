from config import (
    USE_LOCAL_LLM,
    LOCAL_MODEL_PATH,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)

SYSTEM_PROMPT = (
    "Ты — ассистент по документам. Отвечай только по предоставленному контексту. "
    "Если ответа в контексте нет — честно скажи об этом. В конце перечисли источники "
    "в формате [файл#id]."
)

_local_llm = None
_openai_client = None

def _get_local_llm():
    global _local_llm
    if _local_llm is None:
        from llama_cpp import Llama
        _local_llm = Llama(
            model_path=LOCAL_MODEL_PATH,
            n_ctx=8192,
            n_threads=8,
            verbose=False,
        )
    return _local_llm

def _get_openai_client():
    global _openai_client
    if _openai_client is None:
        from openai import OpenAI
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY не задан в переменных окружения.")
        _openai_client = OpenAI(api_key=OPENAI_API_KEY)
    return _openai_client

def _build_prompt(question: str, hits: list[tuple[float, dict]]) -> str:
    context = "\n\n---\n\n".join(
        f"[{m['source']}#{m['chunk_id']}]\n{m['text']}" for _, m in hits
    )
    return f"Контекст из документов:\n\n{context}\n\nВопрос: {question}"

def generate_answer(question: str, hits: list[tuple[float, dict]]) -> str:
    prompt = _build_prompt(question, hits)

    if USE_LOCAL_LLM:
        llm = _get_local_llm()
        out = llm(prompt, max_tokens=512, temperature=0.2, stop=["</s>"])
        return out["choices"][0]["text"].strip()

    client = _get_openai_client()
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()
