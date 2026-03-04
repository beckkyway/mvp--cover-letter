import io
import os
import re

import pdfplumber
from docx import Document


class ResumeParser:
    def extract_text(self, file_bytes: bytes, filename: str) -> str:
        extension = os.path.splitext(filename.lower())[1]

        if extension == ".pdf":
            text = self._extract_pdf(file_bytes)
        elif extension == ".docx":
            text = self._extract_docx(file_bytes)
        else:
            raise ValueError("Unsupported file format. Please upload PDF or DOCX.")

        normalized_text = self._normalize_text(text)
        if not normalized_text:
            raise ValueError("Could not extract text from resume. Please upload a readable file.")

        return normalized_text

    def _extract_pdf(self, file_bytes: bytes) -> str:
        chunks: list[str] = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    chunks.append(page_text)

        return "\n".join(chunks)

    def _extract_docx(self, file_bytes: bytes) -> str:
        document = Document(io.BytesIO(file_bytes))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        return "\n".join(paragraphs)

    def _normalize_text(self, text: str) -> str:
        # Keep line structure but remove excessive whitespace noise.
        lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
        lines = [line for line in lines if line]
        return "\n".join(lines).strip()
