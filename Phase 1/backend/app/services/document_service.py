"""Extract searchable text from supported user supplied study files."""
from pathlib import Path
import io
import re
import subprocess
import tempfile
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree
from html.parser import HTMLParser

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_TEXT_CHARS = 100_000
MAX_OCR_PDF_PAGES = 20
SUPPORTED_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".csv": "text/csv",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".odt": "application/vnd.oasis.opendocument.text",
    ".html": "text/html", ".htm": "text/html",
    ".json": "application/json", ".xml": "application/xml",
    ".rtf": "application/rtf", ".yaml": "application/yaml", ".yml": "application/yaml",
    ".log": "text/plain", ".tex": "application/x-tex", ".sql": "application/sql",
    ".py": "text/x-python", ".java": "text/x-java-source", ".js": "text/javascript",
    ".ts": "text/typescript", ".c": "text/x-c", ".h": "text/x-c", ".cpp": "text/x-c++src",
    ".css": "text/css", ".sh": "text/x-shellscript", ".ini": "text/plain",
}

class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden_depth = 0
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        elif tag in {"p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4"}:
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag in {"p", "div", "li", "tr", "h1", "h2", "h3", "h4"}:
            self.parts.append("\n")
    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)

class DocumentExtractionError(ValueError):
    pass

def extract_text(filename: str, media_type: str, data: bytes) -> str:
    if not data:
        raise DocumentExtractionError("The selected file is empty.")
    if len(data) > MAX_FILE_BYTES:
        raise DocumentExtractionError("Files must be 8 MB or smaller.")
    safe_name = Path(filename).name
    extension = Path(safe_name).suffix.lower()
    expected_type = SUPPORTED_TYPES.get(extension)
    if not expected_type or media_type != expected_type:
        raise DocumentExtractionError("Upload a PDF, image, DOCX, PPTX, ODT, or a supported text, code, data, or markup file. This format is not readable yet.")

    with tempfile.TemporaryDirectory(prefix="ramu-study-file-") as temp:
        if extension in {".txt", ".md", ".csv", ".json", ".xml", ".yaml", ".yml", ".log", ".tex", ".sql", ".py", ".java", ".js", ".ts", ".c", ".h", ".cpp", ".css", ".sh", ".ini"}:
            try:
                text = data.decode("utf-8-sig")[:MAX_TEXT_CHARS].strip()
            except UnicodeDecodeError as exc:
                raise DocumentExtractionError("Text files must use UTF-8 encoding.") from exc
            if not text:
                raise DocumentExtractionError("No readable text was found in this file.")
            return text
        if extension in {".html", ".htm"}:
            try:
                parser = _HTMLText()
                parser.feed(data.decode("utf-8-sig"))
                text = re.sub(r"[ \t]+", " ", "".join(parser.parts))
                text = re.sub(r"\n{3,}", "\n\n", text).strip()[:MAX_TEXT_CHARS]
            except (UnicodeDecodeError, ValueError) as exc:
                raise DocumentExtractionError("HTML files must use UTF-8 encoding.") from exc
            if not text:
                raise DocumentExtractionError("No readable text was found in this HTML file.")
            return text
        if extension == ".rtf":
            try:
                raw = data.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise DocumentExtractionError("RTF files must use UTF-8 encoding.") from exc
            text = re.sub(r"\\'[0-9a-fA-F]{2}", " ", raw)
            text = re.sub(r"\\u(-?\d+)\??", lambda m: chr(int(m.group(1)) % 65536), text)
            text = re.sub(r"\\[a-zA-Z]+-?\d* ?|\\[^a-zA-Z]", " ", text)
            text = re.sub(r"[{}]", " ", text)
            text = re.sub(r"\s+", " ", text).strip()[:MAX_TEXT_CHARS]
            if not text:
                raise DocumentExtractionError("No readable text was found in this RTF file.")
            return text
        if extension in {".docx", ".pptx", ".odt"}:
            try:
                with ZipFile(io.BytesIO(data)) as archive:
                    members = archive.infolist()
                    if sum(member.file_size for member in members) > 24 * 1024 * 1024:
                        raise DocumentExtractionError("This office document expands beyond the 24 MB processing limit.")
                    if extension == ".docx":
                        xml_files = ["word/document.xml"]
                    elif extension == ".pptx":
                        xml_files = [member.filename for member in members
                                     if member.filename.startswith("ppt/slides/slide") and member.filename.endswith(".xml")]
                        xml_files = sorted(xml_files, key=lambda name: int(re.search(r"slide(\d+)\.xml$", name).group(1)) if re.search(r"slide(\d+)\.xml$", name) else 0)[:100]
                    else:
                        xml_files = ["content.xml"]
                    texts = []
                    for xml_file in xml_files:
                        root = ElementTree.fromstring(archive.read(xml_file))
                        texts.extend(node.text or "" for node in root.iter() if node.tag.endswith("}t"))
                        if sum(map(len, texts)) >= MAX_TEXT_CHARS:
                            break
                    text = " ".join(part for part in texts if part).strip()[:MAX_TEXT_CHARS]
            except DocumentExtractionError:
                raise
            except (BadZipFile, KeyError, ElementTree.ParseError, RuntimeError) as exc:
                raise DocumentExtractionError("Could not read this office document. Try saving a new DOCX, PPTX, or ODT file.") from exc
            if not text:
                raise DocumentExtractionError("No readable text was found in this office document.")
            return text
        path = Path(temp) / f"source{extension}"
        path.write_bytes(data)
        if extension == ".pdf":
            try:
                result = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                                        text=True, timeout=25, check=False)
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise DocumentExtractionError("Could not read this PDF. Try a text-based PDF or a smaller file.") from exc
            text = result.stdout[:MAX_TEXT_CHARS].strip()
            if not text:
                # Scanned PDFs have no text layer. OCR their first pages, with bounded time and resources.
                try:
                    prefix = str(Path(temp) / "page")
                    subprocess.run(["pdftoppm", "-f", "1", "-l", str(MAX_OCR_PDF_PAGES), "-r", "130", "-png", str(path), prefix],
                                   capture_output=True, timeout=45, check=True)
                    pages = sorted(Path(temp).glob("page-*.png"))
                    recognized = []
                    for page_number, page in enumerate(pages, 1):
                        result = subprocess.run(["tesseract", str(page), "stdout"], capture_output=True,
                                                text=True, timeout=12, check=False)
                        if result.returncode == 0 and result.stdout.strip():
                            recognized.append(f"[Page {page_number}]\n{result.stdout.strip()}")
                        if sum(map(len, recognized)) >= MAX_TEXT_CHARS:
                            break
                    text = "\n\n".join(recognized)[:MAX_TEXT_CHARS].strip()
                except (OSError, subprocess.SubprocessError) as exc:
                    raise DocumentExtractionError("Could not OCR this scanned PDF. Try a searchable PDF or page images.") from exc
            if not text:
                raise DocumentExtractionError("No readable text was found in this PDF.")
            return text

        try:
            result = subprocess.run(["tesseract", str(path), "stdout"], capture_output=True,
                                    text=True, timeout=20, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise DocumentExtractionError("Could not read this image. Try a clear PNG, JPG, or WEBP image.") from exc
        text = result.stdout[:MAX_TEXT_CHARS].strip()
        if result.returncode != 0 or not text:
            raise DocumentExtractionError("No readable text was found in this image.")
        return text
