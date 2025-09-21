from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Welcome to the Math Routing Agent API"}

@app.get("/api/question")
async def sample_question():
    return {
        "question": "How do I solve a quadratic equation?",
        "solution": "Use the quadratic formula: x = (-b ± √(b² - 4ac)) / 2a"
    }

# This allows running the file directly with Python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)