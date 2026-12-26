
from fastapi import FastAPI
from pydantic import BaseModel
from backend.database import get_connection
from fastapi import HTTPException
from psycopg import Error as DatabaseError
from backend.gemini_service import ask_gemini
from backend.rag_service import ask_document
import os
from fastapi import UploadFile, File
from backend.document_service import process_document
from backend.csv_ai_service import ask_csv
from backend.graph_service import graph


# Create the FastAPI application
app = FastAPI(
    title="Enterprise AI Copilot",
    description="An AI-powered enterprise intelligence platform",
    version="1.0.0"
)

# First API endpoint
@app.get("/")
def home():
    return {
        "message": "Enterprise AI Copilot is running!",
        "status": "active"
    }

# Health-check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

# Define the structure of incoming questions
class ChatRequest(BaseModel):
    question: str

    # Our first POST API
@app.post("/chat")
def chat(request: ChatRequest):

    try:
        # Generate AI answer
        answer = ask_gemini(request.question)

        # Save user question and AI answer
        with get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO chat_messages (role, content)
                    VALUES (%s, %s), (%s, %s)
                    """,
                    ("user", request.question,
                     "assistant", answer)
                )

        return {
    "success": True,
    "question": request.question,
    "answer": answer,
    "model": "gemini-3.5-flash-lite"
}

    except Exception as e:
        print("ERROR:", repr(e))
        raise HTTPException(
        status_code=500,
        detail=str(e)
    )



@app.get("/history")
def get_chat_history():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, role, content, created_at
                    FROM chat_messages
                    ORDER BY id DESC
                    """
                )
                rows = cursor.fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row[0],
                "role": row[1],
                "content": row[2],
                "created_at": row[3]
            })

        return {"history": history}

    except DatabaseError:
        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable"
        )

@app.post("/ask-document")
def ask_document_api(request: ChatRequest):
    try:
        result = ask_document(request.question)

        return {
            "success": True,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as e:
        print("ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    os.makedirs("data/documents", exist_ok=True)
    file_path = os.path.join("data/documents", os.path.basename(file.filename))

    try:
        content = await file.read()

        with open(file_path, "wb") as f:
            f.write(content)

        process_document(file_path)

        return {
            "success": True,
            "filename": file.filename,
            "message": "Document uploaded and processed successfully"
        }

    except Exception as e:
        print("ERROR:", repr(e))
        raise HTTPException(status_code=500, detail="Document processing failed")



class CSVQuestion(BaseModel):
     question: str

@app.post("/analyze-csv")
def analyze_csv_api(request: CSVQuestion):
    try:
        answer = ask_csv(request.question)

        return {
            "success": True,
            "question": request.question,
            "answer": answer
        }

    except Exception as e:
        print("ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="CSV analysis failed"
        )

@app.post("/copilot")
def copilot(request: ChatRequest):
    try:
        result = graph.invoke({
            "question": request.question,
            "task": "",
            "answer": ""
        })

        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO chat_messages (role, content) VALUES (%s, %s)",
                    ("user", request.question)
                )

                cursor.execute(
                    "INSERT INTO chat_messages (role, content) VALUES (%s, %s)",
                    ("assistant", result["answer"])
                )

        return {
            "success": True,
            "question": request.question,
            "task": result["task"],
            "answer": result["answer"]
        }

    except Exception as e:
        print("COPILOT ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Something went wrong. Please try again."
        )