from openai import OpenAI
from vector_store.chroma_client import search_chunks
from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    LLM_MODEL,
    TOP_K_RESULTS
)
from utils import get_logger

logger = get_logger(__name__)


# ── OpenRouter LLM Client ─────────────────────
def get_llm_client() -> OpenAI:
    """
    Creates and returns an OpenRouter LLM client.
    OpenRouter uses OpenAI compatible API so we
    use the OpenAI client directly.
    """
    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL
    )
    return client


# ── Build Prompt ──────────────────────────────
def build_prompt(question: str, context_chunks: list[str]) -> str:
    """
    Builds the final prompt by combining retrieved
    context chunks with the student's question.

    Args:
        question:       Student's question
        context_chunks: Relevant chunks from ChromaDB

    Returns:
        Complete prompt string for the LLM
    """
    # Join all chunks into one context block
    context = "\n\n".join(context_chunks)

    prompt = f"""You are a helpful study assistant for students.
Use ONLY the context below to answer the question.
If the answer is not in the context, say "I couldn't find this in your notes."

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""

    return prompt


# ── Ask LLM ───────────────────────────────────
def ask_llm(prompt: str) -> str:
    """
    Sends prompt to OpenRouter and returns the answer.

    Args:
        prompt: Complete prompt with context and question

    Returns:
        LLM generated answer as string
    """
    client = get_llm_client()

    logger.info(f"Sending prompt to LLM: {LLM_MODEL}")

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=1000,
        temperature=0.3   # lower = more focused answers
    )

    answer = response.choices[0].message.content
    logger.info("LLM response received")
    return answer


# ── Full RAG Pipeline ─────────────────────────
def answer_question(question: str) -> dict:
    """
    Full RAG pipeline from question to answer.

    Steps:
        1. Search ChromaDB for relevant chunks
        2. Build prompt with context
        3. Send to LLM
        4. Return answer + sources

    Args:
        question: Student's question

    Returns:
        Dictionary with answer and source chunks
    """
    logger.info(f"Processing question: {question}")

    # Step 1 — Retrieve relevant chunks
    chunks = search_chunks(question, top_k=TOP_K_RESULTS)

    if not chunks:
        return {
            "answer": "No relevant notes found. Please upload a PDF first.",
            "sources": []
        }

    # Step 2 — Build prompt
    prompt = build_prompt(question, chunks)

    # Step 3 — Get answer from LLM
    answer = ask_llm(prompt)

    # Step 4 — Return result
    return {
        "answer": answer,
        "sources": chunks
    }


if __name__ == "__main__":
    print("Testing RAG Pipeline...")
    print("=" * 50)

    question = "What is photosynthesis?"
    result = answer_question(question)

    print(f"\nQuestion: {question}")
    print(f"\nAnswer:\n{result['answer']}")
    print(f"\nSources used: {len(result['sources'])} chunks")
    print("\nRAG Pipeline test passed ✓")