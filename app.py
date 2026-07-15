import os
import uuid
from flask import Flask, request, send_file, jsonify
import fontforge

app = Flask(__name__)


def make_bold(input_path, output_path):
    font = fontforge.open(input_path)
    font.selection.all()
    font.changeWeight(30, "auto", 0, 0, "auto")
    font.familyname = font.familyname + " Bold"
    font.fontname = font.fontname.replace(" ", "") + "-Bold"
    font.fullname = font.fullname + " Bold"
    font.appendSFNTName("English (US)", "SubFamily", "Bold")
    font.os2_weight = 700
    font.generate(output_path)
    font.close()


def make_italic(input_path, output_path):
    font = fontforge.open(input_path)
    font.selection.all()
    font.italicangle = -12
    for glyph in font.selection.byGlyphs:
        glyph.transform((1, 0, 0.22, 1, 0, 0))
    font.familyname = font.familyname + " Italic"
    font.fontname = font.fontname.replace(" ", "") + "-Italic"
    font.fullname = font.fullname + " Italic"
    font.appendSFNTName("English (US)", "SubFamily", "Italic")
    font.generate(output_path)
    font.close()


def make_bold_italic(input_path, output_path):
    font = fontforge.open(input_path)
    font.selection.all()
    font.changeWeight(30, "auto", 0, 0, "auto")
    font.italicangle = -12
    for glyph in font.selection.byGlyphs:
        glyph.transform((1, 0, 0.22, 1, 0, 0))
    font.familyname = font.familyname + " Bold Italic"
    font.fontname = font.fontname.replace(" ", "") + "-BoldItalic"
    font.fullname = font.fullname + " Bold Italic"
    font.appendSFNTName("English (US)", "SubFamily", "Bold Italic")
    font.os2_weight = 700
    font.generate(output_path)
    font.close()


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/process", methods=["POST"])
def process():
    if "font" not in request.files:
        return jsonify({"error": "no font file uploaded (expected field name 'font')"}), 400

    style = request.form.get("style", "bold")
    if style not in ("bold", "italic", "bolditalic"):
        return jsonify({"error": "style must be 'bold', 'italic', or 'bolditalic'"}), 400

    upload = request.files["font"]
    ext = os.path.splitext(upload.filename)[1] or ".ttf"
    work_id = uuid.uuid4().hex
    input_path = f"/tmp/{work_id}_in{ext}"
    output_path = f"/tmp/{work_id}_out{ext}"
    upload.save(input_path)

    try:
        if style == "bold":
            make_bold(input_path, output_path)
        elif style == "italic":
            make_italic(input_path, output_path)
        else:
            make_bold_italic(input_path, output_path)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return send_file(output_path, as_attachment=True, download_name=f"font-{style}{ext}")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
