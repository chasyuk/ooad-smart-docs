"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.
    """

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr: OcrEngine = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for ext in (".txt", ".md"):
            self.register(ext, TextDocument)
        for ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
            self.register(ext, lambda p: ImageDocument(p, self.ocr))

    def register(self, extension: str, creator: Creator) -> None:
        ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        self._registry[ext] = creator

    def create(self, path: str | Path) -> Document:
        p = Path(path)
        ext = p.suffix.lower()
        creator = self._registry.get(ext)
        if creator is None:
            raise ValueError(f"Unsupported file extension: {ext!r}")
        return creator(p)
