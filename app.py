from flask import Flask, render_template, request, jsonify, make_response
from settings import load_settings, save_settings
from services.ai_service import generate_image
from services.image_service import process_and_watermark_image
import base64

app = Flask(__name__)

# Single-session memory for the latest generated image
# Dictionary to store the generated image locally in memory for the QR route.
session_data = {
    "latest_image": None
}

@app.route("/", methods=["GET"])
def index():
    settings = load_settings()
    prompts = settings.get("prompts", [])
    active_camera = settings.get("camera_id", "default")
    return render_template("index.html", prompts=prompts, active_camera=active_camera)

@app.route("/settings", methods=["GET"])
def settings_page():
    settings = load_settings()
    return render_template("settings.html", settings=settings)

@app.route("/api/settings", methods=["POST"])
def update_settings():
    try:
        data = request.json
        settings = load_settings()
        
        # Merge new data into old settings
        for key, value in data.items():
            settings[key] = value
            
        success = save_settings(settings)
        if success:
            return jsonify({"status": "success", "message": "Settings updated"}), 200
        else:
            return jsonify({"status": "error", "message": "Failed to save settings"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        data = request.json
        base64_image = data.get("image")
        prompt = data.get("prompt")

        if not base64_image or not prompt:
            return jsonify({"status": "error", "message": "Missing image or prompt"}), 400

        settings = load_settings()
        
        # 1. Call AI Service to generate/edit the image
        # This will return a base64 string
        generated_b64 = generate_image(base64_image, prompt, settings)

        # 2. Add Google Cloud watermark
        watermarked_b64 = process_and_watermark_image(generated_b64)

        # 3. Store the final watermarked image in session memory for QR code route
        session_data["latest_image"] = watermarked_b64

        return jsonify({
            "status": "success", 
            "image": "data:image/jpeg;base64," + watermarked_b64
        }), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/latest_image", methods=["GET"])
def get_latest_image():
    """
    This route serves the single latest generated image directly.
    When a user scans a QR code, it points here to easily download on their phone.
    """
    if not session_data["latest_image"]:
        return "No image generated yet.", 404

    # Decode base64 to raw bytes
    try:
        raw_b64 = session_data["latest_image"]
        
        # Strip data scheme prefix if it got saved accidentally
        if "base64," in raw_b64:
            raw_b64 = raw_b64.split("base64,")[1]
            
        img_bytes = base64.b64decode(raw_b64)
        
        response = make_response(img_bytes)
        response.headers.set("Content-Type", "image/jpeg")
        # Ensure it prompts download on mobile
        response.headers.set("Content-Disposition", "attachment", filename="GoogleCloud_Ramadan_NanoBanana.jpeg")
        return response
    except Exception as e:
        return f"Error loading image: {e}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
