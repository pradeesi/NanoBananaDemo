from PIL import Image, ImageDraw, ImageFont
import io
import base64
import os

def check_image_size(image_bytes):
    # Logging the image size to make sure it's valid
    size_kb = len(image_bytes) / 1024
    print(f"Processing image, size: {size_kb:.2f} KB")

def process_and_watermark_image(base64_image: str) -> str:
    """
    Takes a base64 string of the edited image from NanoBanana,
    overlays the 'Google Cloud' watermark, and returns
    the final base64 image ready to be sent to UI.
    """
    try:
        # Strip data URL scheme if present
        if "base64," in base64_image:
            base64_image = base64_image.split("base64,")[1]
            
        img_data = base64.b64decode(base64_image)
        check_image_size(img_data)
        image = Image.open(io.BytesIO(img_data)).convert("RGBA")
        
        # Overlay watermark
        # Create a transparent layer for the watermark
        txt_layer = Image.new('RGBA', image.size, (255,255,255,0))
        d = ImageDraw.Draw(txt_layer)
        
        # Calculate a nice font size based on image width
        font_size = int(image.width * 0.03) 
        try:
            # Try to load a nice font if available on linux/mac, otherwise default
            # Arial is usually available or mapped. We'll use default if missing
            font = ImageFont.truetype("Arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()
            
        # Draw "Google Cloud" shadow for depth
        margin = int(image.width * 0.02)
        shadow_offset = 2
        d.text((margin + shadow_offset, margin + shadow_offset), "Google Cloud", font=font, fill=(0,0,0,60))
        d.text((margin, margin), "Google Cloud", font=font, fill=(255,255,255,100)) # dull translucent white
        
        # Composite
        watermarked_img = Image.alpha_composite(image, txt_layer)
        watermarked_img = watermarked_img.convert("RGB") # Drop alpha to save as JPEG/PNG
        
        # Save back to base64
        buffered = io.BytesIO()
        watermarked_img.save(buffered, format="JPEG", quality=95)
        encoded_string = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        return encoded_string

    except Exception as e:
        print(f"Error watermarking image: {e}")
        return base64_image # Return original if something goes wrong
