import os
from app.config import BASE_DIR

# The embedding model is cached locally; avoid Hub checks during application startup.
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.utils import embedding_functions
from huggingface_hub import snapshot_download

KB_DIR = BASE_DIR / "data" / "kb"
CHROMA_DIR = BASE_DIR / "data" / "chroma"
MODEL_PATH = snapshot_download(
    "BAAI/bge-small-zh-v1.5",
    local_files_only=True,
)

_collection = None

# _embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
#     model_name=MODEL_PATH,
#     # device="gpu"
# )
_embedding_fn = None

def get_embeeding_fn():
    global _embedding_fn
    if _embedding_fn is not None:
        return _embedding_fn
    _embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=MODEL_PATH,
    # device="gpu"
    )
    return _embedding_fn

def get_collection()-> Collection:
    global _collection
    if _collection is not None:
        return _collection
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    col = client.get_or_create_collection(name="lab_kb",embedding_function=get_embeeding_fn())
    if col.count() == 0:
        ids = []
        docs = []
        metas = []
        for md_file in sorted(KB_DIR.glob("*.md")):
            text = md_file.read_text(encoding="utf-8").strip()
            if not text:
                continue
            docs.append(text)
            ids.append(md_file.stem)
            metas.append({"source": md_file.name})

        if docs:
            col.add(
                documents=docs,
                metadatas=metas,
                ids=ids
            )

    _collection = col
    return col


def warmup():
    col = get_collection()
    if col.count()>0:
        col.query(query_texts=["预热"],n_results=1)


def search(query: str):
    col = get_collection()
    if col.count() == 0:
        return []
    results = col.query(
        query_texts=[query],
        n_results=col.count()
    )
    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    distances = (results.get("distances") or [[]])[0]

    score_parts = []
    for doc,meta,distance in zip(docs,metas,distances):
        score = 1 / (1 + distance)
        if score < 0.5:
            continue
        name = meta.get("source") or ""
        score_parts.append({"score": score, "content":f"[{name}]\n{doc}"})

    score_parts.sort(key=lambda x: x["score"], reverse=True)
    final_parts = [part["content"] for part in score_parts[:2]]
    return "\n\n".join(final_parts)
            