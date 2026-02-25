document.addEventListener('DOMContentLoaded', () => {
    const videoFeed = document.getElementById('video-feed');
    const webcamBtn = document.getElementById('webcam-btn');
    const uploadBtn = document.getElementById('upload-btn');
    const fileInput = document.getElementById('file-input');
    const driftAlert = document.getElementById('drift-alert');
    const driftStatusText = document.getElementById('drift-status');
    const offsetValText = document.getElementById('offset-val');
    const fpsValText = document.getElementById('fps-val');
    const systemStatus = document.getElementById('system-status');

    let isStreaming = false;

    function startWebcam() {
        videoFeed.src = "/video_feed";
        systemStatus.innerText = "System Active";
        systemStatus.style.color = "var(--accent-green)";
        isStreaming = true;
    }

    webcamBtn.addEventListener('click', () => {
        webcamBtn.classList.add('active');
        uploadBtn.classList.remove('active');
        startWebcam();
    });

    uploadBtn.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', async (e) => {
        if (e.target.files.length > 0) {
            const file = e.target.files[0];
            const formData = new FormData();
            formData.append('file', file);

            systemStatus.innerText = "Uploading...";
            
            try {
                const response = await fetch('/process-video', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                
                videoFeed.src = data.feed_url;
                uploadBtn.classList.add('active');
                webcamBtn.classList.remove('active');
                systemStatus.innerText = "Processing Video";
                systemStatus.style.color = "var(--accent-blue)";
            } catch (err) {
                console.error("Upload failed", err);
                systemStatus.innerText = "Error Occurred";
                systemStatus.style.color = "var(--accent-red)";
            }
        }
    });

    // Simulated Telemetry Update (Normally would use WebSockets or SSE)
    // For this prototype, we'll simulate the text updates based on a timer
    // since the visual feed already contains the overlays.
    setInterval(() => {
        if (!isStreaming && videoFeed.src === "") return;

        // In a real ADAS, these would come from a JSON endpoint
        // here we just simulate some variance around the visual data
        const currentFPS = Math.floor(Math.random() * 5) + 25;
        fpsValText.innerText = currentFPS;

        // Note: Real drift status is baked into the video stream for this prototype
        // because streaming video + JSON separately often leads to sync issues.
        // We'll simulate some dashboard movement for effect.
    }, 1000);

    // Initial Start
    // startWebcam();
});
