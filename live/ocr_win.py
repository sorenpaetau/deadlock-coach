"""Thin wrapper around Windows' built-in OCR (Windows.Media.Ocr) for Python.

Needs: pip install winrt-runtime winrt-Windows.Media.Ocr winrt-Windows.Graphics.Imaging
       winrt-Windows.Storage.Streams winrt-Windows.Foundation winrt-Windows.Foundation.Collections
       winrt-Windows.Globalization
Uses the OCR language of the Windows user profile (en-US here). No system install needed.
"""
import asyncio

from PIL import Image

from winrt.windows.media.ocr import OcrEngine
from winrt.windows.graphics.imaging import SoftwareBitmap, BitmapPixelFormat, BitmapAlphaMode
from winrt.windows.storage.streams import DataWriter

_ENGINE = None


def engine():
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = OcrEngine.try_create_from_user_profile_languages()
    return _ENGINE


def _to_bitmap(im):
    im = im.convert('RGBA')
    w = DataWriter()
    w.write_bytes(bytearray(im.tobytes('raw', 'BGRA')))
    return SoftwareBitmap.create_copy_from_buffer(w.detach_buffer(), BitmapPixelFormat.BGRA8,
                                                  im.width, im.height, BitmapAlphaMode.PREMULTIPLIED)


def _prep(im, scale, pad):
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if pad:
        bg = Image.new('RGB', (im.width + 2 * pad, im.height + 2 * pad), im.getpixel((0, 0)))
        bg.paste(im.convert('RGB'), (pad, pad))
        im = bg
    return im


async def _run(images, scale, pad, words):
    eng = engine()
    out = []
    for im in images:
        r = await eng.recognize_async(_to_bitmap(_prep(im, scale, pad)))
        if words:
            lines = []
            for ln in r.lines:
                lines.append({'text': ln.text, 'words': [
                    {'text': w.text,
                     'x': (w.bounding_rect.x - pad) / scale, 'y': (w.bounding_rect.y - pad) / scale,
                     'w': w.bounding_rect.width / scale, 'h': w.bounding_rect.height / scale}
                    for w in ln.words]})
            out.append(lines)
        else:
            out.append(' '.join(ln.text for ln in r.lines))
    return out


def ocr_many(images, scale=3, pad=12, words=False):
    """OCR a list of PIL images. Returns a list of strings (lines joined by spaces), or with words=True a list
    of [{'text', 'words': [{'text', 'x', 'y', 'w', 'h'}]}] in the input image's pixel coordinates."""
    return asyncio.run(_run(images, scale, pad, words))


def ocr(image, scale=3, pad=12, words=False):
    return ocr_many([image], scale, pad, words)[0]
