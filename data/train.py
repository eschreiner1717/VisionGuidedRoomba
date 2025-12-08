import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
import numpy as np
import os
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split

class ObstacleNet(nn.Module):
    def __init__(self):
        super(ObstacleNet, self).__init__()

        # Input 7 -> Hidden 16
        self.fc1 = nn.Linear(7, 16)
        # 16 -> 8
        self.fc2 = nn.Linear(16, 8)
        # Output: (linear.x, angular.z)
        self.fc3 = nn.Linear(8, 2)

        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()
        self.tanh = nn.Tanh()

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        
        # Col 0: Linear X -> Sigmoid (0 to 1) * 0.25
        lin_x = self.sigmoid(x[:, 0]) * 0.25
        
        # Col 1: Angular Z -> Tanh (-1 to 1) * 0.4
        ang_z = self.tanh(x[:, 1]) * 0.4
        
        return torch.stack((lin_x, ang_z), dim=1)


class RobotDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y)
    def __len__(self):
        return len(self.X)
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

def main():
    # Load Data
    try:
        file_path = os.path.join('batch2', 'training_data.csv')
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print("Error: training_data.csv not found! Run create_csv.py first.")
        return

    print(f"Loaded {len(df)} samples.")

    # Split Inputs (Features) and Outputs (Commands)
    X = df.iloc[:, :7].values 
    y = df.iloc[:, 7:].values 

    # Train/Val Split (80/20)
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    # Create DataLoaders
    train_ds = RobotDataset(X_train, y_train)
    val_ds = RobotDataset(X_val, y_val)
    train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
    
    # Initialize Model
    model = ObstacleNet()
    criterion = nn.MSELoss() # [cite: 125]
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    print("Starting Training...")
    
    # Training Loop
    epochs = 100
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        for inputs, targets in train_loader:
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()
        
        if (epoch+1) % 10 == 0:
            print(f"Epoch {epoch+1}/{epochs} | Loss: {running_loss/len(train_loader):.6f}")

    # Save the Model
    torch.save(model.state_dict(), 'model.pth')
    print("------------------------------------------------")
    print("Training Complete. Model saved as 'model.pth'")
    print("------------------------------------------------")

if __name__ == "__main__":
    main()