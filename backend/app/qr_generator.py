"""
QR code generator for audit receipts.

Generates a QR code encoding receipt metadata (id, hash, timestamp)
as a JSON payload. Saved as SVG to backend/static/qr/ (avoiding Pillow dependency on Py3.14).
"""

import qrcode
import qrcode.image.svg
import json
import os
from datetime import datetime


QR_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "qr")


def ensure_qr_dir():
    """Create QR output directory if it doesn't exist."""
    os.makedirs(QR_DIR, exist_ok=True)


def generate_qr(receipt_id: int, receipt_hash: str, timestamp: datetime) -> str:
    """
    Generate a QR code SVG for a receipt.
    Returns the relative path to the generated file.
    """
    ensure_qr_dir()

    payload = json.dumps({
        "receipt_id": receipt_id,
        "hash": receipt_hash,
        "timestamp": timestamp.isoformat(),
    })

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4,
        image_factory=qrcode.image.svg.SvgImage
    )
    qr.add_data(payload)
    qr.make(fit=True)

    img = qr.make_image()

    filename = f"receipt_{receipt_id}.svg"
    filepath = os.path.join(QR_DIR, filename)
    img.save(filepath)

    return f"/static/qr/{filename}"
