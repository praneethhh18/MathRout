from typing import Dict, Any, List
import json
import os
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class FeedbackSystem:
    """Human-in-the-loop feedback system."""
    
    def __init__(self, feedback_file: str = "feedback_data.json"):
        self.feedback_file = feedback_file
        self.feedback_data = self._load_feedback_data()
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def _load_feedback_data(self) -> Dict[str, Any]:
        """Load feedback data from JSON file or create new data structure."""
        try:
            with open(self.feedback_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Initialize new feedback data structure
            return {
                "feedback_entries": []
            }
    
    def _save_feedback_data(self):
        """Save feedback data to JSON file."""
        with open(self.feedback_file, "w") as f:
            json.dump(self.feedback_data, f, indent=2)
    
    def store_feedback(self, question: str, original_solution: str, feedback: str, rating: int) -> Dict[str, Any]:
        """Store user feedback."""
        # Create and store feedback entry
        feedback_entry = {
            "id": len(self.feedback_data["feedback_entries"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "original_solution": original_solution,
            "feedback": feedback,
            "rating": rating
        }
        
        self.feedback_data["feedback_entries"].append(feedback_entry)
        self._save_feedback_data()
        
        return {
            "id": feedback_entry["id"],
            "timestamp": feedback_entry["timestamp"]
        }
    
    def refine_solution(self, question: str, original_solution: str, feedback: str) -> str:
        """Refine a solution based on feedback."""
        # Create examples from previous feedback
        examples = self._create_examples_from_feedback()
        
        # Format examples as context
        examples_text = ""
        if examples:
            examples_text = "Previous feedback examples:\n\n"
            for example in examples[:3]:  # Limit to 3 examples
                examples_text += f"Question: {example['question']}\n"
                examples_text += f"Original Solution: {example['original_solution']}\n"
                examples_text += f"Feedback: {example['feedback']}\n"
                examples_text += f"Refined Solution: {example['refined_solution']}\n\n"
        
        prompt = f"""
        You are a math professor refining a solution based on student feedback.
        
        {examples_text}
        
        Current Question: {question}
        
        Original Solution:
        {original_solution}
        
        Student Feedback:
        {feedback}
        
        Please provide a refined, step-by-step solution that addresses the feedback.
        Number each step clearly.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful math professor who adapts solutions based on student feedback."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )
        
        refined_solution = response.choices[0].message.content
        
        # Store this refinement for future learning
        self._store_refinement(question, original_solution, feedback, refined_solution)
        
        return refined_solution
    
    def _create_examples_from_feedback(self) -> List[Dict[str, Any]]:
        """Create examples from previous feedback for learning."""
        examples = []
        
        for entry in self.feedback_data.get("feedback_entries", []):
            if "refined_solution" in entry:
                examples.append({
                    "question": entry["question"],
                    "original_solution": entry["original_solution"],
                    "feedback": entry["feedback"],
                    "refined_solution": entry["refined_solution"]
                })
        
        return examples
    
    def _store_refinement(self, question: str, original_solution: str, feedback: str, refined_solution: str):
        """Store a refinement for future learning."""
        # Find the feedback entry
        for entry in self.feedback_data["feedback_entries"]:
            if (entry["question"] == question and 
                entry["original_solution"] == original_solution and
                entry["feedback"] == feedback):
                # Update with refined solution
                entry["refined_solution"] = refined_solution
                self._save_feedback_data()
                return
                
        # If not found, create a new entry
        feedback_entry = {
            "id": len(self.feedback_data["feedback_entries"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "original_solution": original_solution,
            "feedback": feedback,
            "refined_solution": refined_solution,
            "rating": 0  # No rating yet
        }
        
        self.feedback_data["feedback_entries"].append(feedback_entry)
        self._save_feedback_data()