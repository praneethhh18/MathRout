from typing import Dict, Any, List
import os
from qdrant_client import QdrantClient
from qdrant_client.http import models
from langchain.embeddings.openai import OpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

class KnowledgeBase:
    """Knowledge base for storing and retrieving mathematical content."""
    
    def __init__(self, collection_name: str = "math_knowledge_base"):
        # Initialize Qdrant client
        self.client = QdrantClient(
            url=os.getenv("QDRANT_URL", "localhost"),
            port=int(os.getenv("QDRANT_PORT", 6333))
        )
        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddings()
        self._create_collection_if_not_exists()
        
        # Add some initial data if collection is empty
        if self._is_collection_empty():
            self._add_initial_data()
    
    def _create_collection_if_not_exists(self):
        """Create collection if it doesn't exist."""
        collections = self.client.get_collections().collections
        collection_names = [collection.name for collection in collections]
        
        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE)
            )
    
    def _is_collection_empty(self):
        """Check if collection is empty."""
        try:
            info = self.client.get_collection(collection_name=self.collection_name)
            return info.points_count == 0
        except:
            return True
    
    def _add_initial_data(self):
        """Add initial math knowledge to the database."""
        initial_data = [
            {
                "text": "To solve a quadratic equation using the quadratic formula, follow these steps: 1) Ensure the equation is in the form ax² + bx + c = 0. 2) Identify the values of a, b, and c. 3) Substitute these values into the quadratic formula: x = (-b ± √(b² - 4ac)) / 2a. 4) Calculate the discriminant b² - 4ac. 5) If the discriminant is positive, there are two real solutions. If it's zero, there's one real solution. If it's negative, there are two complex solutions. 6) Calculate the solutions by completing the formula.",
                "topic": "Algebra",
                "question": "How do I solve a quadratic equation using the quadratic formula?"
            },
            {
                "text": "To find the derivative of x³ + 2x² - 5x + 3, use the power rule and linearity of differentiation. The power rule states that the derivative of x^n is nx^(n-1). So, d/dx(x³) = 3x², d/dx(2x²) = 4x, d/dx(-5x) = -5, and d/dx(3) = 0. Therefore, the derivative is 3x² + 4x - 5.",
                "topic": "Calculus",
                "question": "What is the derivative of x^3 + 2x^2 - 5x + 3?"
            },
            {
                "text": "In a right triangle, the Pythagorean theorem states that the square of the length of the hypotenuse equals the sum of the squares of the lengths of the other two sides. If one leg is 3 units and the other is 4 units, then the hypotenuse c is found by c² = 3² + 4² = 9 + 16 = 25, so c = 5 units.",
                "topic": "Geometry",
                "question": "In a right triangle, if one leg is 3 units and the other is 4 units, what is the length of the hypotenuse?"
            }
        ]
        
        for item in initial_data:
            # Embed the text
            embedding = self.embeddings.embed_query(item["text"])
            
            # Add to collection
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=hash(item["text"]) % (2**63),
                        vector=embedding,
                        payload=item
                    )
                ]
            )
    
    def search(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Search the knowledge base for relevant content."""
        query_embedding = self.embeddings.embed_query(query)
        
        search_results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=limit
        )
        
        results = []
        for result in search_results:
            results.append({
                "text": result.payload["text"],
                "topic": result.payload.get("topic", ""),
                "score": result.score
            })
        
        return results
    
    def get_sample_questions(self) -> List[Dict[str, Any]]:
        """Get sample questions from the knowledge base."""
        return [
            {
                "question": "How do I solve a quadratic equation using the quadratic formula?",
                "topic": "Algebra"
            },
            {
                "question": "What is the derivative of x^3 + 2x^2 - 5x + 3?",
                "topic": "Calculus"
            },
            {
                "question": "In a right triangle, if one leg is 3 units and the other is 4 units, what is the length of the hypotenuse?",
                "topic": "Geometry"
            }
        ]