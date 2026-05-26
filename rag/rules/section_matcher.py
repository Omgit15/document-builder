from sentence_transformers import SentenceTransformer
import numpy as np

# 🔥 Load model only once (important for performance)
_model = None


def get_model():
    global _model

    if _model is None:
        print("🔄 Loading embedding model (offline mode)...")
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2",
                                     local_files_only=True)

    return _model


def match_sections(process_elements, headings):

    print("\n🔍 Matching process elements to document sections...\n")

    model = get_model()

    # Generate embeddings
    process_embeddings = model.encode(process_elements)
    heading_embeddings = model.encode(headings)

    mapping = {}

    try:
        from rag.config import get_config
        THRESHOLD = get_config().get("section_matcher", {}).get("threshold", 0.70)
    except Exception:
        THRESHOLD = 0.70

    for i, process in enumerate(process_elements):

        similarities = np.dot(heading_embeddings, process_embeddings[i])

        best_index = np.argmax(similarities)
        best_score = similarities[best_index]
        best_heading = headings[best_index]

        print(f"{process} → {best_heading} (score: {best_score:.3f})")

        # ✅ Only accept strong matches
        if best_score >= THRESHOLD:
            mapping[process] = best_heading
        else:
            print(f"⚠️ Ignored weak match: {process}")

    return mapping