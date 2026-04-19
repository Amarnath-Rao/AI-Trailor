import os
import base64
import io
import time
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

PASSWORD     = os.environ.get("APP_PASSWORD", "spt")

MODELS = [
    "gemini-3.1-flash-image-preview",
    "gemini-2.5-flash-image",
    "gemini-2.0-flash-exp-image-generation",
]

MAX_PX       = 512
JPEG_QUALITY = 72


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        if request.form.get("password", "") != PASSWORD:
            return jsonify({"error": "Incorrect password."}), 401

        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            return jsonify({"error": "GEMINI_API_KEY not set on server."}), 500

        garment_type = request.form.get("garment_type", "garment")
        gender       = request.form.get("gender", "male")

        garment_file = request.files.get("garment_image")
        if not garment_file or garment_file.filename == "":
            return jsonify({"error": "Garment photo is required."}), 400

        person_file  = request.files.get("person_image")
        person_bytes = person_file.read() if person_file and person_file.filename != "" else None

        result = call_gemini(
            api_key       = api_key,
            garment_bytes = garment_file.read(),
            person_bytes  = person_bytes,
            garment_type  = garment_type,
            gender        = gender,
        )

        if result:
            return jsonify({"image": result})
        return jsonify({"error": "No image returned. Try again."}), 500

    except Exception as exc:
        print(f"[ERROR] /generate: {exc}")
        return jsonify({"error": str(exc)}), 500


def _compress(image_bytes: bytes) -> bytes:
    from PIL import Image as PILImage
    img = PILImage.open(io.BytesIO(image_bytes))
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.thumbnail((MAX_PX, MAX_PX), PILImage.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    return buf.getvalue()


# Error codes that mean "this model isn't available to me" → try next model
_SKIP_CODES = ("404", "429", "NOT_FOUND", "RESOURCE_EXHAUSTED",
               "not supported", "free_tier", "quota")

def _should_skip(err_str: str) -> bool:
    return any(code in err_str for code in _SKIP_CODES)


def call_gemini(api_key, garment_bytes, person_bytes=None,
                garment_type="garment", gender="male"):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    g_jpeg = _compress(garment_bytes)

    if person_bytes:
        p_jpeg = _compress(person_bytes)
        prompt = (
            f"Virtual try-on: keep the person's face, body, and pose from Image 1 "
            f"exactly. Replace only their {garment_type} with the one in Image 2. "
            f"Photorealistic result, no text or watermarks."
        )
        contents = [
            prompt,
            types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=p_jpeg)),
            types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=g_jpeg)),
        ]
    else:
        gender_label = "male" if gender == "male" else "female"
        prompt = (
            f"Fashion photo: {gender_label} model wearing this exact {garment_type}. "
            f"Full body, plain studio background, photorealistic, no text."
        )
        contents = [
            prompt,
            types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=g_jpeg)),
        ]

    config = types.GenerateContentConfig(
        response_modalities=["IMAGE", "TEXT"],
    )

    for model in MODELS:
        try:
            print(f"[INFO] Trying model: {model}")
            response = client.models.generate_content(
                model=model, contents=contents, config=config,
            )
            for candidate in response.candidates:
                for part in candidate.content.parts:
                    if hasattr(part, "inline_data") and part.inline_data:
                        img_b64 = base64.b64encode(part.inline_data.data).decode()
                        mime    = part.inline_data.mime_type or "image/png"
                        print(f"[INFO] Success with model: {model}")
                        return f"data:{mime};base64,{img_b64}"

            print(f"[WARN] {model} returned no image, trying next…")

        except Exception as e:
            err_str = str(e)
            if _should_skip(err_str):
                print(f"[WARN] Skipping {model}: {err_str[:120]}")
                time.sleep(1)   # brief pause before next attempt
                continue
            raise  # unknown error — surface it

    return None


if __name__ == "__main__":
    app.run(debug=True, port=5000)