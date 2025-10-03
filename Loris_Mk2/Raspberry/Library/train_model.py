import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import transforms
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import pandas as pd
import os

# 1. Definizione modello
class BallClassifier(nn.Module):
    def __init__(self):
        super(BallClassifier, self).__init__()
        self.conv1 = nn.Conv2d(3, 16, 3, padding=1)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(32 * 16 * 16, 128)
        self.fc2 = nn.Linear(128, 3)

    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))
        x = self.pool(torch.relu(self.conv2(x)))
        x = x.view(-1, 32 * 16 * 16)
        x = torch.relu(self.fc1(x))
        x = self.fc2(x)
        return x

# 2. Dataset personalizzato
class BallSectorDataset(Dataset):
    def __init__(self, csv_file, img_folder, transform=None):
        self.labels = pd.read_csv(csv_file)
        self.img_folder = img_folder
        self.transform = transform

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        row = self.labels.iloc[idx]
        img_name = row['image_name']
        r = row['row']
        c = row['col']
        label = row['label']
        img_path = os.path.join(self.img_folder, img_name)
        img = Image.open(img_path).resize((500, 500))
        sector_size = 500 // 7
        sector = img.crop((c*sector_size, r*sector_size, (c+1)*sector_size, (r+1)*sector_size))
        if self.transform:
            sector = self.transform(sector)
        return sector, label

# 3. Trasformazioni e DataLoader
transform = transforms.Compose([
    transforms.Resize((64, 64)),
    transforms.ToTensor()
])
# qui vanno i percorsi corretti dellla labels.csv e sectors_folder
dataset = BallSectorDataset('labels.csv', 'sectors_folder', transform=transform)
loader = DataLoader(dataset, batch_size=32, shuffle=True)

# 4. Training
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = BallClassifier().to(device)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

for epoch in range(10):
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
    print(f"Epoch {epoch+1}, Loss: {loss.item()}")

# 5. Salvataggio
torch.save(model.state_dict(), "models/ball_classifier.pth")