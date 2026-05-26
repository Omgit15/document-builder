from rag.retrieval.retriever import retrieve_relevant_chunks


# -----------------------------------------
# Extract project context from user input
# -----------------------------------------

def extract_project_context(user_input):

    # For the POC we simply return the text.
    # Later we can add NLP or LLM parsing.

    return user_input.strip()


# -----------------------------------------
# Build knowledge context for LLM
# -----------------------------------------

def build_context_text(chunks):

    context = ""

    for chunk in chunks:

        context += f"\nSource: {chunk['source']}\n"
        context += f"Section: {chunk['section']}\n"
        context += chunk["text"][:400]
        context += "\n\n"

    return context


# -----------------------------------------
# Generate section
# -----------------------------------------

def generate_section(section_name, user_input):

    project_context = extract_project_context(user_input)

    # Build retrieval query
    query = f"{section_name} for project context: {project_context}"

    # Retrieve knowledge
    retrieved_chunks = retrieve_relevant_chunks(query)

    knowledge_context = build_context_text(retrieved_chunks)

    # Prompt for LLM (placeholder for now)
    prompt = f"""
You are an expert project management assistant.

Generate the section "{section_name}" of an Integrated Project Plan.

Project Context:
{project_context}

Relevant Organizational Knowledge:
{knowledge_context}

Write a clear and professional section suitable for an enterprise project plan.
"""

    # Placeholder generation for POC
    generated_text = """
The project will follow a structured engineering and management approach aligned
with organizational processes defined in the Integrated Management System (IMS).

Development activities will follow an agile lifecycle with staged releases.
Integration across vendor components will be coordinated through defined
interfaces and review checkpoints to ensure system compatibility and
safety compliance.

Project planning, monitoring, and risk management activities will be performed
in accordance with IMS guidelines and lessons learned from previous projects.
"""

    return generated_text


# -----------------------------------------
# Test the generator
# -----------------------------------------

if __name__ == "__main__":

    user_input = """
Create an Integrated Project Plan for a safety critical railway signaling system.
Multiple vendors will integrate components.
Development will follow an agile lifecycle with staged releases.
"""

    section = "Technical Approach"

    result = generate_section(section, user_input)

    print(result)