import re
from rag.loaders.document_loader import load_documents


def section_chunk(text):

    pattern = r"\n\d+\.\s"

    sections = re.split(pattern, text)

    chunks = []

    for sec in sections:
        cleaned = sec.strip()

        if len(cleaned) > 50:

            section_title = cleaned.split("\n")[0]

            chunks.append({
                "section": section_title,
                "text": cleaned
            })

    return chunks


if __name__ == "__main__":

    docs = load_documents("data/IPP documents")

    for doc in docs:

        print("\nProcessing:", doc["file_name"])

        chunks = section_chunk(doc["content"])

        for i, chunk in enumerate(chunks[:5]):

            print(f"\nSection Chunk {i+1}")
            print("Section:", chunk["section"])
            print(chunk["text"][:400])
            print("-" * 50)