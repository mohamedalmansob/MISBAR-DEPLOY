from copy import deepcopy

from langchain.agents import create_agent


def prepare_confirmed_knowledge(knowledge_data):
    """
    Prepare a report-specific view of the central knowledge base.

    - Preserve all CONFIRMED knowledge records across all domains.
    - Exclude every non-CONFIRMED record.
    - Preserve only sources referenced by confirmed records.
    - Keep the central structure without exposing unapproved
      information from organizational sections.
    - Never modify the original knowledge_data.
    """

    if not isinstance(knowledge_data, dict):
        raise TypeError("knowledge_data must be a dictionary.")

    if "knowledge_records" not in knowledge_data:
        raise KeyError("knowledge_records is missing.")

    records = knowledge_data["knowledge_records"]

    if not isinstance(records, list):
        raise TypeError("knowledge_records must be a list.")

    confirmed_records = [
        deepcopy(record)
        for record in records
        if (
            isinstance(record, dict)
            and record.get("status") == "CONFIRMED"
        )
    ]

    # Collect source identifiers referenced by confirmed records.
    referenced_source_ids = set()

    for record in confirmed_records:
        source_ids = record.get("source_ids", [])

        if isinstance(source_ids, list):
            referenced_source_ids.update(
                source_id
                for source_id in source_ids
                if isinstance(source_id, str)
            )

    # Keep only sources referenced by confirmed records.
    original_sources = knowledge_data.get("sources", [])

    if not isinstance(original_sources, list):
        raise TypeError("sources must be a list.")

    confirmed_sources = [
        deepcopy(source)
        for source in original_sources
        if (
            isinstance(source, dict)
            and source.get("source_id") in referenced_source_ids
        )
    ]

    # Build a clean report-specific knowledge structure.
    # knowledge_records remains the sole source of factual content.
    prepared_data = {
        "metadata": {},
        "brand_profile": {},
        "brand_identity": {},
        "products_and_services": [],
        "audience_information": [],
        "market_information": [],
        "goals_and_objectives": [],
        "knowledge_records": confirmed_records,
        "issues_and_clarifications": {},
        "sources": confirmed_sources,
        "extensions": {}
    }

    return prepared_data


def create_brand_overview_agent(model, system_prompt):
    """
    Create the Brand Overview Agent using the existing
    MISBAR LangChain agent pattern.
    """

    return create_agent(
        model=model,
        tools=[],
        system_prompt=system_prompt,
    )
