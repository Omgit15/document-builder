from rag.loaders.document_loader import load_documents


def chunk_text(text, chunk_size=500):
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        chunks.append(chunk)

    return chunks


if __name__ == "__main__":
    docs = load_documents("data")

    for doc in docs:
        print("Processing:", doc["file_name"])

        chunks = chunk_text(doc["content"])

        for i, chunk in enumerate(chunks[:5]):
            print(f"\nChunk {i+1}")
            print(chunk)
            print("-" * 40)