from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io
import tempfile

def pdf_to_images(pdf_path: str | Path, dpi: int = 220) -> list[str]:
    """Render each PDF page to a temporary PNG for OCR."""
    document = fitz.open(pdf_path)
    image_paths = []

    try:
        for page_number, page in enumerate(document):
            pixmap = page.get_pixmap(dpi=dpi, alpha=False)
            image_bytes = pixmap.tobytes("png")
            temp = tempfile.NamedTemporaryFile(
                delete=False, suffix=f"_page_{page_number + 1}.png"
            )
            temp.write(image_bytes)
            temp.close()
            image_paths.append(temp.name)
    finally:
        document.close()

    return image_paths
