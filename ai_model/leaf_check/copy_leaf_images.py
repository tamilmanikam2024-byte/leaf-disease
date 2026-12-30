
from pathlib import Path
import shutil
import random

# Dataset folder location
leaf_folder = Path(__file__).parent / "dataset" / "leaf"

# Image formats
extensions = {".jpg", ".jpeg", ".png", ".webp"}

# Maximum images copied from each category folder
MAX_IMAGES = 30

random.seed(42)

total_copied = 0

# Find folders containing images
for folder in leaf_folder.rglob("*"):
    if not folder.is_dir():
        continue

    images = [
        file for file in folder.iterdir()
        if file.is_file() and file.suffix.lower() in extensions
    ]

    if not images:
        continue

    selected = random.sample(images, min(len(images), MAX_IMAGES))

    for image in selected:
        relative_path = image.relative_to(leaf_folder)
        new_name = "__".join(relative_path.parts)

        destination = leaf_folder / new_name

        if not destination.exists():
            shutil.copy2(image, destination)
            total_copied += 1

print("Leaf image copying completed!")
print("Total images copied:", total_copied)
print("Original images are safe.")
