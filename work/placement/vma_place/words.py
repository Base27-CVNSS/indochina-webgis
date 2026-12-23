"""The general text reader (PaddleOCR, PP-OCRv5 mobile, frozen), shared by the modules strip_text, margin and
diagram."""

from __future__ import annotations

_R = None


def reader():
    global _R
    if _R is None:
        from paddleocr import PaddleOCR

        _R = PaddleOCR(
            text_detection_model_name="PP-OCRv5_mobile_det",
            text_recognition_model_name="PP-OCRv5_mobile_rec",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
        )
    return _R


def page(im) -> dict:
    """Every line of text in a picture, with its box and score."""
    import numpy as np

    r = reader().predict(np.asarray(im.convert("RGB")))[0]
    return {
        "lines": [str(t) for t in r["rec_texts"]],
        "boxes": [[int(v) for v in b] for b in r["rec_boxes"]],
        "scores": [round(float(x), 3) for x in r["rec_scores"]],
        "width": im.width,
        "height": im.height,
    }


def small(c) -> str:
    """The text of one small box, three times enlarged on a pale border."""
    import numpy as np
    from PIL import Image

    im = Image.fromarray(c).resize((c.shape[1] * 3, c.shape[0] * 3), Image.LANCZOS)
    return " ".join(
        reader().predict(np.pad(np.asarray(im), ((30, 30), (30, 30), (0, 0)), constant_values=240))[0]["rec_texts"]
    )
