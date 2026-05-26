from enum import Enum


class SectionType(str, Enum):
    NARRATIVE = "narrative"
    TABLE = "table"
    LIST = "list"
    CONDITIONAL = "conditional"
    HYBRID = "hybrid"
    REFERENCE = "reference"


SECTION_TYPES = {t.value for t in SectionType}
