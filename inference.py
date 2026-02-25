import cv2
import numpy as np
import torch
import yaml
import time
import os
from model import get_model, load_weights
from utils import region_of_interest, get_lane_lines, calculate_offset, overlay_warnings, draw_lines

class LaneGuardEngine:
    def __init__(self, config_path='config.yaml'):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
        self.model = get_model()
        if os.path.exists(self.config['model_path']):
            load_weights(self.model, self.config['model_path'])
            print("Drift model loaded successfully.")
        else:
            print("Warning: Drift model weights not found. Using uninitialized model.")
            
        self.frame_count = 0
        self.prev_time = 0
        self.fps = 0
        
    def preprocess_for_cnn(self, frame):
        # Crop ROI for CNN (100x200)
        h, w = frame.shape[:2]
        roi_h, roi_w = 100, 200
        # Focus on the bottom-center area where lanes are most prominent
        start_y = int(h * 0.7)
        end_y = start_y + roi_h
        start_x = (w // 2) - (roi_w // 2)
        end_x = start_x + roi_w
        
        crop = frame[start_y:end_y, start_x:end_x]
        if crop.shape[0] != roi_h or crop.shape[1] != roi_w:
            crop = cv2.resize(crop, (roi_w, roi_h))
            
        # To RGB and Tensor
        crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        tensor = torch.from_numpy(crop_rgb).permute(2, 0, 1).float() / 255.0
        return tensor.unsqueeze(0)

    def process_frame(self, frame):
        self.frame_count += 1
        
        # Scaling
        frame = cv2.resize(frame, (self.config['frame_width'], self.config['frame_height']))
        
        # Classical CV Pipeline
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        canny = cv2.Canny(blur, self.config['canny_low'], self.config['canny_high'])
        roi = region_of_interest(canny)
        
        lines = cv2.HoughLinesP(roi, 1, np.pi/180, self.config['hough_threshold'], 
                                minLineLength=self.config['min_line_length'], 
                                maxLineGap=self.config['max_line_gap'])
        
        left_lane, right_lane = get_lane_lines(frame, lines)
        
        # CNN Inference (Frame Skipping)
        drift_status = "Center"
        if self.frame_count % self.config['frame_skip'] == 0:
            cnn_input = self.preprocess_for_cnn(frame)
            with torch.no_grad():
                output = self.model(cnn_input)
                prediction = torch.argmax(output, dim=1).item()
                
            mapping = {0: "Drift Left", 1: "Center", 2: "Drift Right"}
            drift_status = mapping[prediction]
            
        # Calculations
        offset = calculate_offset(self.config['frame_width'], left_lane, right_lane)
        
        # Visualization
        line_img = np.zeros_like(frame)
        if left_lane: draw_lines(line_img, [[left_lane]])
        if right_lane: draw_lines(line_img, [[right_lane]])
        
        combined = cv2.addWeighted(frame, 0.8, line_img, 1, 1)
        
        # Performance Tracking
        curr_time = time.time()
        self.fps = 1 / (curr_time - self.prev_time) if self.prev_time > 0 else 0
        self.prev_time = curr_time
        
        # Warnings
        output_frame = overlay_warnings(combined, drift_status, offset, self.fps)
        
        return output_frame, drift_status, offset, self.fps

def run_inference(source=0):
    engine = LaneGuardEngine()
    cap = cv2.VideoCapture(source)
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        
        processed, status, offset, fps = engine.process_frame(frame)
        
        cv2.imshow('LaneGuard Vision', processed)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_inference()
