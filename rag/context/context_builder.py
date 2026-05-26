def build_project_context(user_input: dict):
    """
    Builds structured project context from UI / NewPar input
    """

    context = {
        "project_name": user_input.get("project_name", ""),
        "process_category": user_input.get("process_category", ""),
        "project_scope": user_input.get("project_scope", ""),
        "project_type": user_input.get("project_type", ""),
        "customer": user_input.get("customer", ""),
        "domain": user_input.get("domain", ""),
        "delivery_model": user_input.get("delivery_model", ""),
        "team_size": user_input.get("team_size", ""),
        "criticality": user_input.get("criticality", "")
    }

    return context