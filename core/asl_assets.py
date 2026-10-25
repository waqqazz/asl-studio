"""Placeholder ASL reference cards. Replace files in assets/asl/ with sourced photos."""
import os

from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join("assets", "asl")
LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
MOTION = {"J", "Z"}


def _font(size):
    for name in ("segoeui.ttf", "arial.ttf", "calibri.ttf"):
        path = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", name)
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _card(letter):
    w, h = 720, 900
    img = Image.new("RGB", (w, h), (18, 22, 32))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((36, 36, w - 36, h - 36), radius=36, fill=(28, 34, 48), outline=(90, 122, 255), width=3)
    d.text((64, 72), "ASL", font=_font(28), fill=(140, 160, 210))
    d.text((64, 120), letter, font=_font(220), fill=(245, 247, 252))
    caption = "Movement sign — hold the end pose" if letter in MOTION else "Hold this handshape still"
    d.text((64, 380), caption, font=_font(28), fill=(180, 190, 210))
    d.rounded_rectangle((64, 460, w - 64, 820), radius=24, fill=(14, 17, 26))
    d.text((96, 520), "Reference image slot", font=_font(32), fill=(200, 210, 230))
    d.text((96, 580), f"Replace this file with", font=_font(24), fill=(150, 160, 180))
    d.text((96, 620), f"assets/asl/{letter}.png", font=_font(24), fill=(124, 154, 255))
    d.text((96, 700), "See assets/asl/README.md", font=_font(22), fill=(120, 130, 150))
    return img


def ensure_placeholders():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    created = []
    for letter in LETTERS:
        path = os.path.join(ASSETS_DIR, f"{letter}.png")
        if os.path.isfile(path):
            continue
        _card(letter).save(path, "PNG")
        created.append(path)
    return created


def resolve_image(letter):
    letter = (letter or "").upper()
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        path = os.path.join(ASSETS_DIR, letter + ext)
        if os.path.isfile(path):
            return path
    return None
