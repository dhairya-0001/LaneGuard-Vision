<<<<<<< HEAD
# LaneGuard Vision 🛡️
### Lane Detection & Lane Departure Warning System (ADAS Prototype)

## 🚀 Live Demo

[Click here to view the live project](https://laneguard-vision.onrender.com)

LaneGuard Vision is a lightweight, CPU-optimized ADAS (Advanced Driver Assistance System) prototype designed for real-time lane detection and drift prediction. It utilizes a **Hybrid Perception Model** combining Classical Computer Vision and a custom CNN.

## 🎯 Features
- **Real-Time Lane Detection:** Uses Canny Edge Detection and Hough Line Transform.
- **AI-Powered Drift Prediction:** A lightweight CNN classifies vehicle drift (Left / Center / Right).
- **CPU Optimized:** Designed for 8GB RAM, no GPU required. Features frame skipping and ROI masking.
- **Modern Dashboard:** A sleek, glassmorphism-inspired web interface built with FastAPI and Vanilla CSS.
- **Audio/Visual Warnings:** Issues immediate alerts when lane departure is detected.

## 🏗️ Architecture
- **Inference Engine:** Hybrid pipeline (CV + CNN).
- **Backend:** FastAPI for video streaming and file processing.
- **Frontend:** Responsive modern UI with real-time telemetry display.
- **Optimization:** `torch.no_grad()`, Frame skipping, Resolution scaling (640x360).

## 🚀 How It Works
1. **Preprocessing:** Grayscale, Gaussian Blur, and Canny Filter identify edges.
2. **Lane Detection:** Hough Transform pulls lines; averaging logic stabilizes the lane.
3. **Drift Classification:** A cropped bottom-center ROI is fed into a 3-layer CNN.
4. **Visual Overlay:** Green lane markers, red alerts, and FPS metrics are rendered on-frame.

## 🛠️ Installation & Usage
1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Train the Model (Synthetic Data):**
   ```bash
   python train.py
   ```
3. **Run the Web App:**
   ```bash
   uvicorn backend.main:app --reload
   ```
4. **Access:** Open `http://localhost:8000` in your browser.

## 📊 Optimization Highlights
- **Frame Skipping:** Processes every 2nd frame for 50% CPU savings.
- **ROI Masking:** Computes only the driving lane region, ignoring sky/horizon.
- **Synthetic Training:** High-accuracy drift classifier trained on-the-fly without massive datasets.

---
**Resume Achievement Line:**
*Developed a CPU-optimized Lane Detection and Lane Departure Warning System using OpenCV and a lightweight CNN, implementing hybrid perception logic and drift prediction with real-time web deployment capability, simulating ADAS edge perception systems.*
=======
# LaneGuard-Vision
LaneGuard Vision is a CPU-optimized Lane Detection and Lane Departure Warning System built using OpenCV and a lightweight CNN. It detects lane boundaries, predicts vehicle drift, and triggers visual, text, and audio warnings in real time. The system demonstrates hybrid ADAS perception logic and edge AI optimization for low-resource environments.
>>>>>>> d9ae41aa8a1bb27d85a39abb654e0dd99b20f971
