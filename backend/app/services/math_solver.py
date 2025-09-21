from typing import Dict, Any
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class MathSolver:
    """Math solver service that routes between knowledge base and web search."""
    
    def __init__(self, knowledge_base, web_search):
        self.knowledge_base = knowledge_base
        self.web_search = web_search
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def solve(self, question: str) -> Dict[str, Any]:
        """Solve a mathematical question by routing between knowledge base and web search."""
        # Query knowledge base
        kb_results = self.knowledge_base.search(question)
        
        # Format knowledge base results for the routing decision
        kb_results_text = "\n\n".join([f"Text: {result['text']}" for result in kb_results])
        
        # Determine if knowledge base results are sufficient
        routing_decision = self._make_routing_decision(question, kb_results)
        
        if routing_decision == "KNOWLEDGE_BASE":
            # Use knowledge base results
            solution = self._generate_solution_from_kb(question, kb_results)
            
            return {
                "question": question,
                "solution": solution,
                "source": "knowledge_base"
            }
        else:
            # Use web search
            web_results = self.web_search.search(question)
            solution = self._generate_solution_from_web(question, web_results)
            
            return {
                "question": question,
                "solution": solution,
                "source": "web_search"
            }
    
    def _make_routing_decision(self, question: str, kb_results: list) -> str:
        """Decide whether to use knowledge base or web search."""
        # If no results or low relevance scores, use web search
        if not kb_results or kb_results[0]["score"] < 0.7:
            return "WEB_SEARCH"
            
        # Use OpenAI to determine if knowledge base results are sufficient
        prompt = f"""
        Determine if the retrieved information is sufficient to answer this math question.
        
        Question: {question}
        
        Retrieved Information:
        {kb_results[0]['text']}
        
        Is this information sufficient to provide a complete, step-by-step solution to the question?
        Answer only with 'KNOWLEDGE_BASE' or 'WEB_SEARCH'.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a mathematical routing assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=50,
            temperature=0.1
        )
        
        decision = response.choices[0].message.content.strip()
        
        # Default to KNOWLEDGE_BASE if it's a close match
        if "KNOWLEDGE_BASE" in decision:
            return "KNOWLEDGE_BASE"
        else:
            return "WEB_SEARCH"
    
    def _generate_solution_from_kb(self, question: str, kb_results: list) -> str:
        """Generate a solution using knowledge base results."""
        kb_text = "\n\n".join([f"Text: {result['text']}" for result in kb_results])
        
        prompt = f"""
        You are a math professor explaining a solution to a student.
        
        Question: {question}
        
        Relevant Information:
        {kb_text}
        
        Provide a clear, step-by-step solution. Number each step.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful math professor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )
        
        return response.choices[0].message.content
    
    def _generate_solution_from_web(self, question: str, web_results: Dict[str, Any]) -> str:
        """Generate a solution using web search results."""
        # Extract relevant information from web results
        web_answer = web_results.get("answer", "")
        web_content = "\n\n".join([result.get("content", "") for result in web_results.get("results", [])])
        
        prompt = f"""
        You are a math professor explaining a solution to a student.
        
        Question: {question}
        
        Web Search Results:
        {web_answer}
        
        Additional Information:
        {web_content}
        
        Provide a clear, step-by-step solution. Number each step.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful math professor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )
        
        return response.choices[0].message.content