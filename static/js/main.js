document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const video = document.getElementById('webcam');
    const canvas = document.getElementById('canvas');
    const captureBtn = document.getElementById('capture-btn');
    const retakeBtn = document.getElementById('retake-btn');
    const generateBtn = document.getElementById('generate-btn');
    const restartBtn = document.getElementById('restart-btn');
    const capturedPreview = document.getElementById('captured-preview');
    const finalImage = document.getElementById('final-image');
    const customPromptInput = document.getElementById('custom-prompt');
    const qrCodeContainer = document.getElementById('qrcode');
    
    // Steps
    const captureStep = document.getElementById('capture-step');
    const promptStep = document.getElementById('prompt-step');
    const loadingStep = document.getElementById('loading-step');
    const resultStep = document.getElementById('result-step');

    // State
    let capturedBase64 = null;
    let selectedPromptText = null;
    let qrCodeObj = null;

    // Camera Init
    async function initCamera() {
        try {
            const preferredCameraId = document.getElementById('active-camera-setting').value;
            const constraints = {
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 960 },
                    facingMode: "user"
                }
            };

            if (preferredCameraId && preferredCameraId !== 'default') {
                constraints.video.deviceId = { exact: preferredCameraId };
            }

            const stream = await navigator.mediaDevices.getUserMedia(constraints);
            video.srcObject = stream;
        } catch (err) {
            console.error("Error accessing webcam: ", err);
            alert("Could not access webcam. Please allow permissions and ensure a camera is connected.");
        }
    }

    // Initialize logic
    initCamera();

    // Switch step utility
    function showStep(stepElement) {
        document.querySelectorAll('.glass-panel').forEach(el => {
            el.classList.remove('active-step');
            el.classList.add('hidden');
        });
        stepElement.classList.remove('hidden');
        // Trigger reflow for animation
        void stepElement.offsetWidth;
        stepElement.classList.add('active-step');
    }

    // Capture Photo
    captureBtn.addEventListener('click', () => {
        const context = canvas.getContext('2d');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        // Note: IF we want the image to be mirrored in generation matching the local display, 
        // we flip the context before drawing:
        context.translate(canvas.width, 0);
        context.scale(-1, 1);
        
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        capturedBase64 = canvas.toDataURL('image/jpeg', 0.9);
        capturedPreview.src = capturedBase64;
        
        showStep(promptStep);
    });

    // Retake Photo
    retakeBtn.addEventListener('click', () => {
        capturedBase64 = null;
        showStep(captureStep);
    });

    // Check generate capability
    function checkGenerateAbility() {
        const hasPrompt = selectedPromptText || customPromptInput.value.trim().length > 0;
        generateBtn.disabled = !hasPrompt;
    }

    // Select chip via globally appended function
    window.selectPrompt = function(element) {
        document.querySelectorAll('.prompt-chip').forEach(el => el.classList.remove('selected'));
        element.classList.add('selected');
        selectedPromptText = element.innerText.trim();
        customPromptInput.value = ''; // clear custom
        checkGenerateAbility();
    };

    customPromptInput.addEventListener('input', () => {
        if (customPromptInput.value.trim().length > 0) {
            document.querySelectorAll('.prompt-chip').forEach(el => el.classList.remove('selected'));
            selectedPromptText = null;
        }
        checkGenerateAbility();
    });

    // Generate Request
    generateBtn.addEventListener('click', async () => {
        const finalPrompt = selectedPromptText || customPromptInput.value.trim();
        showStep(loadingStep);

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    image: capturedBase64,
                    prompt: finalPrompt
                })
            });

            const data = await response.json();

            if (data.status === 'success') {
                finalImage.src = data.image; // Display immediately from response
                
                // Clear old QR code
                qrCodeContainer.innerHTML = '';
                
                // Construct download URL pointing to backend memory latest
                const hostUrl = window.location.protocol + "//" + window.location.host;
                const downloadUrl = hostUrl + "/api/latest_image";
                
                // Generate new QR code mapping to download link
                qrCodeObj = new QRCode(qrCodeContainer, {
                    text: downloadUrl,
                    width: 150,
                    height: 150,
                    colorDark : "#000000",
                    colorLight : "#ffffff",
                    correctLevel : QRCode.CorrectLevel.H
                });
                
                showStep(resultStep);
            } else {
                throw new Error(data.message || "Failed to generate image.");
            }
        } catch (error) {
            console.error(error);
            alert("Apologies, an error occurred during generation: " + error.message);
            showStep(promptStep); // fallback
        }
    });

    // Restart
    restartBtn.addEventListener('click', () => {
        capturedBase64 = null;
        selectedPromptText = null;
        customPromptInput.value = '';
        document.querySelectorAll('.prompt-chip').forEach(el => el.classList.remove('selected'));
        generateBtn.disabled = true;
        showStep(captureStep);
    });
});
