# agents/degraded_agent.py
class DegradedModeAgent:
    def answer(self, service, rag_agent, query):
        return "[Degraded] Quick info:\n" + rag_agent.answer(service, query, max_chars=800)
