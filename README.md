
# Smart Course Material Q&A Bot

**A Streamlit + LangChain RAG app for asking questions about your course materials (PDF, DOCX, TXT) with multiple AI personalities.**

---

## Features
- Upload course material (PDF, DOCX, TXT)
- Ask questions and get answers with sources
- Choose from multiple AI personalities (Friendly Tutor, Strict Professor, etc.)
- Powered by Google Gemini (Generative AI) and LangChain

---

## Quickstart

1. **Clone this repo**
   ```bash
   git clone https://github.com/Muhammad-Usman55/Smart-Course-Material-Q-A-Bot.git
   cd Smart-Course-Material-Q-A-Bot
   ```
2. **Create and activate a virtual environment** (recommended)
   ```bash
   python -m venv .venv
   ```
   On Windows use `.venv\Scripts\activate`; on macOS/Linux use `source .venv/bin/activate`.
3. **Install dependencies:**
	 ```bash
	 pip install -r requirements.txt
	 ```
4. **Set up your environment:**
	 - Copy `.env.example` to `.env`
	 - Get a Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
	 - Edit `.env` and set:
		 - `GOOGLE_API_KEY=your-key-here`
		 - (optional, but recommended for stability)
			 - `GOOGLE_EMBEDDING_MODEL=models/gemini-embedding-001`
			 - `GOOGLE_CHAT_MODEL=gemini-2.5-flash`

---

## Running the App

**Option 1: Main launcher**
```bash
python main.py
```

**Option 2: Direct Streamlit**
```bash
streamlit run app.py
```

If port 8501 is busy, use another port:
```bash
streamlit run app.py --server.port 8502
```

---

## Using the Q&A Bot

1. Upload a PDF, DOCX or TXT file in the sidebar.
2. Click **Process Document** and wait for successful processing before asking a question.
3. Select an AI personality and enter a question in the chat.
4. Expand **View Sources** immediately after an answer to compare the retrieved passages with the response.

Processing another document or changing the personality clears the displayed chat history. The selected personality changes response style, not the reliability of the underlying evidence. Verify important claims against the original course material.

## Environment Variables

| Variable                | Purpose                                      | Example Value                  |
|-------------------------|----------------------------------------------|-------------------------------|
| GOOGLE_API_KEY          | Your Google Gemini API key                   | `AIza...`                     |
| GOOGLE_EMBEDDING_MODEL  | Embedding model for vector search            | `models/gemini-embedding-001` |
| GOOGLE_CHAT_MODEL       | Chat model for answering questions           | `gemini-2.5-flash`            |

---

## Troubleshooting

- **Embeddings error (404 or NOT_FOUND):**
	- Set `GOOGLE_EMBEDDING_MODEL=models/gemini-embedding-001` in your `.env`.
- **Chat model error (404 or NOT_FOUND):**
	- Set `GOOGLE_CHAT_MODEL=gemini-2.5-flash` in your `.env`.
- **Port already in use:**
	- Use `--server.port 8502` or another free port.
- **API key issues:**
	- Make sure your key is valid and has Gemini API access enabled.

---

## Project Structure

| File / Folder         | Purpose                                      |
|----------------------|----------------------------------------------|
| app.py               | Streamlit web UI                             |
| main.py              | Launcher script                              |
| bot_core.py          | Core RAG logic (loading, embeddings, chains) |
| personalities.py     | AI personality definitions                   |
| requirements.txt     | Python dependencies                          |
| .env.example         | Example environment config                    |
| langchain_6_(rag).py | Optional CLI RAG demo (not used by app)      |

---

## How it works and data privacy

The app loads supported documents, splits their text into chunks, generates Gemini embeddings, stores them in FAISS, retrieves relevant chunks, and passes context to a Gemini chat model through LangChain. Retrieved context can be incomplete, and generated answers may be inaccurate.

Keep your API key in the local `.env` file (see [`.env.example`](.env.example)). Do not upload confidential documents without authorization: document content may be transmitted to the external model provider during embedding and answer generation.

## Credits
- Built with [LangChain](https://github.com/langchain-ai/langchain), [Streamlit](https://streamlit.io/), and [Google Gemini](https://aistudio.google.com/).

---

## License
The original README states MIT, but no standalone LICENSE file is currently present. Confirm licensing with the maintainer before redistribution.
