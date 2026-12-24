from pypdf import PdfReader


def extract_pages(pdf_path: str) -> list[dict]:
    """回傳每頁文字：[{"page": 1, "text": "..."}]"""
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append({"page": i, "text": text.strip()})
    return pages


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """把長文字切成小段，每段約 chunk_size 字，前後重疊 overlap 字避免切斷句子。"""
    text = " ".join(text.split())
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def load_pdf_chunks(pdf_path: str) -> list[dict]:
    """讀 PDF 並切段，每段保留頁碼（之後回答附出處要用）。"""
    result = []
    for page in extract_pages(pdf_path):
        for chunk in chunk_text(page["text"]):
            result.append({"page": page["page"], "text": chunk})
    return result