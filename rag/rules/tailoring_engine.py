import os
import pandas as pd


def get_required_sections(process_category):
    """
    Reads process tailoring Excel and returns:
    {process_element: M / NA}
    """

    print(f"\nApplying process tailoring rules for: {process_category}\n")

    # ✅ Always resolve from project root
    BASE_DIR = os.getcwd()

    EXCEL_PATH = os.path.join(
        BASE_DIR,
        "data",
        "process_tailoring_matrix.xlsx"
    )

    # 🔍 Debug (very important)
    print("🔥 FINAL PATH USED:", EXCEL_PATH)
    print("🔥 EXISTS:", os.path.exists(EXCEL_PATH))

    # 🚨 Hard fail if file not found
    if not os.path.exists(EXCEL_PATH):
        raise Exception(f"❌ FILE NOT FOUND HERE: {EXCEL_PATH}")

    # ✅ Read Excel
    df = pd.read_excel(EXCEL_PATH)

    print("\nDetected columns:")
    print(list(df.columns))

    # 🔍 Find correct column dynamically
    selected_column = None
    for col in df.columns:
        if process_category.lower() in col.lower():
            selected_column = col
            break

    if not selected_column:
        raise ValueError(f"❌ No matching column found for: {process_category}")

    print(f"Using column: {selected_column}")

    # ✅ Build rules dictionary
    section_rules = {}

    for _, row in df.iterrows():
        process_element = str(row["Process Element"]).strip()
        status = str(row[selected_column]).strip()

        if process_element and process_element.lower() != "nan":
            section_rules[process_element] = status

    return section_rules