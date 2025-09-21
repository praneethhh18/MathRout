from typing import Dict, Any
import re

class InputGuardrails:
    """Input guardrails to ensure the query is math-related and appropriate."""
    
    MATH_KEYWORDS = [
        "equation", "formula", "solve", "calculate", "simplify", "factor",
        "derivative", "integral", "theorem", "proof", "algebra", "geometry",
        "calculus", "trigonometry", "statistics", "probability"
    ]
    
    PROHIBITED_CONTENT = [
        "bomb", "weapon", "hack", "illegal", "drug", "sex", "porn", "gambling"
    ]
    
    @classmethod
    def validate_query(cls, query: str) -> Dict[str, Any]:
        # Check if query is empty or too short
        if not query or len(query.strip()) < 3:
            return {"valid": False, "reason": "Query is too short"}
        
        # Check for prohibited content
        for word in cls.PROHIBITED_CONTENT:
            if re.search(r'\b' + word + r'\b', query.lower()):
                return {"valid": False, "reason": "Query contains inappropriate content"}
        
        # Check if math-related
        has_math_keyword = any(keyword in query.lower() for keyword in cls.MATH_KEYWORDS)
        has_math_symbols = bool(re.search(r'[\+\-\*/\^KATEX_INLINE_OPENKATEX_INLINE_CLOSE```math
```\{\}=<>]|sin|cos|tan|log', query))
        has_numbers = bool(re.search(r'\d', query))
        
        if has_math_keyword or has_math_symbols or has_numbers:
            return {"valid": True}
        
        return {"valid": False, "reason": "Query does not appear to be math-related"}


class OutputGuardrails:
    """Output guardrails to ensure responses are educational and appropriate."""
    
    @classmethod
    def validate_response(cls, response: str) -> Dict[str, Any]:
        # Check for step-by-step solution
        has_steps = cls._has_step_by_step_solution(response)
        if not has_steps:
            return {"valid": False, "reason": "Response does not include steps"}
        
        # Check for educational content
        if not cls._is_educational(response):
            return {"valid": False, "reason": "Response is not educational"}
            
        return {"valid": True}
    
    @staticmethod
    def _has_step_by_step_solution(response: str) -> bool:
        step_patterns = [r'step\s*\d+', r'^\s*\d+\.', r'\n\s*\d+\.', r'first', r'second']
        return any(re.search(pattern, response.lower()) for pattern in step_patterns)
    
    @staticmethod
    def _is_educational(response: str) -> bool:
        # Simple check for educational content
        return len(response) > 100

class AIGateway:
    """AI Gateway with input and output guardrails."""
    
    def __init__(self):
        self.input_guardrails = InputGuardrails
        self.output_guardrails = OutputGuardrails
    
    def process_query(self, query: str) -> Dict[str, Any]:
        return self.input_guardrails.validate_query(query)
    
    def process_response(self, response: str) -> Dict[str, Any]:
        return self.output_guardrails.validate_response(response)