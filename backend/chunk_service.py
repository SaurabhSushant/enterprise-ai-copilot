def split_text(text, chunk_size=500, overlap=50):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


if __name__ == "__main__":

    from backend.pdf_service import extract_text

    text = extract_text("data/documents/company.pdf")

    chunks = split_text(text)

    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print(f"\nCHUNK {i + 1}:")
        print(chunk)