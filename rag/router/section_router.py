from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from rapidfuzz import process

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def normalize_heading(text):
    """
    Remove numbering like '9.2 ' from headings.
    """
    parts = text.split(" ", 1)

    if parts[0].replace(".", "").isdigit():
        return parts[1]

    return text


def embedding_match(user_text, headings):
    """
    Find closest section using embeddings.
    """

    clean_headings = [normalize_heading(h) for h in headings]

    heading_embeddings = model.encode(clean_headings)
    query_embedding = model.encode([user_text])

    scores = cosine_similarity(query_embedding, heading_embeddings)[0]

    print("\nEmbedding similarity scores:")

    for i, heading in enumerate(clean_headings):
        print(f"{heading} → {scores[i]:.3f}")

    best_index = np.argmax(scores)

    return headings[best_index]


def fuzzy_match(user_text, headings):
    """
    Try fuzzy text match first.
    """

    match, score, _ = process.extractOne(user_text, headings)

    print("\nFuzzy match score:", score)

    if score > 80:
        return match

    return None


def route_section(user_text, headings):

    print("\nUser instruction:", user_text)

    # 1️⃣ fuzzy match
    fuzzy_result = fuzzy_match(user_text, headings)

    if fuzzy_result:
        print("Fuzzy Router selected:", fuzzy_result)
        return fuzzy_result

    # 2️⃣ embedding match
    embedding_result = embedding_match(user_text, headings)

    print("Embedding Router selected:", embedding_result)

    return embedding_result 