# agents/llm_agent.py
from langchain_google_vertexai import VertexAI
import os
from dotenv import load_dotenv
load_dotenv()
class LLMAgent:
    def __init__(self, model_name, project_id, location, credentials_path):
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] == credentials_path
        self.llm = VertexAI(
            model_name=model_name,
            temperature=0.0,
            project=project_id,
            location=location
        )

    def answer(self, prompt):
        return self.llm(prompt)
