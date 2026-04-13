import qdrant_client
from app.core.config import settings

qdrant_client = qdrant_client.QdrantClient(
    host=settings.QDRANT_HOST,
    port=settings.QDRANT_PORT,
)


def get_vector_params(dimension: int = 512):
    return {
        "name": settings.QDRANT_COLLECTION,
        "vectors": {
            "size": dimension,
            "distance": "Cosine"
        }
    }


def init_qdrant():
    collections = qdrant_client.get_collections().collections
    collection_names = [c.name for c in collections]

    if settings.QDRANT_COLLECTION not in collection_names:
        qdrant_client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config={"size": 512, "distance": "Cosine"}
        )
