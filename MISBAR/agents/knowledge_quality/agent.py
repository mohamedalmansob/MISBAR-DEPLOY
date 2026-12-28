from langchain.agents import create_agent


def create_knowledge_quality_agent(model, system_prompt):
    return create_agent(
        model=model,
        tools=[],
        system_prompt=system_prompt,
    )
