from rag.retrieval.retriever import retrieve_relevant_chunks


# ----------------------------
# Context Extraction
# ----------------------------

def extract_project_context(user_input):

    # For POC we simply pass the text
    # Later this can use NLP / LLM parsing

    return user_input.strip()


# ----------------------------
# Build Context from Retrieved Knowledge
# ----------------------------

def build_context_text(chunks):

    context = ""

    for chunk in chunks:

        context += f"\nSource: {chunk['source']}\n"
        context += f"Section: {chunk['section']}\n"
        context += chunk["text"][:400]
        context += "\n\n"

    return context


# ----------------------------
# Section Generator
# ----------------------------

def generate_section(section_name, user_input):

    project_context = extract_project_context(user_input)

    query = f"{section_name} for project: {project_context}"

    retrieved_chunks = retrieve_relevant_chunks(query)

    knowledge_context = build_context_text(retrieved_chunks)

    prompt = f"""
You are an expert project management assistant.

Generate the section "{section_name}" of an Integrated Project Plan.

Project Context:
{project_context}

Relevant Organizational Knowledge:
{knowledge_context}

Write a clear and professional section suitable for an enterprise project plan.
"""

    # Placeholder generation (LLM will replace this later)

    generated_text = f"""
SECTION: {section_name}

Project Context:
{project_context}

This section is generated using organizational knowledge from IMS
processes and previous project plans.

[LLM generated content will appear here]
"""

    return generated_text


# ----------------------------
# Test Run
# ----------------------------

if __name__ == "__main__":

    user_input = """
Create an Integrated Project Plan for a safety critical railway signaling system.
Multiple vendors will integrate components.
Development will follow agile lifecycle with staged releases.
"""

    section = "Technical Approach"

    result = generate_section(section, user_input)

    print(result)