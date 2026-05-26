from rag.config import get_config


def _skill_instructions_block(enriched: dict | None = None) -> str:
    if not enriched:
        return ""
    instructions = enriched.get("_active_skill_instructions") or enriched.get("skill_instructions")
    if not instructions:
        return ""
    return f"""
ACTIVE AGENT SKILLS (agentskills.io — follow these workflows):
{instructions}
"""


def _context_block(context: dict, enriched: dict | None = None) -> str:
    ctx = {**(enriched or {}), **context}
    lines = [
        f"Project Name: {ctx.get('project_name', '')}",
        f"Domain: {ctx.get('domain', '')}",
        f"Process Category: {ctx.get('process_category', '')}",
        f"Project Type: {ctx.get('project_type', '')}",
        f"Scope: {ctx.get('project_scope', '')}",
        f"Delivery Model: {ctx.get('delivery_model', '')}",
        f"Criticality: {ctx.get('criticality', '')}",
        f"Customer: {ctx.get('customer', '')}",
        f"Team Size: {ctx.get('team_size', '')}",
    ]
    if ctx.get("additional_context"):
        lines.append(f"PM Additional Context: {ctx['additional_context']}")
    if ctx.get("stakeholders"):
        lines.append(f"Stakeholders: {ctx['stakeholders']}")
    if ctx.get("milestones"):
        lines.append(f"Key Milestones: {ctx['milestones']}")
    return "\n".join(lines)


def build_narrative_prompt(section_name, context, knowledge, section_spec, enriched=None):
    return f"""You are filling the "{section_name}" section of an Integrated Project Plan (IPP).
This section requires a professional narrative (2-4 paragraphs).

TEMPLATE EXPECTATION:
{section_spec.template_guidance or "Standard IPP narrative section."}

PROJECT CONTEXT (primary source of truth — be specific to this project):
{_context_block(context, enriched)}
{_skill_instructions_block(enriched)}
RELEVANT GUIDELINES (how this section should be written):
{knowledge.get('guidelines', '')}

PROCESS / TAILORING RULES:
{knowledge.get('rules', '')}

SIMILAR APPROVED EXAMPLE (structure and tone reference ONLY — do NOT copy project-specific content):
{knowledge.get('examples', '')}

INSTRUCTIONS:
- Write 2-4 paragraphs specific to this project using facts from PROJECT CONTEXT first.
- Do not copy verbatim from the example; use it only for structure and tone.
- Align with IMS guardrails without pasting IMS text wholesale.
- Avoid generic filler and placeholders.
- Do not repeat the section heading.

OUTPUT: Narrative text only, no markdown headers."""


def build_table_prompt(section_name, context, knowledge, section_spec, enriched=None):
    cols = section_spec.column_names or ["Column 1", "Column 2"]
    col_str = ", ".join(f'"{c}"' for c in cols)
    rows = section_spec.expected_row_count or 3
    return f"""You are filling the "{section_name}" table in an IPP.

The table has these columns: {col_str}
Minimum rows required: {rows}

PROJECT CONTEXT:
{_context_block(context, enriched)}
{_skill_instructions_block(enriched)}
GUIDELINES:
{knowledge.get('guidelines', '')}

RULES:
{knowledge.get('rules', '')}

INSTRUCTIONS:
- Return ONLY a valid JSON array of row objects.
- Each object must use keys matching column names exactly: {list(cols)}
- Include at least {rows} project-specific rows.
- Use "" only when a field is truly not applicable.
- Do not wrap in markdown code fences.

OUTPUT FORMAT EXAMPLE:
[{{"{cols[0]}": "value", ...}}, ...]"""


def build_list_prompt(section_name, context, knowledge, section_spec, enriched=None):
    return f"""You are filling the "{section_name}" section of an IPP as a structured list.

PROJECT CONTEXT:
{_context_block(context, enriched)}
{_skill_instructions_block(enriched)}
GUIDELINES:
{knowledge.get('guidelines', '')}

RULES:
{knowledge.get('rules', '')}

INSTRUCTIONS:
- Return 5-10 bullet items, one per line, starting with "- ".
- Each item must be project-specific.
- No section heading in output.

OUTPUT: Bulleted list only."""


def build_conditional_prompt(section_name, context, knowledge, section_spec, enriched=None):
    return f"""You are assessing the "{section_name}" section for this project.

PROJECT CONTEXT:
{_context_block(context, enriched)}
{_skill_instructions_block(enriched)}
RULES:
{knowledge.get('rules', '')}

If this section applies, write 1-2 paragraphs of project-specific content.
If it does not apply, output exactly: NA

OUTPUT: Content or NA only."""


def build_prompt_for_type(section_type, section_name, context, knowledge, section_spec, enriched=None):
    builders = {
        "narrative": build_narrative_prompt,
        "table": build_table_prompt,
        "list": build_list_prompt,
        "conditional": build_conditional_prompt,
        "hybrid": build_narrative_prompt,
        "reference": build_narrative_prompt,
    }
    builder = builders.get(section_type, build_narrative_prompt)
    return builder(section_name, context, knowledge, section_spec, enriched)
