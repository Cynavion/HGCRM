"""TOTP helpers (pyotp) + inline-SVG QR rendering (qrcode, no image lib)."""
import pyotp
import qrcode
from django.conf import settings
from django.utils.safestring import mark_safe


def make_secret():
    """A fresh base32 TOTP secret."""
    return pyotp.random_base32()


def provisioning_uri(user, secret):
    """otpauth:// URI for the authenticator app (QR + manual entry)."""
    return pyotp.TOTP(secret).provisioning_uri(
        name=user.get_username(),
        issuer_name=getattr(settings, 'OTP_ISSUER', 'HGCRM'),
    )


def verify(secret, code):
    """True if `code` is valid for `secret` (±1 step / 30s clock skew)."""
    if not secret or not code:
        return False
    try:
        return pyotp.TOTP(secret).verify(code.strip(), valid_window=1)
    except Exception:
        return False


def qr_svg(uri):
    """Render `uri` as an inline SVG QR code, built from qrcode's boolean matrix.

    Uses only qrcode core (no Pillow/lxml): one <rect> per dark module over a
    white quiet-zone background. Returned mark_safe for direct template embedding.
    """
    qr = qrcode.QRCode(border=2, box_size=1)
    qr.add_data(uri)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)

    rects = [
        f'<rect x="{x}" y="{y}" width="1" height="1"/>'
        for y, row in enumerate(matrix)
        for x, dark in enumerate(row)
        if dark
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" '
        f'shape-rendering="crispEdges" role="img" aria-label="QR-Code">'
        f'<rect width="{n}" height="{n}" fill="#ffffff"/>'
        f'<g fill="#000000">{"".join(rects)}</g>'
        f'</svg>'
    )
    return mark_safe(svg)
