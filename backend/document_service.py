from backend.pdf_service import extract_text
from backend.chunk_service import split_text
from backend.gemini_service import generate_embedding
from backend.database import get_connection

def process_document(pdf_path):
    text = extract_text(pdf_path)
    chunks = split_text(text)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            # cursor.execute("DELETE FROM document_chunks")

            for chunk in chunks:
                embedding = generate_embedding(chunk)

                cursor.execute(
                    """
                    INSERT INTO document_chunks (content, embedding)
                    VALUES (%s, %s)
                    """,
                    (chunk, embedding)
                )

    print(f"Successfully stored {len(chunks)} chunks!")

if __name__ == "__main__":
    process_document("data/documents/company.pdf")