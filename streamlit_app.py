import streamlit as st
import os
import json
import numpy as np
import openai
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

# Initialize session state for knowledge base
if 'knowledge_base' not in st.session_state:
    # Load knowledge base from file or create empty one
    try:
        with open("knowledge_base.json", "r") as f:
            st.session_state.knowledge_base = json.load(f)
    except FileNotFoundError:
        # Initialize with some sample math problems
        st.session_state.knowledge_base = {
            "questions": [
                {
                    "question": "How do I solve a quadratic equation using the quadratic formula?",
                    "solution": "To solve a quadratic equation using the quadratic formula:\n\n1. Make sure the equation is in the form ax² + bx + c = 0\n2. Identify the values of a, b, and c\n3. Substitute these values into the quadratic formula: x = (-b ± √(b² - 4ac)) / 2a\n4. Calculate the discriminant (b² - 4ac)\n5. If the discriminant is positive, there are two real solutions\n6. If it's zero, there's one real solution\n7. If it's negative, there are two complex solutions\n8. Calculate the solutions by completing the formula",
                    "topic": "Algebra"
                },
                {
                    "question": "What is the derivative of x^3 + 2x^2 - 5x + 3?",
                    "solution": "To find the derivative of x³ + 2x² - 5x + 3:\n\n1. Apply the power rule to each term: d/dx(x^n) = n·x^(n-1)\n2. For x³: d/dx(x³) = 3x²\n3. For 2x²: d/dx(2x²) = 2·2x¹ = 4x\n4. For -5x: d/dx(-5x) = -5\n5. For 3: d/dx(3) = 0 (constant term)\n6. Add all terms: 3x² + 4x - 5",
                    "topic": "Calculus"
                },
                {
                    "question": "In a right triangle, if one leg is 3 units and the other is 4 units, what is the length of the hypotenuse?",
                    "solution": "To find the hypotenuse of a right triangle with legs of 3 and 4 units:\n\n1. Use the Pythagorean theorem: a² + b² = c²\n2. Substitute the known values: 3² + 4² = c²\n3. Calculate: 9 + 16 = c²\n4. Simplify: 25 = c²\n5. Take the square root: c = 5\n\nTherefore, the hypotenuse is 5 units long.",
                    "topic": "Geometry"
                }
            ],
            "feedback": []
        }
        # Save the initial knowledge base
        with open("knowledge_base.json", "w") as f:
            json.dump(st.session_state.knowledge_base, f, indent=2)

# Functions for AI Gateway (input/output guardrails)
def validate_input(question):
    """Validate if the question is math-related and appropriate."""
    if not question or len(question.strip()) < 3:
        return False, "Question is too short"
    
    # Check for math-related keywords
    math_keywords = [
        "equation", "formula", "solve", "calculate", "simplify",
        "derivative", "integral", "theorem", "proof", "algebra", "geometry",
        "calculus", "trigonometry", "statistics", "probability", "math"
    ]
    
    # Look for math symbols or numbers
    math_symbols = any(char in question for char in "+-*/^=<>()[]{}")
    has_numbers = any(char.isdigit() for char in question)
    has_keywords = any(keyword in question.lower() for keyword in math_keywords)
    
    if not (math_symbols or has_numbers or has_keywords):
        return False, "Question does not appear to be math-related"
    
    return True, ""

def validate_output(solution):
    """Validate if the solution is educational and step-by-step."""
    if len(solution) < 50:
        return False, "Solution is too short"
    
    # Check for step indicators
    step_indicators = ["step", "1.", "2.", "first", "second", "next"]
    has_steps = any(indicator in solution.lower() for indicator in step_indicators)
    
    if not has_steps:
        return False, "Solution does not include clear steps"
    
    return True, ""

# Function to search the knowledge base
def search_knowledge_base(question):
    """Search the knowledge base for relevant solutions."""
    # Simple search implementation
    for entry in st.session_state.knowledge_base["questions"]:
        # Check for exact matches or high similarity
        if question.lower() in entry["question"].lower() or entry["question"].lower() in question.lower():
            return entry
    return None

# Function to perform web search
def web_search(question):
    """Search the web for answers using Tavily API."""
    try:
        if not tavily_api_key:
            # Mock response if API key not available
            return {
                "answer": f"Based on mathematical principles, the answer to '{question}' requires multiple steps...",
                "source": "web_search (mock)"
            }
            
        # Enhance query with MCP
        enhanced_query = f"{question} mathematics education step-by-step solution"
        
        # Set up the API request
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": tavily_api_key
        }
        
        payload = {
            "query": enhanced_query,
            "search_depth": "comprehensive",
            "max_results": 3,
            "include_answer": True
        }
        
        # Make the request
        response = requests.post(
            "https://api.tavily.com/search",
            json=payload,
            headers=headers
        )
        
        if response.status_code == 200:
            results = response.json()
            return {
                "answer": results.get("answer", ""),
                "source": "web_search"
            }
        else:
            # Fallback to mock response
            return {
                "answer": f"Error accessing search API. Status code: {response.status_code}",
                "source": "web_search (error)"
            }
    except Exception as e:
        return {
            "answer": f"Error performing web search: {str(e)}",
            "source": "web_search (error)"
        }

