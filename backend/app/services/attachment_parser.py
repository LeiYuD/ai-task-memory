import os
import tempfile
import pdfplumber
from docx import Document
from openpyxl import load_workbook

MAX_CHARS = 4000
ALLOWED_EXT = {".pdf", ".docx", ".xlsx"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


def parse_attachment_bytes(filename: str, data: bytes) -> dict:
    """从附件二进制解析文本。不抛异常，失败返回 ok=False。"""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXT:
        return {
            "ok": False,
            "filename": filename,
            "reason": f"unsupported: {ext}",
            "text": "",
        }
    if len(data) > MAX_FILE_SIZE:
        return {
            "ok": False,
            "filename": filename,
            "reason": "file too large",
            "text": "",
        }

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as f:
            f.write(data)
            tmp_path = f.name

        if ext == ".pdf":
            text = _parse_pdf(tmp_path)
        elif ext == ".docx":
            text = _parse_docx(tmp_path)
        else:
            text = _parse_xlsx(tmp_path)

        return {
            "ok": True,
            "filename": filename,
            "reason": "",
            "text": text[:MAX_CHARS],
        }
    except Exception as e:
        return {"ok": False, "filename": filename, "reason": str(e), "text": ""}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def _parse_pdf(path: str) -> str:
    with pdfplumber.open(path) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages[:10])


def _parse_docx(path: str) -> str:
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def _parse_xlsx(path: str) -> str:
    wb = load_workbook(path, data_only=True, read_only=True)
    lines = []
    for ws in wb.worksheets[:3]:
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) for c in row if c is not None]
            if cells:
                lines.append(" | ".join(cells))
    return "\n".join(lines)
