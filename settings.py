import json
import os

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "prompts": [
        "A hyper-realistic family enjoying Iftar under a crescent moon, cinematic lighting.",
        "A peaceful modern majlis during Ramadan night, golden lanterns, high details.",
        "A beautiful glowing lantern with dates on an elegant metallic platter.",
        "A serene mosque silhouetted against a breathtaking twilight Ramadan sky.",
        "A joyful kids gathering playing with fanoos on the streets of old Dubai.",
        "Ethereal Ramadan greetings with glowing starry sky over the Palm Jumeirah.",
        "A delicious modern feast of traditional Arabic food, soft studio lighting.",
        "A festive night bazaar in UAE decorated with sparkling fairy lights."
    ],
    "model_id": "gemini-3.1-flash-image-preview", # Default to Nano Banana 2
    "api_key": "",
    "use_vertex_ai": False, # If true, relies on service account credentials
    "gcp_project_id": "",
    "gcp_location": "us-central1",
    "camera_id": "default"
}

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS
    
    try:
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            # Merge defaults for any missing keys
            for key in DEFAULT_SETTINGS:
                if key not in data:
                    data[key] = DEFAULT_SETTINGS[key]
            return data
    except Exception as e:
        print(f"Error loading settings: {e}")
        return DEFAULT_SETTINGS

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving settings: {e}")
        return False