# Function to generate solution
def generate_solution(question, context=""):
    """Generate a step-by-step math solution using OpenAI."""
    try:
        system_prompt = "You are a math professor providing clear, step-by-step solutions to mathematical problems. Number each step."
        
        if context:
            user_prompt = f"Question: {question}\n\nContext: {context}\n\nProvide a detailed, step-by-step solution."
        else:
            user_prompt = f"Question: {question}\n\nProvide a detailed, step-by-step solution."
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )
        
        solution = response.choices[0].message.content
        
        # Validate the solution
        is_valid, reason = validate_output(solution)
        
        if not is_valid:
            # Try again with more explicit instructions
            user_prompt += "\n\nMake sure to number each step clearly and provide a comprehensive explanation."
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2
            )
            solution = response.choices[0].message.content
        
        return solution
    except Exception as e:
        return f"Error generating solution: {str(e)}"

# Function to store feedback and refine solution
def process_feedback(question, original_solution, feedback, rating):
    """Store feedback and generate a refined solution."""
    # Store feedback
    feedback_entry = {
        "id": len(st.session_state.knowledge_base["feedback"]) + 1,
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "original_solution": original_solution,
        "feedback": feedback,
        "rating": rating
    }
    
    st.session_state.knowledge_base["feedback"].append(feedback_entry)
    
    # Save updated knowledge base
    with open("knowledge_base.json", "w") as f:
        json.dump(st.session_state.knowledge_base, f, indent=2)
    
    # Generate refined solution
    context = f"Original solution: {original_solution}\n\nFeedback: {feedback}"
    refined_solution = generate_solution(question, context)
    
    # Store the refined solution with the feedback
    for entry in st.session_state.knowledge_base["feedback"]:
        if entry["id"] == feedback_entry["id"]:
            entry["refined_solution"] = refined_solution
    
    # Save updated knowledge base again
    with open("knowledge_base.json", "w") as f:
        json.dump(st.session_state.knowledge_base, f, indent=2)
    
    return refined_solution

# Main Streamlit UI
st.title("Math Routing Agent")
st.write("Ask any math question and get a step-by-step solution")

# Input for question
question = st.text_input("Enter your math question:")

# Sample questions
st.write("Or try one of these sample questions:")
col1, col2, col3 = st.columns(3)

sample_questions = [entry["question"] for entry in st.session_state.knowledge_base["questions"]]

with col1:
    if st.button(sample_questions[0][:40] + "..."):
        question = sample_questions[0]
        st.session_state.question = question

with col2:
    if st.button(sample_questions[1][:40] + "..."):
        question = sample_questions[1]
        st.session_state.question = question

with col3:
    if st.button(sample_questions[2][:40] + "..."):
        question = sample_questions[2]
        st.session_state.question = question

# Process button
if st.button("Get Solution") and question:
    # Validate input
    is_valid, reason = validate_input(question)
    
    if not is_valid:
        st.error(f"Invalid question: {reason}")
    else:
        # First check knowledge base
        st.info("Searching for solution...")
        kb_result = search_knowledge_base(question)
        
        if kb_result:
            # Found in knowledge base
            st.success("Found solution in knowledge base!")
            solution = kb_result["solution"]
            source = "knowledge_base"
        else:
            # Not found, try web search
            st.info("Searching the web...")
            web_result = web_search(question)
            
            # Generate solution using web search context
            solution = generate_solution(question, web_result["answer"])
            source = web_result["source"]
        
        # Display solution
        st.subheader("Solution:")
        st.write(solution)
        st.write(f"Source: {source}")
        
        # Store in session state for feedback
        st.session_state.current_question = question
        st.session_state.current_solution = solution
        st.session_state.show_feedback = True

# Feedback section
if "show_feedback" in st.session_state and st.session_state.show_feedback:
    st.divider()
    st.subheader("Provide Feedback")
    
    feedback = st.text_area("Your feedback on the solution:", height=100)
    rating = st.slider("Rate this solution:", 1, 5, 3)
    
    if st.button("Submit Feedback"):
        if not feedback:
            st.error("Please provide feedback before submitting.")
        else:
            with st.spinner("Processing feedback..."):
                refined_solution = process_feedback(
                    st.session_state.current_question,
                    st.session_state.current_solution,
                    feedback,
                    rating
                )
            
            st.success("Feedback submitted!")
            
            # Display refined solution
            st.subheader("Refined Solution:")
            st.write(refined_solution)
            
            # Add to knowledge base if it was a good solution (rating >= 4)
            if rating >= 4:
                # Check if question already exists
                existing = False
                for entry in st.session_state.knowledge_base["questions"]:
                    if entry["question"] == st.session_state.current_question:
                        entry["solution"] = refined_solution  # Update existing solution
                        existing = True
                        break
                
                if not existing:
                    # Add new entry
                    st.session_state.knowledge_base["questions"].append({
                        "question": st.session_state.current_question,
                        "solution": refined_solution,
                        "topic": "General"
                    })
                
                # Save updated knowledge base
                with open("knowledge_base.json", "w") as f:
                    json.dump(st.session_state.knowledge_base, f, indent=2)
                
                st.success("This solution has been added to our knowledge base!")