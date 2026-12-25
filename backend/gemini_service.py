import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def ask_gemini(question):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return response.text.strip()

def generate_embedding(text):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return response.embeddings[0].values


if __name__ == "__main__":
    answer = ask_gemini("Explain Artificial Intelligence in simple words.")
    print(answer)