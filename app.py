from flask import Flask, render_template, request, send_file, jsonify
import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw
import io
import base64
import os

app = Flask(__name__)

QR_TYPES = {
    "url":     {"label": "URL / Link",        "placeholder": "https://example.com"},
    "text":    {"label": "Plain Text",         "placeholder": "Enter any text..."},
    "email":   {"label": "Email Address",      "placeholder": "name@example.com"},
    "phone":   {"label": "Phone Number",       "placeholder": "+1234567890"},
    "wifi":    {"label": "WiFi Credentials",   "placeholder": ""},
    "vcard":   {"label": "Contact Card (vCard)","placeholder": ""},
}


def hex_to_rgb(hex_color):
    """Convert #RRGGBB to (R, G, B) tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def make_qr_image(qr, style, color_dark, color_bg):
    """Generate PIL image — square or circle-dot style."""
    if style == "rounded":
        # Draw circles manually from the QR matrix — works on every qrcode version
        matrix    = qr.get_matrix()
        size      = len(matrix)
        box_size  = qr.box_size
        border    = qr.border
        img_size  = (size + border * 2) * box_size

        fg = hex_to_rgb(color_dark)
        bg = hex_to_rgb(color_bg)

        img  = Image.new("RGB", (img_size, img_size), bg)
        draw = ImageDraw.Draw(img)

        for y, row in enumerate(matrix):
            for x, val in enumerate(row):
                if val:
                    px = (x + border) * box_size
                    py = (y + border) * box_size
                    # Draw filled circle (ellipse) with 1px padding for spacing
                    pad = max(1, box_size // 8)
                    draw.ellipse(
                        [px + pad, py + pad, px + box_size - pad, py + box_size - pad],
                        fill=fg,
                    )
        return img

    # Square (default)
    return qr.make_image(fill_color=color_dark, back_color=color_bg)


def build_qr_data(qr_type, form):
    if qr_type == "url":
        return form.get("content", "")
    elif qr_type == "text":
        return form.get("content", "")
    elif qr_type == "email":
        email   = form.get("content", "")
        subject = form.get("subject", "")
        body    = form.get("body", "")
        return f"mailto:{email}?subject={subject}&body={body}"
    elif qr_type == "phone":
        return f"tel:{form.get('content', '')}"
    elif qr_type == "wifi":
        ssid     = form.get("ssid", "")
        password = form.get("password", "")
        security = form.get("security", "WPA")
        return f"WIFI:T:{security};S:{ssid};P:{password};;"
    elif qr_type == "vcard":
        name    = form.get("name", "")
        phone   = form.get("phone", "")
        email   = form.get("email", "")
        company = form.get("company", "")
        url     = form.get("url", "")
        return (
            f"BEGIN:VCARD\nVERSION:3.0\n"
            f"FN:{name}\nTEL:{phone}\nEMAIL:{email}\n"
            f"ORG:{company}\nURL:{url}\nEND:VCARD"
        )
    return form.get("content", "")


@app.route("/")
def index():
    return render_template("index.html", qr_types=QR_TYPES)


@app.route("/generate", methods=["POST"])
def generate():
    qr_type    = request.form.get("qr_type", "url")
    color_dark = request.form.get("color_dark", "#000000")
    color_bg   = request.form.get("color_bg", "#FFFFFF")
    size       = int(request.form.get("size", 10))
    style      = request.form.get("style", "square")
    fmt        = request.form.get("format", "png")

    data = build_qr_data(qr_type, request.form)
    if not data:
        return jsonify({"error": "No content provided"}), 400

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    if fmt == "svg":
        factory = qrcode.image.svg.SvgImage
        img = qr.make_image(image_factory=factory)
        buf = io.BytesIO()
        img.save(buf)
        buf.seek(0)
        svg_str = buf.read().decode("utf-8")
        return jsonify({"svg": svg_str, "format": "svg"})

    # PNG
    img = make_qr_image(qr, style, color_dark, color_bg)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode("utf-8")
    return jsonify({"image": b64, "format": "png"})


@app.route("/download", methods=["POST"])
def download():
    qr_type    = request.form.get("qr_type", "url")
    color_dark = request.form.get("color_dark", "#000000")
    color_bg   = request.form.get("color_bg", "#FFFFFF")
    size       = int(request.form.get("size", 10))
    style      = request.form.get("style", "square")

    data = build_qr_data(qr_type, request.form)
    if not data:
        return jsonify({"error": "No content provided"}), 400

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = make_qr_image(qr, style, color_dark, color_bg)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png", as_attachment=True, download_name="qrcode.png")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
