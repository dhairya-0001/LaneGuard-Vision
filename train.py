import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
import os
from model import DriftCNN

class SyntheticLaneDataset(Dataset):
    def __init__(self, num_samples=3000):
        self.num_samples = num_samples
        self.img_height = 100
        self.img_width = 200

    def __len__(self):
        return self.num_samples

    def __getitem__(self, idx):
        # Create a black image
        img = np.zeros((self.img_height, self.img_width), dtype=np.uint8)
        
        # 0: Drift Left, 1: Center, 2: Drift Right
        label = np.random.randint(0, 3)
        
        # Draw synthetic lanes
        # Center lane would be around x=100
        # Drift Left (vehicle is moving left, so lanes appear to move right relative to center)
        # Actually, let's define drift based on where the lanes are relative to center
        # Drift Left: Lane center is to the right of screen center
        # Drift Right: Lane center is to the left of screen center
        
        offset = 0
        if label == 0: # Drift Left
            offset = np.random.randint(30, 60)
        elif label == 2: # Drift Right
            offset = np.random.randint(-60, -30)
        else: # Center
            offset = np.random.randint(-10, 10)
            
        lane_center = self.img_width // 2 + offset
        lane_width = np.random.randint(80, 120)
        
        # Left line
        cv2.line(img, (lane_center - lane_width//2, self.img_height), 
                 (lane_center - lane_width//4, 0), 255, 2)
        # Right line
        cv2.line(img, (lane_center + lane_width//2, self.img_height), 
                 (lane_center + lane_width//4, 0), 255, 2)
        
        # Add noise and blur
        noise = np.random.normal(0, 20, img.shape).astype(np.uint8)
        img = cv2.add(img, noise)
        img = cv2.GaussianBlur(img, (5, 5), 0)
        
        # Normalize and convert to tensor
        img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        img_tensor = torch.from_numpy(img_rgb).permute(2, 0, 1).float() / 255.0
        
        return img_tensor, label

def train_model():
    device = torch.device("cpu")
    model = DriftCNN().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    dataset = SyntheticLaneDataset(num_samples=1000)
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True)
    
    print("Starting training on CPU...")
    model.train()
    for epoch in range(5):
        running_loss = 0.0
        for i, (inputs, labels) in enumerate(dataloader):
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()
            
        print(f"Epoch {epoch+1}, Loss: {running_loss/len(dataloader)}")
        
    if not os.path.exists('models'):
        os.makedirs('models')
        
    torch.save(model.state_dict(), "models/drift_cnn.pth")
    print("Model saved to models/drift_cnn.pth")

if __name__ == "__main__":
    train_model()
