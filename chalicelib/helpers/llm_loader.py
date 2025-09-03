import os
from langchain_mistralai.chat_models import ChatMistralAI
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from ..constants.recommendation import RecommendationConstants


def get_available_llm() -> BaseChatModel:

    providers = [
        ("Gemini", _try_gemini),
        ("Mistral", _try_mistral),
        ("OpenAI", _try_openai)
    ]

    for provider_name, create_func in providers:
        try:
            model = create_func()
            if model:
                return model
        except Exception:
            continue

    raise ValueError(RecommendationConstants.ERROR_API_KEY)


def _try_gemini() -> BaseChatModel:
    gemini_key = os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        raise ValueError(RecommendationConstants.ERROR_GEMINI_KEY)

    model = ChatGoogleGenerativeAI(google_api_key=gemini_key, model="gemini-2.5-flash")
    model.invoke("test")
    return model


def _try_mistral() -> BaseChatModel:
    mistral_key = os.getenv("MISTRAL_API_KEY")
    if not mistral_key:
        raise ValueError(RecommendationConstants.ERROR_MISTRAL_KEY)

    model = ChatMistralAI(mistral_api_key=mistral_key, model="mistral-small")
    model.invoke("test")
    return model


def _try_openai() -> BaseChatModel:
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        raise ValueError(RecommendationConstants.ERROR_API_KEY)

    model = ChatOpenAI(openai_api_key=openai_key, model="gpt-4o-mini")
    model.invoke("test")
    return model
