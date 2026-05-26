from pathlib import Path
from docx import Document


def load_documents(folder_path):
    documents = []

    folder = Path(folder_path)

    for file in folder.glob("*.docx"):
        doc = Document(file)
        text = []

        for para in doc.paragraphs:
            text.append(para.text)

        full_text = "\n".join(text)

        documents.append({
            "file_name": file.name,
            "content": full_text
        })

    return documents


if __name__ == "__main__":
    docs = load_documents("data")

    for doc in docs:
        print("Loaded:", doc["file_name"])
        print("Preview:", doc["content"][:1000])
        print("-" * 50)