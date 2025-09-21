
# Math Routing Agent

An AI-powered mathematical assistant that provides **step-by-step solutions** to math problems using an **Agentic-RAG architecture** with **human-in-the-loop feedback**.

---

## ✨ Features

- 🔒 **Input/Output Guardrails** – Ensures only math-related questions and provides clear, structured solutions  
- 📚 **Knowledge Base Retrieval** – Stores and retrieves previously solved math problems (Vector DB)  
- 🌐 **Web Search Integration** – Uses Tavily API with **Model Context Protocol (MCP)** for enhanced search  
- 👩‍🏫 **Human-in-the-Loop Feedback** – Collects user feedback to refine solutions  
- 📈 **Self-Learning System** – Incorporates validated solutions back into the knowledge base  

---

## 🏗️ Architecture

The system follows an **Agentic-RAG (Retrieval-Augmented Generation)** architecture:

1. **AI Gateway** – Input and output validation guardrails  
2. **Routing Agent** – Directs queries to knowledge base or web search  
3. **Knowledge Base** – Stores math problems and step-by-step solutions  
4. **Web Search (MCP)** – Enhanced retrieval when KB doesn’t have an answer  
5. **Human Feedback System** – Solution refinement and self-learning  

---

## ⚙️ Setup and Installation

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/math-routing-agent.git
cd math-routing-agent
````

### 2. Create a virtual environment

```bash
python -m venv venv
# On Linux/Mac
source venv/bin/activate
# On Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

* Copy `.env.example` → `.env`
* Add:

  * `OPENAI_API_KEY=your-api-key`
  * `TAVILY_API_KEY=your-api-key`

### 5. Run the application

```bash
streamlit run streamlit_app.py
```

---

## 🚀 Usage

1. Enter a math question (or select from sample questions)
2. The system checks the **knowledge base** for existing solutions
3. If not found, it triggers **MCP-powered web search**
4. The agent generates a **step-by-step solution**
5. Users provide **feedback (👍/👎 + comments)**
6. High-quality solutions are **added to the knowledge base**

---

## 🧮 Sample Questions

* *How do I solve a quadratic equation using the quadratic formula?*
* *What is the derivative of `x^3 + 2x^2 - 5x + 3`?*
* *In a right triangle, if one leg is 3 units and the other is 4 units, what is the length of the hypotenuse?*

---

## 🛠️ Technical Implementation

* **Frontend**: Streamlit (prototype) / React (final deliverable)
* **Backend**: FastAPI (with modular services)
* **Language Models**: OpenAI GPT-4 / GPT-5 (configurable)
* **Web Search**: Tavily API with MCP integration
* **Storage**: JSON-based KB (prototype), Qdrant/Weaviate (final)

---

## 📂 Project Structure (simplified)

```
math-routing-agent/
├── backend/          # FastAPI backend
├── frontend/         # React frontend
├── scripts/          # Utilities & benchmarking
├── mcp/              # MCP search server
├── sample_data/      # Seed knowledge base
├── docs/             # Proposal, architecture, demo
└── docker-compose.yml



