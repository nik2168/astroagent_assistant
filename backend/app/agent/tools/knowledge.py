import json
import re
from pathlib import Path

from langchain_core.tools import tool

NOTES_DIR = Path(__file__).resolve().parents[3] / "data" / "astrology_notes"

_chunks: list[dict] | None = None


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


def _load_chunks() -> list[dict]:
    global _chunks
    if _chunks is not None:
        return _chunks
    _chunks = []
    if not NOTES_DIR.exists():
        return _chunks
    for path in sorted(NOTES_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ").title()
        _chunks.append({"id": path.stem, "title": title, "content": content.strip()})
    return _chunks


def knowledge_lookup_impl(query: str, top_k: int = 3) -> dict:
    if not query.strip():
        return {"error": "Query is required."}
    chunks = _load_chunks()
    if not chunks:
        return {"error": "Knowledge base not available.", "results": []}

    q_tokens = _tokenize(query)
    scored = []
    for chunk in chunks:
        text = f"{chunk['title']} {chunk['content']}"
        c_tokens = _tokenize(text)
        overlap = len(q_tokens & c_tokens)
        if overlap > 0:
            scored.append((overlap, chunk))
    scored.sort(key=lambda x: -x[0])
    results = [
        {"id": c["id"], "title": c["title"], "excerpt": c["content"][:500]}
        for _, c in scored[:top_k]
    ]
    if not results:
        results = [{"id": c["id"], "title": c["title"], "excerpt": c["content"][:500]} for c in chunks[:top_k]]
    return {"query": query, "results": results}


@tool
def knowledge_lookup(query: str) -> str:
    """Search curated astrology reference notes for interpretive guidance."""
    return json.dumps(knowledge_lookup_impl(query))
