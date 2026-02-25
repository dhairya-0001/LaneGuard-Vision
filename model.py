import torch
import torch.nn as nn
import torch.nn.functional as F

class DriftCNN(nn.Module):
    def __init__(self):
        super(DriftCNN, self).__init__()
        # Input size: (3, 100, 200) - Cropped ROI
        self.conv1 = nn.Conv2d(3, 16, kernel_size=3, stride=1, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, stride=1, padding=1)
        self.conv3 = nn.Conv2d(32, 64, kernel_size=3, stride=1, padding=1)
        
        # After 3 pools of 2x2: 100x200 -> 50x100 -> 25x50 -> 12x25
        self.fc1 = nn.Linear(64 * 12 * 25, 128)
        self.fc2 = nn.Linear(128, 3) # 0: Drift Left, 1: Center, 2: Drift Right

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = self.pool(F.relu(self.conv3(x)))
        x = x.view(-1, 64 * 12 * 25)
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return x

def get_model():
    model = DriftCNN()
    model.eval()
    return model

def load_weights(model, path):
    try:
        model.load_state_dict(torch.load(path, map_location=torch.device('cpu')))
        model.eval()
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False
