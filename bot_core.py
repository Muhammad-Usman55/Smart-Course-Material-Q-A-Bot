"""
Core Q&A Bot Logic using LangChain
"""

import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate


def _create_embeddings(google_api_key: str) -> GoogleGenerativeAIEmbeddings:
    """Create a working embeddings client.

    Google model availability changes over time. We try a user override first,
    then known-good defaults.
    """
    # Prefer explicit override, otherwise use current default.
    # NOTE: As of early 2026, many API keys only expose `models/gemini-embedding-001`
    # for embeddings. We still keep older candidates as fallbacks.
    candidates = [
        os.getenv("GOOGLE_EMBEDDING_MODEL"),
        "models/gemini-embedding-001",
        "models/text-embedding-004",
        "models/embedding-001",
    ]
    # De-dup while keeping order.
    seen: set[str] = set()
    models_to_try = [m for m in candidates if m and not (m in seen or seen.add(m))]

    errors_by_model: dict[str, Exception] = {}
    for model in models_to_try:
        try:
            embeddings = GoogleGenerativeAIEmbeddings(
                model=model,
                google_api_key=google_api_key,
            )
            # Trigger a tiny request up-front so we fail fast on unsupported models.
            embeddings.embed_query("health check")
            return embeddings
        except Exception as exc:
            errors_by_model[model] = exc
            continue

    tried = ", ".join(models_to_try) if models_to_try else "<none>"
    details = "\n".join([f"- {m}: {type(e).__name__}: {e}" for m, e in errors_by_model.items()])
    raise RuntimeError(
        "Could not initialize Google embeddings. "
        f"Tried: {tried}. "
        "Set GOOGLE_EMBEDDING_MODEL in .env to a supported embeddings model. "
        f"Errors:\n{details}"
    )


def _create_chat_llm() -> ChatGoogleGenerativeAI:
    """Create a working chat LLM.

    Model availability changes by API key/region. We try an env override first,
    then known-good defaults.
    """
    candidates = [
        os.getenv("GOOGLE_CHAT_MODEL"),
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-pro-latest",
    ]
    seen: set[str] = set()
    models_to_try = [m for m in candidates if m and not (m in seen or seen.add(m))]

    errors_by_model: dict[str, Exception] = {}
    for model in models_to_try:
        try:
            llm = ChatGoogleGenerativeAI(
                model=model,
                temperature=0.7,
                convert_system_message_to_human=True,
            )
            # Fail fast: tiny request.
            llm.invoke("OK")
            return llm
        except Exception as exc:
            errors_by_model[model] = exc
            continue

    tried = ", ".join(models_to_try) if models_to_try else "<none>"
    details = "\n".join([f"- {m}: {type(e).__name__}: {e}" for m, e in errors_by_model.items()])
    raise RuntimeError(
        "Could not initialize Google chat model. "
        f"Tried: {tried}. "
        "Set GOOGLE_CHAT_MODEL in .env to a supported model. "
        f"Errors:\n{details}"
    )


def load_documents(file_path):
    """Load documents from a file path."""
    _, extension = os.path.splitext(file_path)
    if extension.lower() == '.pdf':
        loader = PyPDFLoader(file_path)
    elif extension.lower() == '.txt':
        loader = TextLoader(file_path, encoding="utf-8")
    elif extension.lower() == '.docx':
        loader = Docx2txtLoader(file_path)
    else:
        return None
    return loader.load()

def create_vector_store(documents):
    """Create a FAISS vector store from documents."""
    google_api_key = os.getenv("GOOGLE_API_KEY")
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY is not set. Add it to a .env file or your environment variables.")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)
    embedding_model = _create_embeddings(google_api_key)
    vector_store = FAISS.from_documents(docs, embedding=embedding_model)
    return vector_store

def create_rag_chain(system_message):
    """Create a RAG chain with a custom system message."""
    llm = _create_chat_llm()
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        ("human", "CONTEXT:\n{context}\n\nQUESTION:\n{input}\n\nANSWER:")
    ])

    chain = create_stuff_documents_chain(llm, prompt)
    return chain

def get_answer(vector_store, chain, query):
    """Get an answer from the RAG chain."""
    retriever = vector_store.as_retriever()
    retrieval_chain = create_retrieval_chain(retriever, chain)
    
    response = retrieval_chain.invoke({"input": query})
    
    return response['answer'], response['context']
