from docx import Document
from rag.generator.section_generator import generate_section
from rag.review.section_identifier import identify_section

DOCUMENT_PATH = "Generated_IPP.docx"


def extract_headings(doc):
    headings = []

    for para in doc.paragraphs:
        if para.style.name.startswith("Heading"):
            headings.append(para.text.strip())

    return headings


def delete_section_content(heading_para):

    next_element = heading_para._element.getnext()

    while next_element is not None:

        # stop if next heading is reached
        if "w:pStyle" in next_element.xml and "Heading" in next_element.xml:
            break

        parent = next_element.getparent()
        parent.remove(next_element)

        next_element = heading_para._element.getnext()


def update_section(user_instruction):

    doc = Document(DOCUMENT_PATH)

    headings = extract_headings(doc)

    print("Detected headings:")
    for h in headings:
        print("-", h)

    section_name = identify_section(user_instruction, headings)

    print("\nIdentified section:", section_name)

    for para in doc.paragraphs:

        heading = para.text.strip()

        if heading == section_name:

            print("Updating section:", heading)

            # generate section content
            generated_text = generate_section(section_name, user_instruction)

            # delete template instructions
            delete_section_content(para)

            # insert new content
            new_para = doc.add_paragraph()
            para._element.addnext(new_para._element)

            new_para.text = generated_text

            break

    doc.save(DOCUMENT_PATH)

    print("\nSection updated successfully")


if __name__ == "__main__":

    instruction = """
    Improve cybersecurity risk mitigation strategy and vendor dependency risk management.
    """

    update_section(instruction)