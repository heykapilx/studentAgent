import streamlit as st
from qa_engine.pdf_processor import (
    save_uploaded_pdf,
    ingest_pdf
)
from qa_engine.rag_pipeline import answer_question


def show_qa():

    st.title("Notes Q&A")
    st.markdown("Upload PDF notes and ask questions")
    st.markdown("---")

    # ── Upload Section ──────────────────────
    st.markdown("## Upload Notes")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button(
            "Process PDF",
            use_container_width=True
        ):

            with st.spinner("Processing PDF..."):

                pdf_path = save_uploaded_pdf(
                    uploaded_file,
                    uploaded_file.name
                )

                document_name = uploaded_file.name.replace(
                    ".pdf",
                    ""
                )

                chunk_count = ingest_pdf(
                    pdf_path,
                    document_name
                )

            st.success(
                f"PDF processed successfully. "
                f"{chunk_count} chunks stored."
            )

    st.markdown("---")

    # ── Session State ───────────────────────
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # ── Display Chat History ────────────────
    if st.session_state["chat_history"]:

        st.markdown("## Chat History")

        for index, item in enumerate(
            st.session_state["chat_history"]
        ):

            st.markdown(
                f"**You:** {item['question']}"
            )

            st.markdown(
                f"**AI:** {item['answer']}"
            )

            if item.get("sources"):

                with st.expander(
                    f"Sources for Question {index + 1}"
                ):

                    for source_index, chunk in enumerate(
                        item["sources"]
                    ):

                        st.markdown(
                            f"### Chunk {source_index + 1}"
                        )

                        st.write(chunk)
                        st.markdown("---")

        st.markdown("---")

    else:
        st.info(
            "No chat history available. "
            "Upload a PDF and ask a question."
        )

    # ── Question Input ──────────────────────
    st.markdown("## Ask a Question")

    question = st.text_input(
        "Enter your question",
        placeholder="Ask something from your notes..."
    )

    col1, col2 = st.columns(2)

    with col1:

        ask_clicked = st.button(
            "Get Answer",
            use_container_width=True
        )

    with col2:

        clear_clicked = st.button(
            "Clear History",
            use_container_width=True
        )

    # ── Clear History ───────────────────────
    if clear_clicked:

        st.session_state["chat_history"] = []
        st.rerun()

    # ── Generate Answer ─────────────────────
    if ask_clicked:

        if not question.strip():

            st.warning("Please enter a question.")
            return

        with st.spinner("Searching notes..."):

            result = answer_question(question)

        st.session_state["chat_history"].append(
            {
                "question": question,
                "answer": result["answer"],
                "sources": result.get("sources", [])
            }
        )

        st.rerun()