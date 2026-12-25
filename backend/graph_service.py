from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END
from backend.gemini_service import client
from backend.rag_service import ask_document
from backend.csv_ai_service import ask_csv

class CopilotState(TypedDict):
    question: str
    task: str
    answer: str

def classify_question(state: CopilotState):
    prompt = f"""
    Classify this question into exactly one category:
    PDF or CSV.

    PDF means company document questions.
    CSV means sales or numerical data questions.

    Question: {state['question']}

    Return only PDF or CSV.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    task = response.text.strip().upper()

    if task not in ["PDF", "CSV"]:
        task = "PDF"

    return {"task": task}

def route_task(state: CopilotState) -> Literal["pdf", "csv"]:
    if state["task"] == "CSV":
        return "csv"
    return "pdf"

def pdf_worker(state: CopilotState):
    result = ask_document(state["question"])
    return {"answer": result["answer"]}

def csv_worker(state: CopilotState):
    result = ask_csv(state["question"])
    return {"answer": result}

builder = StateGraph(CopilotState)

builder.add_node("classifier", classify_question)
builder.add_node("pdf", pdf_worker)
builder.add_node("csv", csv_worker)

builder.add_edge(START, "classifier")

builder.add_conditional_edges(
    "classifier",
    route_task,
    {
        "pdf": "pdf",
        "csv": "csv"
    }
)

builder.add_edge("pdf", END)
builder.add_edge("csv", END)

graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke({
    "question": "Which product has the highest total sales?",
    "task": "",
    "answer": ""
})

    print("\nAI ANSWER:")
    print(result["answer"])