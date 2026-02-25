from fastapi import APIRouter, UploadFile, File
from fastapi.responses import StreamingResponse
import cv2
import io
import numpy as np
import sys
import os

# Add parent directory to path to import engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from inference import LaneGuardEngine

router = APIRouter()
engine = LaneGuardEngine()

def gen_frames(camera_source=0):
    cap = cv2.VideoCapture(camera_source)
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            processed, status, offset, fps = engine.process_frame(frame)
            ret, buffer = cv2.imencode('.jpg', processed)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@router.get("/video_feed")
async def video_feed():
    return StreamingResponse(gen_frames(),
                            media_type='multipart/x-mixed-replace; boundary=frame')

@router.post("/process-video")
async def process_video(file: UploadFile = File(...)):
    # Save uploaded file
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    file_path = os.path.join(upload_dir, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
        
    return {"filename": file.filename, "status": "Uploaded. Feed ready.", "feed_url": f"/video_feed_file?path={file_path}"}

@router.get("/video_feed_file")
async def video_feed_file(path: str):
    return StreamingResponse(gen_frames(path),
                            media_type='multipart/x-mixed-replace; boundary=frame')
