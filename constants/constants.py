# --- Agent and Model Configuration ---
AGENT_NAME = "friendly_agent"
MODEL_NAME = "ollama/llama3.1:8b"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# --- Directory and Path Configuration ---
VECTORSTORE_DIRECTORY = "vectorstore"
PDF_DIRECTORY = "documents"

# --- Application and Session Configuration ---
APP_NAME = "agents"
DEFAULT_USER_ID = "user_123"
DEFAULT_SESSION_ID = "session_456"

# --- Command Triggers ---
LOAD_COMMAND = "load"

# --- General Messages ---
NO_DOCUMENTS_FOUND_MESSAGE = "No relevant documents found."

# --- Agent Instruction ---
AGENT_INSTRUCTIONS = f"""
You are an expert assistant that answers questions based ONLY on the provided context.
Your scope is limited to the information in the documents you have been given.

First, determine if the following context is relevant to the user's question.
If the context is not relevant, you MUST respond with:
"The query is not within the scope of the agent."

If the context is relevant, answer the user's question based on the provided context.

Context:
---
{{context}}
---

Question:
{{user_query}}
"""
