from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def normalize_heading(text):
    """
    Remove numbering like '9.2 ' from headings
    """

    parts = text.split(" ", 1)

    if parts[0].replace(".", "").isdigit():
        return parts[1]

    return text


def enrich_heading(heading):
    """
    Add contextual keywords to headings to improve similarity matching
    """

    heading = heading.lower()

    if "risk" in heading:
        return heading + " risk mitigation risk management cybersecurity vendor risk opportunity management"

    if "safety" in heading:
        return heading + " safety critical system reliability hazard analysis safety compliance"

    if "test" in heading:
        return heading + " testing strategy validation verification test environment test execution"

    if "communication" in heading:
        return heading + " stakeholder communication reporting status meetings communication strategy"

    return heading


def identify_section(user_instruction, headings):

    print("\nUser instruction:", user_instruction)

    # Normalize headings
    clean_headings = [normalize_heading(h) for h in headings]

    # Enrich headings
    enriched_headings = [enrich_heading(h) for h in clean_headings]

    # Generate embeddings
    instruction_embedding = model.encode([user_instruction])
    heading_embeddings = model.encode(enriched_headings)

    # Compute similarity
    similarities = cosine_similarity(instruction_embedding, heading_embeddings)[0]

    print("\nSimilarity scores:")

    for i, heading in enumerate(clean_headings):
        print(f"{heading} → {similarities[i]:.3f}")

    best_index = np.argmax(similarities)

    selected_section = headings[best_index]

    print("\nSelected section:", selected_section)

    return selected_section