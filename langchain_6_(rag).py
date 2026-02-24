"""Optional CLI RAG demo.

This file is not used by the Streamlit app. It exists as a standalone demo you
can run from the terminal.

Usage:
  python langchain_6_(rag).py --file path/to/material.pdf

It requires `GOOGLE_API_KEY` to be set (via `.env` or environment variable).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate


def _load_documents(file_path: str):
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return PyPDFLoader(str(path)).load()
    if ext == ".txt":
        return TextLoader(str(path), encoding="utf-8").load()
    if ext == ".docx":
        return Docx2txtLoader(str(path)).load()
    raise ValueError(f"Unsupported file type: {ext}. Use PDF, TXT, or DOCX.")


def _build_chain(system_message: str):
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0.3,
        convert_system_message_to_human=True,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            ("human", "CONTEXT:\n{context}\n\nQUESTION:\n{input}\n\nANSWER:"),
        ]
    )
    return create_stuff_documents_chain(llm, prompt)


def main() -> int:
    parser = argparse.ArgumentParser(description="Standalone RAG demo (Gemini + FAISS)")
    parser.add_argument("--file", required=True, help="Path to PDF/TXT/DOCX")
    args = parser.parse_args()

    if not os.getenv("GOOGLE_API_KEY"):
        raise SystemExit("GOOGLE_API_KEY is not set. Add it to .env or your environment.")

    documents = _load_documents(args.file)
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(documents)

    embedding_model_name = os.getenv("GOOGLE_EMBEDDING_MODEL") or "models/gemini-embedding-001"
    embeddings = GoogleGenerativeAIEmbeddings(
        model=embedding_model_name,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )
    vector_store = FAISS.from_documents(chunks, embedding=embeddings)

    chain = _build_chain("You are a helpful tutor. Answer only using the given context.")
    retrieval_chain = create_retrieval_chain(vector_store.as_retriever(), chain)

    print("Type your questions. Press Enter on empty line to exit.")
    while True:
        question = input("\n> ").strip()
        if not question:
            break
        result = retrieval_chain.invoke({"input": question})
        print("\nAnswer:\n" + result.get("answer", ""))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
