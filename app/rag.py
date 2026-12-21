import json
import os
from typing import Any

import numpy as np
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

load_dotenv()
EMBEDDING_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3.5-flash-lite"


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY bulunamadı. .env dosyasını kontrol et.")
    return genai.Client(api_key=api_key)


def extract_pdf_chunks(pdf_path: str, chunk_size: int = 900, overlap: int = 150) -> list[dict[str, Any]]:
    reader = PdfReader(pdf_path)
    chunks: list[dict[str, Any]] = []

    for page_idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            continue

        start = 0
        chunk_idx = 0
        while start < len(text):
            end = start + chunk_size
            piece = text[start:end].strip()
            if piece:
                chunks.append(
                    {
                        "id": f"p{page_idx}_c{chunk_idx}",
                        "page": page_idx,
                        "text": piece,
                    }
                )
                chunk_idx += 1
            if end >= len(text):
                break
            start = max(0, end - overlap)

    return chunks


def _embed_texts(client: genai.Client, texts: list[str]) -> np.ndarray:
    vectors: list[list[float]] = []
    batch_size = 32

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
        )
        for item in response.embeddings:
            vectors.append(list(item.values))

    matrix = np.array(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-10
    return matrix / norms


def build_index(chunks: list[dict[str, Any]]) -> dict[str, Any]:
    if not chunks:
        return {"chunks": [], "embeddings": np.empty((0, 0), dtype=np.float32)}

    client = _get_client()
    texts = [c["text"] for c in chunks]
    embeddings = _embed_texts(client, texts)
    return {"chunks": chunks, "embeddings": embeddings}


def retrieve_relevant_chunks(index: dict[str, Any], query: str, top_k: int = 4) -> list[dict[str, Any]]:
    chunks = index.get("chunks", [])
    embeddings = index.get("embeddings")
    if not chunks or embeddings is None or len(embeddings) == 0:
        return []

    client = _get_client()
    q_vec = _embed_texts(client, [query])[0]
    scores = embeddings @ q_vec

    top_indices = np.argsort(scores)[::-1][:top_k]
    results: list[dict[str, Any]] = []
    for idx in top_indices:
        item = dict(chunks[int(idx)])
        item["score"] = float(scores[int(idx)])
        results.append(item)
    return results


def ask_with_sources(index: dict[str, Any], question: str, top_k: int = 4) -> dict[str, Any]:
    sources = retrieve_relevant_chunks(index, question, top_k=top_k)
    if not sources:
        return {
            "answer": "Yüklenen dokümanda okunabilir metin bulunamadı.",
            "sources": [],
        }

    context_blocks = "\n\n".join(
        f"[Sayfa {s['page']}] {s['text']}" for s in sources
    )
    prompt = (
        "Sen bir çalışma asistanısın. Sadece aşağıdaki kaynak parçalara dayanarak cevap ver. "
        "Bilgi kaynaklarda yoksa uydurma, açıkça belirt. Cevabın sonunda kullandığın sayfa numaralarını listele.\n\n"
        f"KAYNAKLAR:\n{context_blocks}\n\n"
        f"SORU: {question}"
    )

    client = _get_client()
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
    )
    return {
        "answer": (response.text or "").strip(),
        "sources": sources,
    }


def generate_podcast_script(index: dict[str, Any], max_chunks: int = 8) -> str:
    chunks = index.get("chunks", [])[:max_chunks]
    if not chunks:
        return "Sesli özet oluşturmak için doküman içeriği bulunamadı."

    joined = "\n\n".join(f"[Sayfa {c['page']}] {c['text']}" for c in chunks)
    prompt = (
        "Aşağıdaki ders notlarından akıcı, doğal ve dinlemeye uygun Türkçe bir sesli özet (podcast metni) yaz. "
        "Madde işareti veya sembol kullanma; konuşma dilinde kısa, net paragraflar kur.\n\n"
        f"{joined}"
    )

    client = _get_client()
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
    )
    return (response.text or "").strip()


def generate_quiz(index: dict[str, Any], num_questions: int = 5) -> list[dict[str, Any]]:
    chunks = index.get("chunks", [])[:8]
    if not chunks:
        return []

    joined = "\n\n".join(f"[Sayfa {c['page']}] {c['text']}" for c in chunks)
    prompt = (
        f"Sadece aşağıdaki notlara dayanarak {num_questions} adet çoktan seçmeli soru üret. "
        "Çıktıyı yalnızca geçerli JSON dizisi olarak ver; şu şemaya uy: "
        '[{"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "answer": "A", "page": 1}]\n\n'
        f"{joined}"
    )

    client = _get_client()
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
    )
    raw = (response.text or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:].strip()
    return json.loads(raw)