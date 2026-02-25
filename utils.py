import cv2
import numpy as np

def region_of_interest(img):
    height, width = img.shape[:2]
    mask = np.zeros_like(img)
    
    # Define a triangular or trapezoidal ROI
    # Typical for front-facing camera
    polygons = np.array([
        [(0, height), (width, height), (width // 2, height // 2)]
    ])
    
    if len(img.shape) > 2:
        channel_count = img.shape[2]
        ignore_mask_color = (255,) * channel_count
    else:
        ignore_mask_color = 255
        
    cv2.fillPoly(mask, polygons, ignore_mask_color)
    masked_image = cv2.bitwise_and(img, mask)
    return masked_image

def draw_lines(img, lines, color=[0, 255, 0], thickness=5):
    if lines is None:
        return
    for line in lines:
        for x1, y1, x2, y2 in line:
            cv2.line(img, (x1, y1), (x2, y2), color, thickness)

def get_lane_lines(img, lines):
    if lines is None:
        return None, None
        
    left_lines = []
    right_lines = []
    
    height, width = img.shape[:2]
    center = width / 2
    
    for line in lines:
        for x1, y1, x2, y2 in line:
            if x1 == x2: continue
            slope = (y2 - y1) / (x2 - x1)
            intercept = y1 - slope * x1
            
            # Simple slope-based filtering
            if slope < -0.5: # Left lane
                if x1 < center and x2 < center:
                    left_lines.append((slope, intercept))
            elif slope > 0.5: # Right lane
                if x1 > center and x2 > center:
                    right_lines.append((slope, intercept))
                    
    def average_lane(lines):
        if not lines:
            return None
        slopes = [l[0] for l in lines]
        intercepts = [l[1] for l in lines]
        avg_slope = sum(slopes) / len(slopes)
        avg_intercept = sum(intercepts) / len(intercepts)
        
        y1 = height
        y2 = int(height * 0.6)
        x1 = int((y1 - avg_intercept) / avg_slope)
        x2 = int((y2 - avg_intercept) / avg_slope)
        return [x1, y1, x2, y2]

    return average_lane(left_lines), average_lane(right_lines)

def calculate_offset(frame_width, left_lane, right_lane):
    if left_lane is None or right_lane is None:
        return 0.0
    
    # x1 is at the bottom of the frame
    lx1, _, _, _ = left_lane
    rx1, _, _, _ = right_lane
    
    lane_center = (lx1 + rx1) / 2
    car_center = frame_width / 2
    
    offset = (car_center - lane_center) / (rx1 - lx1) if (rx1 - lx1) != 0 else 0
    return offset

def overlay_warnings(frame, drift_status, offset, fps):
    height, width = frame.shape[:2]
    
    # Overlay UI elements
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    # Status Bar
    cv2.rectangle(frame, (0, 0), (width, 40), (15, 23, 42), -1)
    
    cv2.putText(frame, f"FPS: {int(fps)}", (10, 25), font, 0.6, (255, 255, 255), 1)
    cv2.putText(frame, f"Offset: {offset:.2f}", (width//2 - 50, 25), font, 0.6, (255, 255, 255), 1)
    
    status_color = (0, 255, 0)
    if "Drift" in drift_status:
        status_color = (0, 0, 255)
        # Red warning overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (0, 0, 255), -1)
        cv2.addWeighted(overlay, 0.2, frame, 0.8, 0, frame)
        
    cv2.putText(frame, f"STATUS: {drift_status}", (width - 200, 25), font, 0.6, status_color, 2)
    
    # Center Guide
    cv2.line(frame, (width//2, height - 20), (width//2, height - 80), (255, 255, 255), 2)
    
    return frame
