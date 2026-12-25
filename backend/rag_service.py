from backend.search_service import search_documents
from backend.gemini_service import client

def ask_document(question):
    results = search_documents(question)

    context = "\n\n".join(
        f"Source {i+1}:\n{content}"
        for i, (content, distance) in enumerate(results)
    )

    prompt = f"""
    Answer using ONLY the context below.
    Mention the source numbers supporting your answer.
    If the answer is missing, say:
    The document does not contain this information.

    Context:
    {context}

    Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "answer": response.text,
        "sources": [
            {"source": f"Source {i+1}", "content": content}
            for i, (content, distance) in enumerate(results)
        ]
    }