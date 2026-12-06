from functools import lru_cache
import os
from langchain_groq import ChatGroq
import streamlit as st
import config


def _get_groq_key() -> str:
    """Fetch GROQ_API_KEY from Streamlit Secrets, environment, or config."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"].strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", getattr(config, "GROQ_API_KEY", "")).strip()


def is_api_key_set():
    """True when a real Groq key is set (real keys start with 'gsk_')."""
    return _get_groq_key().startswith("gsk_")


def get_llm():
    """Return the chat model, ready to use: get_llm().invoke("Hello")"""
    return ChatGroq(
        model=config.CHAT_MODEL,
        temperature=config.TEMPERATURE,
        api_key=_get_groq_key(),
    )


@lru_cache
def get_embeddings():
    """Return the local embedding model (free, no API key)."""
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
