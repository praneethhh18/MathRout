from typing import Dict, Any, List
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

class WebSearch:
    """Web search component using Tavily API with Model Context Protocol (MCP)."""
    
    def __init__(self):
        self.tavily_api_key = os.getenv("TAVILY_API_KEY")
        self.api_url = "https://api.tavily.com/search"
    
    def search(self, query: str, max_results: int = 3) -> Dict[str, Any]:
        """Search the web for math-related content."""
        # Enhance query with MCP
        enhanced_query = self._enhance_query_with_mcp(query)
        
        # Perform search
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": self.tavily_api_key
        }
        
        payload = {
            "query": enhanced_query,
            "search_depth": "comprehensive",
            "max_results": max_results,
            "include_domains": ["khanacademy.org", "mathsisfun.com", "mathworld.wolfram.com"],
            "include_answer": True
        }
        
        try:
            response = httpx.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            search_results = response.json()
            
            # Structure the results
            return self._structure_search_results(search_results, query)
        except httpx.HTTPError as e:
            # If API call fails, return mock results for development
            print(f"Web search error: {e}")
            return self._get_mock_results(query)
    
    def _enhance_query_with_mcp(self, query: str) -> str:
        """Enhance query with Model Context Protocol."""
        # Extract mathematical concepts
        math_concepts = self._extract_math_concepts(query)
        
        # Create MCP-enhanced query
        enhanced_query = f"{query} {' '.join(math_concepts)} mathematics education step-by-step solution"
        
        return enhanced_query
    
    def _extract_math_concepts(self, query: str) -> List[str]:
        """Extract mathematical concepts from query."""
        # This is a simplified implementation
        concepts = []
        
        if "equation" in query.lower():
            concepts.append("algebra")
        if "derivative" in query.lower() or "integral" in query.lower():
            concepts.append("calculus")
        if "triangle" in query.lower() or "circle" in query.lower():
            concepts.append("geometry")
        if "probability" in query.lower() or "statistics" in query.lower():
            concepts.append("statistics")
            
        # Default to algebra if no concepts detected
        if not concepts:
            concepts.append("mathematics")
            
        return concepts
    
    def _structure_search_results(self, search_results: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Structure search results into a consistent format."""
        try:
            return {
                "answer": search_results.get("answer", ""),
                "query": query,
                "results": search_results.get("results", []),
                "source": "web_search"
            }
        except Exception as e:
            print(f"Error structuring search results: {e}")
            return self._get_mock_results(query)
    
    def _get_mock_results(self, query: str) -> Dict[str, Any]:
        """Return mock results for development purposes."""
        return {
            "answer": f"Based on mathematical principles, the answer to '{query}' involves multiple steps...",
            "query": query,
            "results": [
                {
                    "title": "Mathematical Explanation",
                    "url": "https://mathsisfun.com/example",
                    "content": "This is a detailed explanation of the mathematical concept..."
                }
            ],
            "source": "web_search (mock)"
        }