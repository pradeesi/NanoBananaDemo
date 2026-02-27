import os
import base64
from urllib.request import urlopen
from google import genai
from google.genai import types

def generate_image(base64_image: str, prompt: str, settings: dict) -> str:
    """
    Calls the Google Generate model using google-genai SDK 
    (either via API Key or Vertex AI).
    Takes a base64 string from the webcam (usually prefixed with data:image/jpeg;base64,).
    Returns a new base64 image (the edited version).
    """
    use_vertex = settings.get("use_vertex_ai", False)
    api_key = settings.get("api_key", "")
    model_id = settings.get("model_id", "gemini-3.1-flash-image-preview")

    print(f"Using Vertex AI: {use_vertex}")
    
    try:
        if use_vertex:
            # Requires GOOGLE_APPLICATION_CREDENTIALS to be set in environment
            project = settings.get("gcp_project_id", "")
            location = settings.get("gcp_location", "us-central1")
            
            if not project:
                raise Exception("GCP Project ID is required to use Vertex AI.")
            
            client = genai.Client(vertexai=True, project=project, location=location)
        else:
            if not api_key:
                raise Exception("API Key is required if not using Vertex AI.")
            client = genai.Client(api_key=api_key)

        # Parse data URL into raw base64 and mime type
        mime_type = "image/jpeg"
        if "base64," in base64_image:
            header, base64_image = base64_image.split("base64,")
            if "image/png" in header:
                mime_type = "image/png"

        image_bytes = base64.b64decode(base64_image)
        
        # Based on Gemini SDK Docs, we pass a PIL Image directly 
        from PIL import Image
        import io
        pil_image = Image.open(io.BytesIO(image_bytes))

        print(f"Calling Google GenAI Model: {model_id} with prompt: {prompt}")
        
        # The prompt must be passed as a single string/tuple alongside the image
        response = client.models.generate_content(
            model=model_id,
            contents=[prompt, pil_image]
        )

        generated_base64 = None
        
        parts = []
        if hasattr(response, 'candidates') and response.candidates:
            parts = response.candidates[0].content.parts
        elif hasattr(response, 'parts'):
            parts = response.parts

        # Extract the image from response parts
        for part in parts:
            if part.inline_data is not None:
                img_bytes = part.inline_data.data
                generated_base64 = base64.b64encode(img_bytes).decode("utf-8")
                break
        
        if not generated_base64:
             raise Exception("No image returned by the model.")

        return generated_base64

    except Exception as e:
        print(f"Error calling AI Service: {e}")
        raise e
