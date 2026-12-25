from backend.pdf_service import extract_text
from backend.chunk_service import split_text
from backend.gemini_service import generate_embedding

text = extract_text("data/documents/company.pdf")

chunks = split_text(text)

for i, chunk in enumerate(chunks):

    embedding = generate_embedding(chunk)

    print(f"Chunk {i + 1}")
    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])