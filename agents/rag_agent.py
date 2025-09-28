# agents/rag_agent.py
class RAGAgent:
    def __init__(self, docs):
        self.docs = docs

    def answer(self, service, query, max_chars=3000):
        s = service.lower()
        ctx = [self.docs.get(s, "")[:max_chars]]
        for k, text in self.docs.items():
            if k != s:
                ctx.append(text[:400])
        return "[RAG] " + "\n\n---\n\n".join(ctx) + f"\n\nQUESTION: {query}"
