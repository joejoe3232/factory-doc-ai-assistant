from sentence_transformers import SentenceTransformer

# 多語言小模型，支援中文，第一次執行會自動下載（約 120MB）
_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def embed_texts(texts: list[str]) -> list[list[float]]:
    """把多段文字轉成向量，回傳 list of list（每段一個向量）。"""
    vectors = _model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    """把一句查詢轉成向量。"""
    return embed_texts([text])[0]