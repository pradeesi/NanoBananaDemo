# NanoBanana Ramadan Iftaar Event Image Generator

This is a premium, modern web application designed for the "NanoBanana" demo at the Google Cloud Ramadan Iftaar Event. The application allows attendees to capture images via a webcam, choose a culturally-appropriate prompt, and uses Google GenAI (Gemini Image models) to generate a customized, watermarked memory they can download directly to their phones via a QR code.

## Key Features
- **Premium Glassmorphism UI:** Stunning dark-mode interface with a starry mesh-gradient design and smooth step animations.
- **Dynamic Image Generation:** Integrates out-of-the-box with `gemini-3.1-flash-image-preview` (Nano Banana 2), `gemini-3-pro-image-preview` (Nano Banana Pro), and `gemini-2.5-flash-image` (Nano Banana).
- **Admin Configuration (`/settings`):** Easily tweak models, initial prompts, camera selection, and API Key info directly via the UI (gear icon in the top right).
- **Auto-Watermarking:** Stitches "Google Cloud" onto every picture via Python Pillow logic.
- **QR Code State Management:** Generated images are temporarily cached directly in memory so attendees can easily download their unique image onto their own mobile device before the next person arrives.

## Prerequisites
- **Python 3.10+**
- **Google GenAI access:** Either an API key or an active GCP Service Account with Vertex AI enabled.

## Running Locally

1. Create and activate a Virtual Environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Install Dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the App:
   ```bash
   python app.py
   ```
4. Access via Browser: Setup configurations by visting `http://localhost:8080/settings`.

---

## Deployment to Google Cloud Run

The application includes a `Dockerfile` pre-configured to handle Python imaging (`libglib2.0`, `libsm6`, etc.) and start a Gunicorn server.

### 1. Build & Push Your Container

Use Google Cloud Build to package the docker image securely into the Artifact Registry:

```bash
gcloud builds submit --tag gcr.io/[YOUR_PROJECT_ID]/nanobanana-ramadan
```

### 2. Deploy to Cloud Run

You can choose to authenticate the application through two methods using Environment Variables.

#### Option A: Using simply an API Key
If you prefer to bypass Vertex AI and use simple API Keys:

```bash
gcloud run deploy nanobanana-ramadan \
   --image gcr.io/[YOUR_PROJECT_ID]/nanobanana-ramadan \
   --port 8080 \
   --allow-unauthenticated \
   --set-env-vars="API_KEY=YOUR_GEMINI_API_KEY"
```
*Note: Ensure the `/settings` page has the "Use Vertex AI" slider disabled on your running instance.*

#### Option B: Using Vertex AI (Recommended for Enterprise)

If deploying inside a GCP environment with access to Vertex AI endpoints, you should associate a Service Account with the Cloud Run instance that has the `Vertex AI User` role.

Deploy using an attached service account:
```bash
gcloud run deploy nanobanana-ramadan \
   --image gcr.io/[YOUR_PROJECT_ID]/nanobanana-ramadan \
   --port 8080 \
   --allow-unauthenticated \
   --service-account="your-vertex-sa@[YOUR_PROJECT_ID].iam.gserviceaccount.com" \
   --set-env-vars="GCP_PROJECT_ID=[YOUR_PROJECT_ID],GCP_LOCATION=us-central1"
```
*Note: Navigate to the `/settings` page on your published URL and ensure "Use Vertex AI" is ticked ON.*

### Scaling Note
The `app.py` is configured with a single-session dictionary memory block (`session_data`). This ensures that only the *most recently generated image* is served to the QR code endpoint without permanently persisting to disk. For a high-traffic production system utilizing *multiple concurrent instances/users*, this state would need to be moved to a shared store like Redis. However, for a single kiosk event demo, Cloud Run concurrency handles this setup beautifully out of the box with `max-instances=1`.
