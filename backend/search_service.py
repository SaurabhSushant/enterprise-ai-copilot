from backend.gemini_service import generate_embedding
from backend.database import get_connection


def search_documents(question, limit=3):

    # Convert question into embedding
    question_embedding = generate_embedding(question)

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT content,
                       embedding <=> %s::vector AS distance
                FROM document_chunks
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (question_embedding, question_embedding, limit)
            )

            results = cursor.fetchall()

    return results


if __name__ == "__main__":

    question = "How many vacation days do employees get?"

    results = search_documents(question)

    for content, distance in results:
        print("\nRelevant text:", content)
        print("Distance:", distance)