from langchain_google_genai import ChatGoogleGenerativeAI


MODEL_NAME = "gemini-3.5-flash-lite"


def create_llm(api_key):
    if not api_key:
        raise ValueError("Google API key is missing.")

    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        google_api_key=api_key
    )
