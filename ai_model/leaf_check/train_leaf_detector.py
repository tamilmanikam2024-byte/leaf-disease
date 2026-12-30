
import random
import shutil
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models

# Folder paths
BASE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = BASE_DIR / "dataset"
OUTPUT_DIR = BASE_DIR / "leaf_detection_data"
MODEL_PATH = BASE_DIR / "leaf_detector.pth"

random.seed(42)
torch.manual_seed(42)

# Check source folders
for category in ["leaf", "non_leaf"]:
    folder = SOURCE_DIR / category
    if not folder.exists():
        raise FileNotFoundError(f"Missing folder: {folder}")

# Collect valid images directly inside each class folder
extensions = {".jpg", ".jpeg", ".png", ".webp"}
images = {"leaf": [], "non_leaf": []}

for category in images:
    for file in (SOURCE_DIR / category).iterdir():
        if file.is_file() and file.suffix.lower() in extensions:
            try:
                with Image.open(file) as img:
                    img.verify()
                images[category].append(file)
            except Exception:
                print("Skipping invalid image:", file.name)

    print(category, "images:", len(images[category]))

if min(len(images["leaf"]), len(images["non_leaf"])) < 10:
    raise ValueError("Each class needs at least 10 valid images.")

# Create a fresh split folder
if OUTPUT_DIR.exists():
    shutil.rmtree(OUTPUT_DIR)

for split in ["train", "val", "test"]:
    for category in images:
        (OUTPUT_DIR / split / category).mkdir(parents=True)

# Split 70% train, 15% validation, 15% test
for category, files in images.items():
    random.shuffle(files)
    total = len(files)
    train_end = int(total * 0.70)
    val_end = int(total * 0.85)

    splits = {
        "train": files[:train_end],
        "val": files[train_end:val_end],
        "test": files[val_end:]
    }

    for split, selected in splits.items():
        for index, source in enumerate(selected):
            destination = (
                OUTPUT_DIR / split / category /
                f"{index}_{source.name}"
            )
            shutil.copy2(source, destination)

# Image transformations
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

eval_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

train_data = datasets.ImageFolder(
    OUTPUT_DIR / "train", transform=train_transform
)
val_data = datasets.ImageFolder(
    OUTPUT_DIR / "val", transform=eval_transform
)
test_data = datasets.ImageFolder(
    OUTPUT_DIR / "test", transform=eval_transform
)

print("Class mapping:", train_data.class_to_idx)
print("Training images:", len(train_data))
print("Validation images:", len(val_data))
print("Testing images:", len(test_data))

train_loader = DataLoader(
    train_data, batch_size=16, shuffle=True, num_workers=0
)
val_loader = DataLoader(
    val_data, batch_size=16, shuffle=False, num_workers=0
)
test_loader = DataLoader(
    test_data, batch_size=16, shuffle=False, num_workers=0
)

# Load pretrained MobileNetV2
weights = models.MobileNet_V2_Weights.DEFAULT
model = models.mobilenet_v2(weights=weights)

# Freeze feature layers
for parameter in model.features.parameters():
    parameter.requires_grad = False

# Replace classifier for two classes
model.classifier[1] = nn.Linear(
    model.last_channel, 2
)

device = torch.device("cpu")
model.to(device)

criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(
    model.classifier.parameters(), lr=0.001
)

# Evaluation function
def evaluate(loader):
    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for inputs, labels in loader:
            inputs = inputs.to(device)
            labels = labels.to(device)

            outputs = model(inputs)
            predictions = outputs.argmax(dim=1)

            correct += (predictions == labels).sum().item()
            total += labels.size(0)

    return correct / total if total else 0

# Train model
EPOCHS = 8

for epoch in range(EPOCHS):
    model.train()
    running_loss = 0.0

    for inputs, labels in train_loader:
        inputs = inputs.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item()

    val_accuracy = evaluate(val_loader)

    print(
        f"Epoch {epoch + 1}/{EPOCHS} | "
        f"Loss: {running_loss / len(train_loader):.4f} | "
        f"Validation accuracy: {val_accuracy * 100:.2f}%"
    )

# Final test
test_accuracy = evaluate(test_loader)
print(f"\nTest accuracy: {test_accuracy * 100:.2f}%")

# Save model and class names
torch.save(model.state_dict(), MODEL_PATH)

import json
with open(BASE_DIR / "leaf_class_names.json", "w") as file:
    json.dump(train_data.classes, file)

print("\nTraining completed!")
print("Model saved:", MODEL_PATH)
print("Class names saved: leaf_class_names.json")
