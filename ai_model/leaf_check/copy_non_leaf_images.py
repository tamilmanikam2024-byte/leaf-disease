
from pathlib import Path
import json
import random
import shutil

# COCO image and annotation locations
image_folder = Path(
    r"C:\Users\broly\Downloads\val2017\val2017"
)

annotation_file = Path(
    r"C:\Users\broly\Downloads\annotations_trainval2017\annotations\instances_val2017.json"
)

# Project non_leaf destination
output_folder = Path(__file__).parent / "dataset" / "non_leaf"
output_folder.mkdir(parents=True, exist_ok=True)

# Objects suitable for candidate non-leaf images
allowed_categories = {
    "person", "bicycle", "car", "motorcycle", "airplane",
    "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear",
    "zebra", "giraffe", "backpack", "umbrella", "handbag",
    "suitcase", "sports ball", "kite", "bottle", "cup",
    "bowl", "chair", "couch", "bed", "dining table",
    "toilet", "tv", "laptop", "mouse", "keyboard",
    "cell phone", "microwave", "oven", "sink",
    "refrigerator", "book", "clock", "scissors",
    "teddy bear", "toothbrush"
}

# Exclude images annotated with these plant/food categories
excluded_categories = {
    "potted plant", "banana", "apple", "orange",
    "broccoli", "carrot"
}

print("Reading COCO annotations...")

with open(annotation_file, "r", encoding="utf-8") as file:
    data = json.load(file)

categories = {
    item["id"]: item["name"]
    for item in data["categories"]
}

image_categories = {}

for annotation in data["annotations"]:
    image_id = annotation["image_id"]
    category_name = categories[annotation["category_id"]]

    image_categories.setdefault(image_id, set()).add(category_name)

image_names = {
    item["id"]: item["file_name"]
    for item in data["images"]
}

candidates = []

for image_id, names in image_categories.items():
    has_non_leaf_object = bool(names & allowed_categories)
    has_excluded_object = bool(names & excluded_categories)

    if has_non_leaf_object and not has_excluded_object:
        candidates.append(image_names[image_id])

random.seed(42)
random.shuffle(candidates)

copied = 0
limit = 600

for filename in candidates:
    if copied >= limit:
        break

    source = image_folder / filename
    destination = output_folder / filename

    if source.exists() and not destination.exists():
        shutil.copy2(source, destination)
        copied += 1

print("Candidate image copying completed!")
print("Images copied:", copied)
print("Destination:", output_folder)
print("Please manually review images before training.")
