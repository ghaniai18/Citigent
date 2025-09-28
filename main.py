# main.py
from fastapi import FastAPI
from agents.data_fetcher import DataFetcherAgent
from agents.rag_agent import RAGAgent
from agents.llm_agent import LLMAgent
from agents.degraded_agent import DegradedModeAgent
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from fastapi.responses import HTMLResponse
app = FastAPI(title="Citizen Service Navigator Multi-Agent")
app.mount("/static", StaticFiles(directory="."), name="static")
@app.get("/", response_class=HTMLResponse)
async def index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()
# -------------------- INIT AGENTS --------------------
data_agent = DataFetcherAgent()
docs = data_agent.fetch_all()
rag_agent = RAGAgent(docs)
degraded_agent = DegradedModeAgent()

llm_agent = None
USE_LLM = os.getenv("USE_VERTEX_AI", "true").lower() == "true"

if USE_LLM:
    llm_agent = LLMAgent(
        model_name=os.getenv("VERTEX_LLM_MODEL"),
        project_id=os.getenv("GOOGLE_PROJECT_ID"),
        location=os.getenv("VERTEX_LOCATION"),
        credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    )

# -------------------- REQUEST MODEL --------------------
class AskRequest(BaseModel):
    session_id: str = "default"
    message: str
    service_id: str = None
    degraded: bool = False

# -------------------- SERVICE DETECTION --------------------
def detect_service(msg: str) -> str:
    m = msg.lower()
    if any(k in m for k in ("Finance", "guzara")):
        return "Finance"
    if any(k in m for k in ("lda", "housing", "house", "apartment", "plot", "land")):
        return "LDA"
    if any(k in m for k in ("transport", "ptc", "bus", "free transport")):
        return "Transport"
   
    

# -------------------- /ask ROUTE --------------------
@app.post("/ask")
async def ask(req: AskRequest):
    # Detect service if not provided
    service = req.service_id or detect_service(req.message)

    # Create a prompt inline
    prompt = f"""You are Citigent, a Citizen Service Navigator AI for Punjab, Pakistan.\nService: {service}\nQuestion: {req.message}.
Your goal is to provide **short, clear, and actionable responses**. Do not give unrelated or miscellaneous answers.

Current supported services (use only these for guidance):
1. Finance
2. Transport 
3. LDA (Lahore Development Authority) 

Rules for answering:
- Help citizens **draft applications** when applicable.
- Use the RAG knowledge for factual answers; **do not hallucinate**.
- Responses must be practical and to the point.
- Include links, forms, eligibility, and step-by-step instructions if available.

Respond **directly**, with greetings without filler text.
"""

    # Decide which agent handles the request
    if req.degraded or not USE_LLM or llm_agent is None:
        answer = degraded_agent.answer(service, rag_agent, req.message)
        mode = "degraded"
    else:
        try:
            answer = llm_agent.answer(prompt)
            mode = "llm"
        except Exception as e:
            print("[llm] failed:", e)
            answer = degraded_agent.answer(service, rag_agent, req.message)
            mode = "degraded"
     

    return {"reply": answer, "service": service, "mode": mode}

# -------------------- RUN --------------------
if __name__ == "__main__":
    import uvicorn
    print("Server running at http://127.0.0.1:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
