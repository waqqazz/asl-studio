from PIL import Image
from pathlib import Path

# Original alphabet chart
SOURCE = Path("static/images/asl/alphabet-chart.jpg")

# Output directory
OUTPUT = Path("static/images/asl/letters")
OUTPUT.mkdir(parents=True, exist_ok=True)

image = Image.open(SOURCE).convert("RGB")

# Coordinates are based on the 607 x 803 chart you uploaded.
# Each box represents the approximate handshape area for a letter.
# Format: letter: (left, top, right, bottom)

CROPS = {
    "A": (15, 120, 125, 242),
    "B": (125, 120, 215, 242),
    "C": (235, 120, 350, 242),
    "D": (350, 120, 455, 242),
    "E": (455, 120, 595, 242),

    "F": (10, 242, 105, 365),
    "G": (100, 242, 220, 365),
    "H": (210, 242, 330, 365),
    "I": (330, 242, 410, 365),
    "J": (410, 242, 595, 365),

    "K": (10, 365, 125, 505),
    "L": (115, 365, 230, 505),
    "M": (220, 365, 340, 505),
    "N": (330, 365, 455, 505),
    "O": (450, 365, 595, 505),

    "P": (10, 505, 120, 635),
    "Q": (110, 505, 220, 635),
    "R": (215, 505, 330, 635),
    "S": (325, 505, 445, 635),
    "T": (440, 505, 595, 635),

    "U": (10, 635, 110, 765),
    "V": (100, 635, 205, 765),
    "W": (195, 635, 300, 765),
    "X": (290, 635, 400, 765),
    "Y": (395, 635, 500, 765),
    "Z": (495, 635, 595, 765),
}

for letter, box in CROPS.items():
    cropped = image.crop(box)
    cropped.save(OUTPUT / f"{letter}.jpg", quality=95)

print(f"Created {len(CROPS)} letter images in: {OUTPUT}")