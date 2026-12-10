"""Kaynak sayfayı vurgulu görsel olarak ya da yalnız bir kutusunu kırparak çizer."""

import io
from collections.abc import Sequence
from pathlib import Path

import pypdfium2
from PIL import Image, ImageDraw

from visual_agent.domain.document import Box

_DPI = 130
_POINTS_PER_INCH = 72
_SCALE = _DPI / _POINTS_PER_INCH
_FILL = (255, 214, 0, 80)
_OUTLINE = (214, 158, 0, 255)
_OUTLINE_WIDTH = 3
_CROP_MARGIN = 6
"""Kırpıntının kutu çevresindeki payı (point): kenar çizgisi kesilmesin."""


def _page_image(pdf_path: Path, page: int) -> Image.Image:
    document = pypdfium2.PdfDocument(pdf_path)
    try:
        image: Image.Image = document[page - 1].render(scale=_SCALE).to_pil().convert("RGBA")
    finally:
        document.close()
    return image


def _png(image: Image.Image) -> bytes:
    output = io.BytesIO()
    image.convert("RGB").save(output, format="PNG")
    return output.getvalue()


def render_highlighted_page(pdf_path: Path, page: int, boxes: Sequence[Box]) -> bytes:
    image = _page_image(pdf_path, page)
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for box in boxes:
        if box.page == page:
            draw.rectangle(
                (box.left * _SCALE, box.top * _SCALE, box.right * _SCALE, box.bottom * _SCALE),
                fill=_FILL,
                outline=_OUTLINE,
                width=_OUTLINE_WIDTH,
            )
    return _png(Image.alpha_composite(image, overlay))


def render_cropped_box(pdf_path: Path, box: Box) -> bytes:
    """Sayfanın yalnız bu kutusu, vurgusuz: gizlenen cümlenin yerindeki tablo kırpıntısı (V3 C1)."""
    image = _page_image(pdf_path, box.page)
    bounds = (
        max(0, round((box.left - _CROP_MARGIN) * _SCALE)),
        max(0, round((box.top - _CROP_MARGIN) * _SCALE)),
        min(image.width, round((box.right + _CROP_MARGIN) * _SCALE)),
        min(image.height, round((box.bottom + _CROP_MARGIN) * _SCALE)),
    )
    return _png(image.crop(bounds))
