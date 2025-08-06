import uuid
from typing import Dict, List
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, Filter, FieldCondition, MatchValue
from app.utils.llm_gateway import generate_summary
from app.db.supabase_db import supabase

# === CONFIG ===
QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "user_content"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
EMBEDDING_SIZE = 384  # correct dimension for all-MiniLM-L6-v2

class QdrantIndexer:
    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        self.client = QdrantClient(url=QDRANT_URL)
        self._ensure_collection()

    def _ensure_collection(self):
        if not self.client.collection_exists(collection_name=COLLECTION_NAME):
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=EMBEDDING_SIZE, distance=Distance.COSINE),
            )

    def _embed(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(texts, convert_to_numpy=True).astype("float32").tolist()

    def index_content(self, crawled_data: Dict[str, str], user_id: int,source_type:str) -> int:
        if not crawled_data:
            return 0

        existing_response = supabase.table("web_pages").select("url").eq("user_id", user_id).execute()
        existing_urls = {row["url"] for row in existing_response.data} if existing_response.data else set()

        new_data = {url: text for url, text in crawled_data.items() if url not in existing_urls}
        if not new_data:
            return 0

        embeddings_input = []
        metadata_list = []

        for url, text in new_data.items():
            try:
                summary = generate_summary("Summarize the following text", text)
            except Exception as e:
                print(f"Summary generation failed for {url}: {e}")
                summary = text + "..." if len(text) > 200 else text

            combined_text = summary + " " + text
            embeddings_input.append(combined_text)

            metadata = {
                "user_id": str(user_id),
                "source": url,
                "source_type":source_type,
                "summary": summary,
                "text_snippet": text,
                "embedding_version": "v1"
            }
            metadata_list.append(metadata)

        vectors = self._embed(embeddings_input)

        points = []
        for payload, vector in zip(metadata_list, vectors):
            points.append({
                "id": str(uuid.uuid4()),  # still required by Qdrant, now auto-generated
                "vector": vector,
                "payload": payload,
            })

        self.client.upsert(collection_name=COLLECTION_NAME, points=points)

        url_records = [{"user_id": user_id, "url": url} for url in new_data.keys()]
        supabase.table("web_pages").insert(url_records).execute()

        return len(new_data)

    def search(self, query: str, user_id: int, k: int = 3) -> List[Dict]:
        query_vec = self._embed([query])[0]

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=str(user_id))
                )
            ]
        )

        results = self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vec,
            query_filter=query_filter,
            limit=k,
        )

        formatted = []
        for res in results:
            payload = res.payload or {}
            formatted.append({
                "score": res.score,
                "url": payload.get("url"),
                "summary": payload.get("summary"),
                "text_snippet": payload.get("text_snippet"),
                "embedding_version": payload.get("embedding_version"),
            })
        return formatted
