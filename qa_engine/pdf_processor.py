import os
import pdfplumber
import pypdf
from utils import get_logger, chunk_text, ensure_dir
from vector_store.chroma_client import store_chunks
from config import UPLOAD_FOLDER, CHUNK_SIZE, CHUNK_OVERLAP

logger = get_logger(__name__)


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Tries pdfplumber first, falls back to pypdf.
    """
    full_text = ""

    # Method 1 — pdfplumber
    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            logger.info(f"Extracting {total_pages} pages with pdfplumber...")
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
        logger.info(f"pdfplumber extracted: {len(full_text)} characters")
    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}")

    # Method 2 — fallback to pypdf if pdfplumber got nothing
    if len(full_text.strip()) < 100:
        logger.info("Falling back to pypdf...")
        try:
            reader = pypdf.PdfReader(pdf_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
            logger.info(f"pypdf extracted: {len(full_text)} characters")
        except Exception as e:
            logger.error(f"pypdf also failed: {e}")

    return full_text


def clean_text(text: str) -> str:
    """Cleans extracted text."""
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    cleaned = " ".join(lines)
    logger.info(f"Cleaned text: {len(cleaned)} characters")
    return cleaned


def save_uploaded_pdf(pdf_file, filename: str) -> str:
    """Saves uploaded PDF to uploads folder."""
    ensure_dir(UPLOAD_FOLDER)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    with open(save_path, "wb") as f:
        f.write(pdf_file.read())
    logger.info(f"PDF saved: {save_path}")
    return save_path


def ingest_pdf(pdf_path: str, doc_name: str) -> int:
    """
    Full pipeline: PDF → extract → clean → chunk → ChromaDB
    """
    logger.info(f"Ingesting: {doc_name}")

    # Step 1 — Extract
    raw_text = extract_text_from_pdf(pdf_path)
    logger.info(f"Raw text length: {len(raw_text)} characters")

    if len(raw_text.strip()) < 50:
        logger.warning("Very little text extracted!")
        return 0

    # Step 2 — Clean
    clean = clean_text(raw_text)

    # Step 3 — Chunk with smaller size for better results
    chunks = chunk_text(clean, chunk_size=300, overlap=50)
    logger.info(f"Total chunks: {len(chunks)}")

    if not chunks:
        return 0

    # Step 4 — Delete old version of this doc first
    try:
        from vector_store.chroma_client import delete_document
        delete_document(doc_name)
    except Exception:
        pass

    # Step 5 — Store fresh chunks
    store_chunks(chunks, doc_name)

    logger.info(f"Done: {len(chunks)} chunks stored")
    return len(chunks)