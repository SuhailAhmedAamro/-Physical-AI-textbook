"""
RAG Builder Agent for setting up and managing the vector database
"""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import os
from dotenv import load_dotenv
from .loader.load_book import BookLoader
from ..utils.embed import EmbeddingService

load_dotenv()

class RAGBuilderAgent:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
        self.qdrant_api_key = os.getenv('QDRANT_API_KEY')

        # Initialize Qdrant client
        if self.qdrant_api_key:
            self.client = QdrantClient(url=self.qdrant_url, api_key=self.qdrant_api_key)
        else:
            self.client = QdrantClient(url=self.qdrant_url)

        self.collection_name = "physical_ai_textbook"
        self.book_loader = BookLoader()

    def setup_collection(self):
        """Create or recreate the vector collection"""
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]

            if self.collection_name in collection_names:
                print(f"Collection {self.collection_name} already exists. Recreating...")
                self.client.delete_collection(self.collection_name)

            # Create new collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=384,  # Size for all-MiniLM-L6-v2
                    distance=Distance.COSINE
                )
            )

            print(f"Collection {self.collection_name} created successfully")
            return True

        except Exception as e:
            print(f"Error setting up collection: {e}")
            return False

    def load_textbook_content(self, docs_path: str = "docs"):
        """Load and index textbook content"""
        try:
            print("Loading textbook content...")

            # Load book content
            chunks = self.book_loader.load_book(docs_path)

            if not chunks:
                print("No content chunks found")
                return False

            print(f"Loaded {len(chunks)} content chunks")

            # Prepare points for Qdrant
            points = []
            for i, chunk in enumerate(chunks):
                # Generate embedding
                embedding = self.embedding_service.encode_text(chunk['content'])

                # Create point
                point = {
                    "id": i,
                    "vector": embedding,
                    "payload": {
                        "content": chunk['content'],
                        "source": chunk['source'],
                        "chunk_index": chunk['chunk_index'],
                        "total_chunks": chunk['total_chunks'],
                        "module": chunk.get('module', 'general'),
                        "section": chunk.get('section', ''),
                        "title": chunk.get('title', ''),
                        "metadata": chunk.get('metadata', {})
                    }
                }
                points.append(point)

            # Upload to Qdrant in batches
            batch_size = 100
            for i in range(0, len(points), batch_size):
                batch = points[i:i + batch_size]
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=batch
                )
                print(f"Uploaded batch {i//batch_size + 1}/{(len(points) + batch_size - 1)//batch_size}")

            print(f"Successfully indexed {len(points)} content chunks")
            return True

        except Exception as e:
            print(f"Error loading textbook content: {e}")
            return False

    def search_similar(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar content in the vector database"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.encode_query(query)

            # Search in Qdrant
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit
            )

            # Format results
            results = []
            for hit in search_result:
                result = {
                    "content": hit.payload["content"],
                    "source": hit.payload["source"],
                    "score": hit.score,
                    "metadata": {
                        "chunk_index": hit.payload.get("chunk_index"),
                        "total_chunks": hit.payload.get("total_chunks"),
                        "module": hit.payload.get("module"),
                        "section": hit.payload.get("section"),
                        "title": hit.payload.get("title")
                    }
                }
                results.append(result)

            return results

        except Exception as e:
            print(f"Error searching: {e}")
            return []

    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": info.config.name,
                "vectors_count": info.vectors_count,
                "status": "ready" if info.status == "green" else "error"
            }
        except Exception as e:
            print(f"Error getting collection info: {e}")
            return {"error": str(e)}

    def rebuild_index(self, docs_path: str = "docs") -> bool:
        """Rebuild the entire index"""
        print("Rebuilding index...")

        # Setup collection
        if not self.setup_collection():
            return False

        # Load content
        if not self.load_textbook_content(docs_path):
            return False

        print("Index rebuilt successfully")
        return True

    def add_content_chunk(self, content: str, metadata: Dict[str, Any]) -> bool:
        """Add a single content chunk to the index"""
        try:
            # Generate embedding
            embedding = self.embedding_service.encode_text(content)

            # Get next ID
            collection_info = self.get_collection_info()
            next_id = collection_info.get('vectors_count', 0)

            # Create point
            point = {
                "id": next_id,
                "vector": embedding,
                "payload": {
                    "content": content,
                    "source": metadata.get('source', 'manual'),
                    "chunk_index": metadata.get('chunk_index', 0),
                    "total_chunks": metadata.get('total_chunks', 1),
                    "module": metadata.get('module', 'general'),
                    "section": metadata.get('section', ''),
                    "title": metadata.get('title', ''),
                    "metadata": metadata
                }
            }

            # Upload to Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )

            return True

        except Exception as e:
            print(f"Error adding content chunk: {e}")
            return False

    def delete_content_by_source(self, source: str) -> bool:
        """Delete all content chunks from a specific source"""
        try:
            # Delete points with matching source
            self.client.delete(
                collection_name=self.collection_name,
                points_selector={
                    "filter": {
                        "must": [
                            {
                                "key": "source",
                                "match": {"value": source}
                            }
                        ]
                    }
                }
            )

            print(f"Deleted content from source: {source}")
            return True

        except Exception as e:
            print(f"Error deleting content: {e}")
            return False
