import json

from docx.table import Table


NA_TEXT = "N/A — Not applicable for this process category."


def fill_table_with_rows(table: Table, rows: list[dict], column_names: list[str] | None = None):
    """Fill data rows from list of dicts; preserves header row."""
    if not table.rows:
        return

    header_cells = table.rows[0].cells
    cols = column_names or [c.text.strip() for c in header_cells]
    data_rows = table.rows[1:]

    for i, row_data in enumerate(rows):
        if i >= len(data_rows):
            break
        cells = data_rows[i].cells
        for j, col in enumerate(cols):
            if j < len(cells):
                val = row_data.get(col, row_data.get(col.lower(), ""))
                cells[j].text = str(val) if val is not None else ""


def fill_table_with_text(table: Table, content):
    """Backward compatible: str or list[dict] or JSON string."""
    if isinstance(content, list):
        fill_table_with_rows(table, content)
        return
    if isinstance(content, str):
        text = content.strip()
        if text.startswith("["):
            try:
                rows = json.loads(text)
                if isinstance(rows, list) and rows and isinstance(rows[0], dict):
                    fill_table_with_rows(table, rows)
                    return
            except json.JSONDecodeError:
                pass
    if not table.rows:
        return
    for row in table.rows[1:]:
        for cell in row.cells:
            cell.text = str(content)


def mark_table_na(table: Table, justification: str = ""):
    """Mark all data rows in a table as NA."""
    if not table.rows:
        return
    na = NA_TEXT
    if justification:
        na = f"{NA_TEXT} {justification}"
    for row in table.rows[1:]:
        for cell in row.cells:
            cell.text = na
