
import json
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "leaf_detector.pth"
CLASS_PATH = BASE_DIR / "leaf_class_names.json"

# Check model files
if not MODEL_PATH.exists() or not CLASS_PATH.exists():
    raise FileNotFoundError("Trained model files are missing.")

# Load class names
with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)

# Load model architecture
model = models.mobilenet_v2(weights=None)
model.classifier[1] = nn.Linear(model.last_channel, 2)

model.load_state_dict(
    torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
)
model.eval()

# Image preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

# Get image path
image_path = input("Enter image path: ").strip().strip('"')
image_path = Path(image_path)

if not image_path.exists():
    print("Image file not found.")
    raise SystemExit

try:
    image = Image.open(image_path).convert("RGB")
    tensor = transform(image).unsqueeze(0)

    with torch.no_grad():
        output = model(tensor)
        probabilities = torch.softmax(output, dim=1)[0]

    predicted_index = probabilities.argmax().item()
    predicted_class = class_names[predicted_index]
    confidence = probabilities[predicted_index].item() * 100

    print("\n----- LEAF DETECTOR RESULT -----")
    print("Prediction:", predicted_class)
    print(f"Confidence: {confidence:.2f}%")

    if confidence < 85:
        print("Result: Uncertain - Please upload a clear image.")
    elif predicted_class == "leaf":
        print("Result: Leaf detected.")
    else:
        print("Result: Non-leaf detected.")

except Exception as error:
    print("Image analysis error:", error)
