from langchain.agents import create_agent

from MISBAR.agents.brand_overview.agent import prepare_confirmed_knowledge


def create_brand_analysis_agent(model, system_prompt):
    """
    Create the Brand Analysis Agent.

    The agent receives the complete central knowledge structure,
    while prepare_confirmed_knowledge ensures that only CONFIRMED
    knowledge records and their associated sources are passed to it.
    """

    return create_agent(
        model=model,
        tools=[],
        system_prompt=system_prompt
    )
