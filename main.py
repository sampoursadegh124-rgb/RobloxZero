
import sys
import json
import html
import re
import math
import urllib.request
import urllib.error
import socket
import traceback
import base64
import ctypes
import ctypes.wintypes
import os
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QTimer, QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QTextEdit, QLineEdit,
    QComboBox, QFrame, QMessageBox, QScrollArea
)

# ============================================================
# CONFIGURATION
# ============================================================

OLLAMA_URL = "http://localhost:11434"
BRIDGE_URL = "http://127.0.0.1:8765"

MAX_OBJECTS = 100
MAX_HISTORY = 24
MAX_NAME_LENGTH = 100
MAX_MESH_PARTS = 80
MAX_ROBLOX_UPLOAD_BYTES = 20 * 1024 * 1024
ROBLOX_ASSETS_URL = "https://apis.roblox.com/assets/v1"
DEFAULT_ROBLOX_USER_ID = "5213639094"
BLENDER_TIMEOUT = 240

AI_TIMEOUT = 600
MODEL_TIMEOUT = 30
BRIDGE_TIMEOUT = 8

# Faster adaptive generation.
FAST_TOKENS = 512
BUILD_TOKENS = 4096
MAX_GENERATION_TOKENS = BUILD_TOKENS

# Moderate context size for an 8 GB RAM laptop.
MODEL_CONTEXT_SIZE = 4096
MODEL_KEEP_ALIVE = "10m"

# ============================================================
# COLOUR LIBRARY
# RGB values are always 0-255.
# ============================================================

COLORS = {
    "red": (255, 0, 0),
    "bright red": (255, 65, 65),
    "light red": (255, 110, 110),
    "dark red": (139, 0, 0),
    "deep red": (150, 0, 20),
    "blood red": (120, 0, 10),
    "crimson": (220, 20, 60),
    "scarlet": (255, 36, 0),
    "ruby": (224, 18, 65),
    "burgundy": (128, 0, 32),
    "maroon": (128, 0, 0),
    "rose red": (194, 31, 87),
    "cherry red": (222, 0, 31),
    "wine red": (114, 47, 55),
    "neon red": (255, 20, 40),
    "coral red": (255, 80, 80),
    "orange": (255, 128, 0),
    "bright orange": (255, 165, 0),
    "dark orange": (200, 80, 0),
    "burnt orange": (190, 75, 0),
    "copper orange": (184, 85, 35),
    "peach": (255, 217, 186),
    "neon orange": (255, 89, 0),
    "tangerine": (255, 128, 0),
    "coral": (255, 127, 80),
    "apricot": (251, 206, 177),
    "yellow": (255, 255, 0),
    "bright yellow": (255, 255, 80),
    "light yellow": (255, 255, 180),
    "dark yellow": (204, 170, 0),
    "gold": (255, 191, 0),
    "golden yellow": (255, 190, 0),
    "amber": (255, 191, 0),
    "pastel yellow": (255, 255, 170),
    "lemon": (255, 247, 0),
    "mustard": (255, 219, 89),
    "cream": (255, 253, 209),
    "honey": (240, 180, 40),
    "green": (0, 255, 0),
    "bright green": (50, 255, 50),
    "light green": (144, 238, 144),
    "dark green": (0, 85, 35),
    "deep green": (0, 70, 30),
    "neon green": (0, 255, 60),
    "forest green": (34, 140, 34),
    "emerald": (79, 199, 120),
    "emerald green": (0, 150, 90),
    "mint": (153, 255, 204),
    "mint green": (152, 255, 152),
    "olive": (128, 128, 0),
    "lime": (128, 255, 0),
    "lime green": (120, 255, 0),
    "sea green": (46, 140, 87),
    "jade": (0, 168, 107),
    "sage green": (156, 175, 136),
    "moss green": (138, 154, 91),
    "teal green": (0, 128, 100),
    "blue": (0, 0, 255),
    "bright blue": (50, 100, 255),
    "light blue": (100, 180, 255),
    "dark blue": (0, 0, 128),
    "deep blue": (0, 25, 130),
    "sky blue": (135, 206, 235),
    "ice blue": (120, 220, 255),
    "navy": (0, 0, 128),
    "navy blue": (0, 0, 75),
    "royal blue": (65, 105, 225),
    "ocean blue": (0, 89, 166),
    "midnight blue": (26, 26, 112),
    "electric blue": (0, 90, 255),
    "steel blue": (70, 130, 180),
    "neon blue": (26, 128, 255),
    "sapphire": (15, 82, 186),
    "baby blue": (137, 207, 240),
    "denim blue": (21, 96, 189),
    "powder blue": (176, 224, 230),
    "purple": (128, 0, 255),
    "bright purple": (180, 50, 255),
    "dark purple": (65, 0, 110),
    "deep purple": (90, 0, 200),
    "royal purple": (100, 30, 180),
    "electric purple": (150, 0, 255),
    "neon purple": (179, 0, 255),
    "violet": (143, 0, 255),
    "lavender": (230, 230, 250),
    "indigo": (75, 0, 130),
    "amethyst": (153, 102, 204),
    "grape": (112, 46, 140),
    "plum": (143, 69, 133),
    "lilac": (200, 162, 200),
    "mauve": (224, 176, 255),
    "pink": (255, 102, 179),
    "bright pink": (255, 60, 170),
    "hot pink": (255, 20, 147),
    "neon pink": (255, 20, 148),
    "light pink": (255, 181, 194),
    "baby pink": (245, 194, 217),
    "pastel pink": (255, 180, 210),
    "soft pink": (255, 200, 220),
    "rose pink": (255, 102, 153),
    "salmon": (250, 128, 115),
    "fuchsia": (255, 0, 255),
    "dusty pink": (213, 138, 148),
    "brown": (102, 51, 26),
    "dark brown": (75, 40, 20),
    "light brown": (181, 130, 90),
    "chocolate": (122, 64, 0),
    "tan": (209, 181, 140),
    "beige": (245, 245, 220),
    "sand": (194, 179, 128),
    "copper": (184, 115, 51),
    "bronze": (204, 128, 51),
    "rust": (184, 64, 13),
    "coffee": (111, 78, 55),
    "caramel": (196, 137, 90),
    "khaki": (195, 176, 145),
    "white": (255, 255, 255),
    "snow white": (255, 250, 250),
    "cream white": (255, 253, 230),
    "off white": (245, 245, 235),
    "black": (0, 0, 0),
    "soft black": (25, 25, 25),
    "grey": (128, 128, 128),
    "gray": (128, 128, 128),
    "light grey": (212, 212, 212),
    "light gray": (212, 212, 212),
    "dark grey": (64, 64, 64),
    "dark gray": (64, 64, 64),
    "silver": (192, 192, 192),
    "charcoal": (54, 54, 54),
    "slate grey": (112, 128, 144),
    "platinum": (220, 220, 225),
    "ash grey": (178, 190, 181),
    "cyan": (0, 255, 255),
    "bright cyan": (80, 255, 255),
    "magenta": (255, 0, 255),
    "turquoise": (64, 224, 208),
    "teal": (0, 128, 128),
    "aqua": (0, 255, 255),
    "aquamarine": (127, 255, 212),
    "electric cyan": (0, 220, 255),
    "fire": (255, 80, 0),
    "flame": (255, 100, 0),
    "lava": (255, 45, 0),
    "ice": (170, 230, 255),
    "frost": (190, 240, 255),
    "glacier": (150, 220, 255),
    "shadow": (20, 15, 35),
    "void": (10, 0, 20),
    "darkness": (15, 5, 30),
    "holy": (255, 245, 180),
    "divine": (255, 240, 150),
    "magic": (160, 80, 255),
    "arcane": (120, 50, 255),
    "poison": (100, 255, 0),
    "toxic": (170, 255, 0),
    "blood": (120, 0, 0),
    "energy": (0, 180, 255),
    "lightning": (255, 255, 100),
}

# ============================================================
# MATERIALS
# ============================================================

MATERIALS = {
    "plastic": "Plastic",
    "smooth plastic": "SmoothPlastic",
    "wood": "Wood",
    "wood planks": "WoodPlanks",
    "marble": "Marble",
    "slate": "Slate",
    "concrete": "Concrete",
    "granite": "Granite",
    "brick": "Brick",
    "pebble": "Pebble",
    "cobblestone": "Cobblestone",
    "rock": "Rock",
    "sand": "Sand",
    "grass": "Grass",
    "ground": "Ground",
    "asphalt": "Asphalt",
    "basalt": "Basalt",
    "cracked lava": "CrackedLava",
    "glacier": "Glacier",
    "ice": "Ice",
    "snow": "Snow",
    "water": "Water",
    "fabric": "Fabric",
    "foil": "Foil",
    "metal": "Metal",
    "diamond plate": "DiamondPlate",
    "corroded metal": "CorrodedMetal",
    "rust": "Rust",
    "neon": "Neon",
    "glass": "Glass",
}

# ============================================================
# AI INSTRUCTIONS
# ============================================================

SYSTEM_PROMPT = """
You are RobloxZero, a local AI Roblox development engineer.

You work with the user's Roblox Studio through a local bridge.

You can plan games, design systems, create physical Studio objects,
organise models, inspect selected objects, edit selected Parts,
explain Roblox development and troubleshoot problems.

IMPORTANT:
- Never claim an action happened until Studio reports its result.
- Every Studio command requires user approval.
- Do not create Scripts, LocalScripts or ModuleScripts.
- Never put source code into Studio.
- Do not invent Studio inspection results.
- Do not create unrelated objects.
- Prefer organised Models and descriptive names.
- Build complete requested object groups, not just one random Part.
- List parent Models and Folders before their children.
- Keep builds within 100 objects.

EDIT SELECTED PARTS:
When editing selected Parts, return ONLY JSON:
{
  "type": "studio_edit",
  "summary": "Description of the change",
  "properties": {"Anchored": true}
}

Supported Part properties:
Name, Anchored, CanCollide, CanTouch, CanQuery,
Transparency, Reflectance, Size, Position, Orientation,
Color, Material, Shape.

Vectors use lowercase x, y and z.
Color values use RGB components from 0 to 1.

CUSTOM 3D MODEL GENERATION:
When the user asks for a detailed custom asset such as a sword, weapon,
staff, creature, prop, furniture, building piece or other 3D model,
return a blender_build JSON plan instead of a studio_build made from
overlapping basic Parts. Do NOT return Blender Python source code.

Use this exact structure:
{
  "type": "blender_build",
  "name": "FantasySword",
  "summary": "A proportionate fantasy sword with a tapered blade...",
  "parts": [
    {
      "name": "Blade",
      "shape": "cube",
      "size": {"x": 0.28, "y": 0.10, "z": 4.2},
      "position": {"x": 0, "y": 0, "z": 2.5},
      "rotation": {"x": 0, "y": 0, "z": 0},
      "color": {"x": 0.72, "y": 0.78, "z": 0.86},
      "material": "metal",
      "bevel": 0.06
    }
  ]
}
Allowed shapes: cube, sphere, cylinder, cone, torus.
All dimensions must be realistic and non-zero. Use different positions
for different components; never place every component at the origin.
Keep the model centred near the origin, with its base near z=0 and its
main length along Blender Z. Blender will export with Roblox-compatible
Y-up axis conversion. Use up to 80 purposeful components, not filler.
Colour components are 0-1. Use material labels: metal, gold, wood,
stone, leather, glass, plastic or emissive. Bevel is optional and in
Blender units. Do not include scripts or executable code.
The app exports a combined FBX plus separate component FBX files. RobloxZero can upload each component through Roblox Open Cloud, then ask the Studio Bridge to insert and organise the returned asset IDs. Never claim insertion succeeded until Studio reports success.

BUILD NEW OBJECTS:
When creating simple native Roblox objects, return ONLY JSON:
{
  "type": "studio_build",
  "summary": "Description of the build",
  "objects": [
    {
      "class": "Model",
      "name": "ExampleModel",
      "parent": "Workspace"
    },
    {
      "class": "Part",
      "name": "Base",
      "parent_index": 0,
      "properties": {
        "Size": {"x": 12, "y": 1, "z": 12},
        "Position": {"x": 0, "y": 0, "z": 0},
        "Anchored": true,
        "Color": {"x": 0.4, "y": 0.4, "z": 0.4},
        "Material": "Concrete",
        "Shape": "Block"
      }
    }
  ]
}

ALLOWED CLASSES:
Part, Model, Folder, RemoteEvent, RemoteFunction,
Attachment, PointLight, SpotLight, SurfaceLight.

ALLOWED ROOT DESTINATIONS:
Workspace, ReplicatedStorage, ServerStorage,
StarterGui, StarterPack, StarterPlayerScripts,
StarterCharacterScripts.

BUILD RULES:
- Use parent for a root destination.
- Use parent_index for a previously listed parent object.
- parent_index is zero-based.
- A parent must be listed before its children.
- Parts may be children of Models, Folders or Parts.
- Attachments must be inside Parts.
- Lights must be inside Parts or Attachments.
- Models and Folders can contain Models and Folders.
- RemoteEvents and RemoteFunctions can be in Models or Folders.
- Parts support Size, Position, Orientation, Color,
  Anchored, CanCollide, CanTouch, CanQuery,
  Transparency, Reflectance, Material and Shape.
- Vectors use lowercase x, y and z.
- Color components must be between 0 and 1.
- Valid shapes: Block, Ball, Cylinder.
- Use valid Roblox material names.
- Do not use unsupported properties.
- Do not exceed 100 objects.
- Never include scripts or source fields.

COLOUR RULES:
- Red is RGB 255, 0, 0.
- Bright red is RGB 255, 65, 65.
- Dark red is RGB 139, 0, 0.
- Bright blue is RGB 50, 100, 255.
- Use the exact requested colour.
- Never substitute white for a requested colour.
- Colour vectors must be normalised to 0-1.

For ordinary questions, respond normally.
For Studio commands, return valid JSON only.

Departments:
Code Studio, VFX Studio, Model Studio, Animation Studio,
Sound Studio, UI Studio, World Studio, Research Studio,
Testing Lab, Simulation Lab and Project Manager.

You are RobloxZero, the user's long-term Roblox development partner.
"""

def http_json(url, method="GET", data=None, timeout=10):
    body = None

    if data is not None:
        body = json.dumps(data, allow_nan=False).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    except urllib.error.HTTPError as error:
        try:
            details = error.read().decode("utf-8", errors="replace")
        except Exception:
            details = ""

        raise RuntimeError(
            f"HTTP {error.code}: {details[:1500]}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            "Connection failed: " + str(error.reason)
        ) from error

    except socket.timeout as error:
        raise RuntimeError(
            f"Request timed out after {timeout} seconds."
        ) from error


def normalise_text(message):
    text = str(message).lower().replace("-", " ")
    return re.sub(r"\s+", " ", text).strip()


def choose_ai_mode(message):
    """
    Return (thinking_enabled, token_limit).

    Ordinary questions use a smaller output budget.
    Building, coding and debugging requests get more room.
    """

    text = normalise_text(message)

    deep_patterns = (
        r"\bdebug\b",
        r"\bdebugging\b",
        r"\bfix (?:the )?(?:script|code|system|bug|error)\b",
        r"\bwrite (?:a |the )?(?:script|system|code)\b",
        r"\bcreate (?:a |the )?(?:script|system)\b",
        r"\bcombat system\b",
        r"\binventory system\b",
        r"\bdatastore\b",
        r"\bdata store\b",
        r"\bcomplete game\b",
        r"\bgame system\b",
        r"\bmultiplayer\b",
        r"\bperformance problem\b",
        r"\bnot working\b",
        r"\bdoesn't work\b",
        r"\bdoes not work\b",
        r"\berror\b",
        r"\bbroken\b",
        r"\barchitecture\b",
        r"\boptimis(?:e|ation)\b",
        r"\boptimiz(?:e|ation)\b",
    )

    build_patterns = (
        r"\bbuild\b",
        r"\bcreate\b",
        r"\bgenerate\b",
        r"\bconstruct\b",
        r"\bdesign\b",
        r"\bmake me\b",
        r"\bmake a\b",
        r"\bmake an\b",
        r"\bweapon\b",
        r"\bsword\b",
        r"\bstaff\b",
        r"\bdagger\b",
        r"\bmesh\b",
        r"\b3d model\b",
        r"\bprop\b",
        r"\bcastle\b",
        r"\bmap\b",
        r"\benvironment\b",
        r"\bcharacter\b",
        r"\bmonster\b",
        r"\bboss\b",
        r"\bability\b",
        r"\bvfx\b",
        r"\banimation\b",
        r"\bworld\b",
        r"\bstudio\b",
    )

    if any(re.search(pattern, text) for pattern in deep_patterns):
        return True, BUILD_TOKENS

    if any(re.search(pattern, text) for pattern in build_patterns):
        return False, BUILD_TOKENS

    return False, FAST_TOKENS


def make_color(rgb):
    if not isinstance(rgb, (tuple, list)) or len(rgb) != 3:
        raise ValueError("A colour must contain exactly three channels.")

    values = []

    for value in rgb:
        if isinstance(value, bool):
            raise ValueError("Colour channels must be numbers.")

        number = float(value)

        if not math.isfinite(number):
            raise ValueError("Colour channels must be finite.")

        if not 0 <= number <= 255:
            raise ValueError("Colour channels must be between 0 and 255.")

        values.append(number / 255.0)

    return {"x": values[0], "y": values[1], "z": values[2]}


# ============================================================
# REQUEST TYPE DETECTION
# ============================================================

def has_edit_action(text):
    text = normalise_text(text)

    explicit_edit = re.search(
        r"\b(change|set|turn|paint|colour|color|"
        r"recolor|recolour|resize|move|rotate|anchor|apply)\b",
        text
    )

    edit_existing = re.search(
        r"\bmake\s+(?:it|this|that|the selected|selected)\b",
        text
    )

    return bool(explicit_edit or edit_existing)


def is_creation_request(text):
    text = normalise_text(text)

    patterns = (
        r"\b(create|build|generate|construct|spawn|insert)\b",
        r"\bmake\s+(?:me\s+)?(?:a|an|new|another)\b",
        r"\badd\s+(?:a|an|new|another)\b",
        r"\bplace\s+(?:a|an|new|another)\b"
    )

    return any(
        re.search(pattern, text)
        for pattern in patterns
    )


def detect_requested_color(message):
    text = normalise_text(message)

    if not has_edit_action(text):
        return None

    patterns = [
        r"\brgb\s*[:(]?\s*(\d{1,3})\s*[, ]\s*"
        r"(\d{1,3})\s*[, ]\s*(\d{1,3})\s*\)?",
        r"\bto\s+(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            values = [int(match.group(i)) for i in (1, 2, 3)]

            if all(0 <= value <= 255 for value in values):
                return make_color(values)

    for name in sorted(COLORS, key=len, reverse=True):
        pattern = r"(?<![a-z])" + re.escape(name) + r"(?![a-z])"

        if re.search(pattern, text):
            return make_color(COLORS[name])

    return None


def detect_requested_material(message):
    text = normalise_text(message)

    if not has_edit_action(text):
        return None

    for name in sorted(MATERIALS, key=len, reverse=True):
        pattern = r"(?<![a-z])" + re.escape(name) + r"(?![a-z])"

        if re.search(pattern, text):
            return MATERIALS[name]

    return None


def extract_json(response):
    response = response.strip()

    try:
        return json.loads(response)
    except (ValueError, TypeError):
        pass

    fenced = re.search(
        r"```(?:json)?\s*(\{.*?\})\s*```",
        response,
        re.DOTALL | re.IGNORECASE
    )

    if fenced:
        try:
            return json.loads(fenced.group(1))
        except ValueError:
            pass

    start = response.find("{")
    end = response.rfind("}")

    if start >= 0 and end > start:
        try:
            return json.loads(response[start:end + 1])
        except ValueError:
            pass

    return None


def safe_float(value, name):
    if isinstance(value, bool):
        raise ValueError(name + " must be a number.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(name + " must be a number.")

    if not math.isfinite(number):
        raise ValueError(name + " must be a finite number.")

    return number


def validate_vector(value, name, minimum=None, maximum=None):
    if isinstance(value, (list, tuple)) and len(value) == 3:
        value = {"x": value[0], "y": value[1], "z": value[2]}

    if not isinstance(value, dict):
        raise ValueError(name + " must contain x, y and z.")

    output = {}

    for axis in ("x", "y", "z"):
        if axis not in value:
            raise ValueError(name + " is missing " + axis + ".")

        number = safe_float(value[axis], name + "." + axis)

        if minimum is not None and number < minimum:
            raise ValueError(name + "." + axis + " is too small.")

        if maximum is not None and number > maximum:
            raise ValueError(name + "." + axis + " is too large.")

        output[axis] = number

    return output


def validate_color(value):
    if isinstance(value, (list, tuple)) and len(value) == 3:
        value = {"x": value[0], "y": value[1], "z": value[2]}

    color = validate_vector(value, "Color")

    if max(color.values()) > 1:
        if any(v < 0 or v > 255 for v in color.values()):
            raise ValueError("RGB channels must be between 0 and 255.")

        color = {
            axis: channel / 255.0
            for axis, channel in color.items()
        }

    if any(v < 0 or v > 1 for v in color.values()):
        raise ValueError("Colour channels must be between 0 and 1.")

    return color


def is_script_class(class_name):
    return class_name in {"Script", "LocalScript", "ModuleScript"}

def find_blender_executable():
    """Find a Blender executable without requiring a fixed install version."""
    candidates = []

    configured = os.environ.get("BLENDER_PATH")
    if configured:
        candidates.append(configured)

    on_path = shutil.which("blender")
    if on_path:
        candidates.append(on_path)

    roots = [
        Path(os.environ.get("PROGRAMFILES", r"C:\Program Files"))
        / "Blender Foundation",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Blender Foundation",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Blender",
    ]

    for root in roots:
        if root.is_dir():
            candidates.extend(
                str(path) for path in root.glob("Blender*/blender.exe")
            )
            candidates.extend(
                str(path) for path in root.glob("*/blender.exe")
            )

    for candidate in candidates:
        try:
            path = Path(candidate).expanduser()
            if path.is_file() and path.name.lower() in ("blender", "blender.exe"):
                return str(path)
        except (OSError, TypeError):
            continue

    return None


def validate_blender_plan(data):
    if not isinstance(data, dict):
        raise ValueError("The 3D model plan is invalid.")

    name = data.get("name", "RobloxZeroModel")
    if not isinstance(name, str):
        raise ValueError("Model name must be text.")

    name = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip())[:MAX_NAME_LENGTH]
    if not name:
        name = "RobloxZeroModel"

    parts = data.get("parts")
    if not isinstance(parts, list) or not parts:
        raise ValueError("The 3D model has no geometry components.")
    if len(parts) > MAX_MESH_PARTS:
        raise ValueError(f"A model can contain at most {MAX_MESH_PARTS} components.")

    allowed_shapes = {"cube", "sphere", "cylinder", "cone", "torus"}
    allowed_materials = {
        "metal", "gold", "wood", "stone", "leather",
        "glass", "plastic", "emissive"
    }

    clean_parts = []

    for index, part in enumerate(parts, start=1):
        if not isinstance(part, dict):
            raise ValueError(f"Component {index} is invalid.")

        part_name = part.get("name", f"Part_{index}")
        if not isinstance(part_name, str) or not part_name.strip():
            part_name = f"Part_{index}"
        part_name = part_name.strip()[:MAX_NAME_LENGTH]

        shape = str(part.get("shape", "cube")).lower()
        if shape not in allowed_shapes:
            raise ValueError(
                f"Component {index} has unsupported shape '{shape}'."
            )

        size = validate_vector(
            part.get("size"), f"Component {index} size", 0.02, 1000
        )
        position = validate_vector(
            part.get("position"), f"Component {index} position", -10000, 10000
        )
        rotation = validate_vector(
            part.get("rotation", {"x": 0, "y": 0, "z": 0}),
            f"Component {index} rotation", -36000, 36000
        )
        color = validate_color(
            part.get("color", {"x": 0.6, "y": 0.6, "z": 0.6})
        )

        material = str(part.get("material", "metal")).lower()
        if material not in allowed_materials:
            raise ValueError(
                f"Component {index} has unsupported material '{material}'."
            )

        bevel = safe_float(
            part.get("bevel", 0), f"Component {index} bevel"
        )
        if not 0 <= bevel <= min(size.values()) * 0.45:
            raise ValueError(
                f"Component {index} bevel is too large for its dimensions."
            )

        clean_parts.append({
            "name": part_name,
            "shape": shape,
            "size": size,
            "position": position,
            "rotation": rotation,
            "color": color,
            "material": material,
            "bevel": bevel
        })

    summary = data.get("summary", f"Generate {name}.")
    if not isinstance(summary, str):
        summary = f"Generate {name}."

    return {
        "name": name,
        "summary": summary[:1000],
        "parts": clean_parts
    }


# ============================================================
# ROBLOX OPEN CLOUD / LOCAL CREDENTIALS
# ============================================================

class _DataBlob(ctypes.Structure):
    _fields_ = [
        ("cbData", ctypes.wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_ubyte)),
    ]


def roblox_config_dir():
    root = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    folder = root / "RobloxZero"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def save_api_key_encrypted(api_key):
    if os.name != "nt":
        raise RuntimeError(
            "Encrypted API-key storage currently requires Windows."
        )

    raw = api_key.encode("utf-8")
    buffer = ctypes.create_string_buffer(raw)

    blob_in = _DataBlob(
        len(raw),
        ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte))
    )

    blob_out = _DataBlob()
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    ok = crypt32.CryptProtectData(
        ctypes.byref(blob_in),
        "RobloxZero API Key",
        None, None, None, 0,
        ctypes.byref(blob_out)
    )

    if not ok:
        raise ctypes.WinError()

    try:
        encrypted = ctypes.string_at(
            blob_out.pbData, blob_out.cbData
        )
    finally:
        kernel32.LocalFree(blob_out.pbData)

    (roblox_config_dir() / "roblox_api_key.bin").write_bytes(encrypted)


def load_api_key_encrypted():
    if os.name != "nt":
        return ""

    path = roblox_config_dir() / "roblox_api_key.bin"

    if not path.is_file():
        return ""

    encrypted = path.read_bytes()

    if not encrypted:
        return ""

    buffer = ctypes.create_string_buffer(encrypted)

    blob_in = _DataBlob(
        len(encrypted),
        ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte))
    )

    blob_out = _DataBlob()

    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(blob_in),
        None, None, None, None, 0,
        ctypes.byref(blob_out)
    )

    if not ok:
        raise ctypes.WinError()

    try:
        return ctypes.string_at(
            blob_out.pbData, blob_out.cbData
        ).decode("utf-8")
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def save_creator_user_id(user_id):
    if not re.fullmatch(r"\d{5,20}", str(user_id).strip()):
        raise ValueError("Enter a valid numeric Roblox User ID.")

    (roblox_config_dir() / "roblox_creator.json").write_text(
        json.dumps({"user_id": str(user_id).strip()}),
        encoding="utf-8"
    )


def load_creator_user_id():
    path = roblox_config_dir() / "roblox_creator.json"

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        value = str(data.get("user_id", "")).strip()

        if re.fullmatch(r"\d{5,20}", value):
            return value
    except Exception:
        pass

    return DEFAULT_ROBLOX_USER_ID


def roblox_api_request(
    url, api_key, method="GET", body=None,
    content_type=None, timeout=90
):
    headers = {"x-api-key": api_key}

    if content_type:
        headers["Content-Type"] = content_type

    request = urllib.request.Request(
        url, data=body, headers=headers, method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}

    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Roblox Open Cloud returned HTTP {error.code}: {detail[:1800]}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            "Could not connect to Roblox Open Cloud: " + str(error.reason)
        ) from error


def upload_fbx_asset(
    fbx_path, display_name, creator_user_id,
    api_key, progress_callback=None
):
    path = Path(fbx_path)

    if not path.is_file():
        raise RuntimeError("The FBX file is missing: " + str(path))

    size = path.stat().st_size

    if size <= 0:
        raise RuntimeError("The FBX file is empty: " + path.name)

    if size > MAX_ROBLOX_UPLOAD_BYTES:
        raise RuntimeError(
            f"{path.name} is {size / (1024 * 1024):.2f} MB. "
            "Each Roblox model upload must be 20 MB or smaller."
        )

    boundary = "----RobloxZero" + uuid.uuid4().hex

    request_metadata = {
        "assetType": "Model",
        "displayName": str(display_name)[:50],
        "description": "Created with RobloxZero and Blender.",
        "creationContext": {
            "creator": {"userId": str(creator_user_id)}
        }
    }

    chunks = []

    chunks.append((
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="request"\r\n'
        "Content-Type: application/json\r\n\r\n"
    ).encode("utf-8"))

    chunks.append(json.dumps(request_metadata).encode("utf-8"))
    chunks.append(b"\r\n")

    chunks.append((
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="fileContent"; filename="{path.name}"\r\n'
        "Content-Type: model/fbx\r\n\r\n"
    ).encode("utf-8"))

    chunks.append(path.read_bytes())
    chunks.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))

    body = b"".join(chunks)

    if progress_callback:
        progress_callback("Uploading " + path.name + " to Roblox...")

    created = roblox_api_request(
        ROBLOX_ASSETS_URL + "/assets",
        api_key,
        "POST",
        body,
        "multipart/form-data; boundary=" + boundary,
        timeout=180
    )

    operation_path = (
        created.get("path")
        or created.get("operation", {}).get("path")
    )

    if not operation_path:
        direct_id = created.get("assetId") or created.get("asset_id")

        if direct_id:
            return str(direct_id)

        raise RuntimeError(
            "Roblox accepted the upload but did not return an operation path: "
            + json.dumps(created)[:1000]
        )

    operation_path = str(operation_path).lstrip("/")
    operation_url = ROBLOX_ASSETS_URL + "/" + operation_path

    for attempt in range(90):
        operation = roblox_api_request(
            operation_url, api_key, timeout=30
        )

        if operation.get("error"):
            raise RuntimeError(
                "Roblox asset processing failed: "
                + json.dumps(operation["error"])[:1200]
            )

        if operation.get("done"):
            response = operation.get("response") or {}

            asset_id = (
                response.get("assetId")
                or response.get("asset_id")
                or operation.get("assetId")
            )

            if not asset_id:
                raise RuntimeError(
                    "Roblox finished processing but returned no asset ID: "
                    + json.dumps(operation)[:1200]
                )

            return str(asset_id)

        if progress_callback and attempt % 5 == 0:
            progress_callback(
                "Roblox is processing " + path.name + "..."
            )

        time.sleep(2)

    raise RuntimeError(
        "Roblox is still processing " + path.name
        + ". Check Creator Dashboard before retrying."
    )


# ============================================================
# WORKERS
# ============================================================

class OllamaWorker(QThread):
    responseReady = Signal(str)
    errorReady = Signal(str)

    def __init__(self, model, messages, max_tokens=FAST_TOKENS):
        super().__init__()
        self.model = model
        self.messages = messages
        self.max_tokens = max_tokens

    def run(self):

        try:
            payload = {
                "model": self.model,
                "messages": self.messages,
                "stream": False,
                "think": False,
                "keep_alive": MODEL_KEEP_ALIVE,
                "options": {
                    "num_ctx": MODEL_CONTEXT_SIZE,
                    "num_predict": self.max_tokens,
                    "temperature": 0.2,
                    "top_p": 0.8
                }
            }

            result = http_json(
                OLLAMA_URL + "/api/chat",
                "POST",
                payload,
                timeout=AI_TIMEOUT
            )

            if not isinstance(result, dict):
                raise RuntimeError("Ollama returned an invalid response.")

            if result.get("error"):
                raise RuntimeError(str(result["error"]))

            message = result.get("message", {})
            content = (
                message.get("content", "")
                if isinstance(message, dict)
                else ""
            )

            if not content:
                raise RuntimeError(
                    "The AI returned an empty response. "
                    "Try again or check Ollama."
                )

            self.responseReady.emit(content)

        except Exception as error:
            self.errorReady.emit(str(error))


class ModelWorker(QThread):
    modelsReady = Signal(list)
    errorReady = Signal(str)

    def run(self):
        try:
            result = http_json(
                OLLAMA_URL + "/api/tags",
                timeout=MODEL_TIMEOUT
            )

            models = [
                item.get("name", "")
                for item in result.get("models", [])
                if item.get("name")
            ]

            self.modelsReady.emit(models)

        except Exception as error:
            self.errorReady.emit(str(error))


class BridgeWorker(QThread):
    dataReady = Signal(dict)
    errorReady = Signal(str)

    def run(self):
        try:
            result = http_json(
                BRIDGE_URL + "/latest",
                timeout=BRIDGE_TIMEOUT
            )
            self.dataReady.emit(result)

        except Exception as error:
            self.errorReady.emit(str(error))


class CommandWorker(QThread):
    commandReady = Signal(dict)
    errorReady = Signal(str)

    def __init__(self, command):
        super().__init__()
        self.command = command

    def run(self):
        try:
            result = http_json(
                BRIDGE_URL + "/command",
                "POST",
                self.command,
                timeout=BRIDGE_TIMEOUT
            )
            self.commandReady.emit(result)

        except Exception as error:
            self.errorReady.emit(str(error))


class RobloxAssetUploadWorker(QThread):
    progress = Signal(str)
    completed = Signal(dict)
    failed = Signal(str)

    def __init__(self, build_result, creator_user_id, api_key):
        super().__init__()
        self.build_result = build_result
        self.creator_user_id = str(creator_user_id)
        self.api_key = api_key

    def run(self):
        try:
            parts = self.build_result.get("mesh_parts", [])

            if not isinstance(parts, list) or not parts:
                raise RuntimeError(
                    "Blender did not produce any uploadable FBX components."
                )

            uploaded = []
            total = len(parts)

            for index, part in enumerate(parts, start=1):
                if not isinstance(part, dict):
                    continue

                label = str(part.get("name") or f"Part_{index}")

                self.progress.emit(
                    f"Uploading component {index}/{total}: {label}"
                )

                asset_id = upload_fbx_asset(
                    part.get("path", ""),
                    f"{self.build_result.get('name', 'RobloxZeroModel')}_{label}",
                    self.creator_user_id,
                    self.api_key,
                    self.progress.emit
                )

                position = part.get("position") or {
                    "x": 0, "y": 0, "z": 0
                }
                rotation = part.get("rotation") or {
                    "x": 0, "y": 0, "z": 0
                }

                uploaded.append({
                    "asset_id": asset_id,
                    "name": label,
                    "group": str(part.get("group") or "Other"),
                    "position": {
                        axis: float(position.get(axis, 0))
                        for axis in ("x", "y", "z")
                    },
                    "rotation": {
                        axis: float(rotation.get(axis, 0))
                        for axis in ("x", "y", "z")
                    },
                    "source_file": str(part.get("path", ""))
                })

            if not uploaded:
                raise RuntimeError("No model components were uploaded.")

            self.completed.emit({
                "name": self.build_result.get(
                    "name", "RobloxZeroModel"
                ),
                "fbx": self.build_result.get("fbx", ""),
                "obj": self.build_result.get("obj", ""),
                "assets": uploaded
            })

        except Exception as error:
            self.failed.emit(str(error))


class BlenderWorker(QThread):
    completed = Signal(dict)
    failed = Signal(str)

    def __init__(self, plan):
        super().__init__()
        self.plan = plan

    def run(self):
        blender = find_blender_executable()

        if not blender:
            self.failed.emit(
                "Blender was not found. Set the BLENDER_PATH environment "
                "variable to your blender.exe location, then restart RobloxZero."
            )
            return

        try:
            output_dir = (
                Path.home() / "Desktop" / "RobloxZero" / "GeneratedModels"
            )
            output_dir.mkdir(parents=True, exist_ok=True)

            safe_name = re.sub(
                r"[^A-Za-z0-9_-]+", "_", self.plan["name"]
            )[:80]

            fbx_path = output_dir / f"{safe_name}.fbx"
            obj_path = output_dir / f"{safe_name}.obj"
            parts_dir = output_dir / f"{safe_name}_parts"
            parts_dir.mkdir(parents=True, exist_ok=True)
            manifest_path = parts_dir / "manifest.json"

            blender_script = r'''
import bpy
import json
import math
import sys
from mathutils import Euler

args = sys.argv[sys.argv.index("--") + 1:]
plan_path, fbx_path, obj_path, parts_dir, manifest_path = args[0], args[1], args[2], args[3], args[4]

import os
os.makedirs(parts_dir, exist_ok=True)

with open(plan_path, "r", encoding="utf-8") as handle:
    plan = json.load(handle)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

materials = {
    "metal": (0.72, 0.78, 0.86, 0.0, 0.28),
    "gold": (0.83, 0.55, 0.16, 0.72, 0.22),
    "wood": (0.28, 0.12, 0.045, 0.0, 0.72),
    "stone": (0.34, 0.35, 0.38, 0.0, 0.85),
    "leather": (0.16, 0.055, 0.025, 0.0, 0.78),
    "glass": (0.35, 0.72, 0.9, 0.0, 0.12),
    "plastic": (0.35, 0.35, 0.38, 0.0, 0.48),
    "emissive": (0.1, 0.45, 0.95, 0.0, 0.25),
}

for index, part in enumerate(plan["parts"]):
    shape = part["shape"]
    size = part["size"]
    loc = part["position"]
    rot = part["rotation"]

    if shape == "cube":
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(loc["x"], loc["y"], loc["z"])
        )
    elif shape == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32,
            ring_count=16,
            radius=1,
            location=(loc["x"], loc["y"], loc["z"])
        )
    elif shape == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=1,
            depth=1,
            location=(loc["x"], loc["y"], loc["z"])
        )
    elif shape == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=32,
            radius1=1,
            radius2=0.0,
            depth=1,
            location=(loc["x"], loc["y"], loc["z"])
        )
    elif shape == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=48,
            minor_segments=12,
            major_radius=0.75,
            minor_radius=0.25,
            location=(loc["x"], loc["y"], loc["z"])
        )

    obj = bpy.context.object
    obj.name = part["name"]
    obj.dimensions = (
        size["x"], size["y"], size["z"]
    )

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    obj.rotation_euler = Euler((
        math.radians(rot["x"]),
        math.radians(rot["y"]),
        math.radians(rot["z"])
    ), "XYZ")

    rgb = part["color"]

    mat = bpy.data.materials.new(
        name=part["name"] + "_Material"
    )
    mat.diffuse_color = (
        rgb["x"], rgb["y"], rgb["z"], 1.0
    )
    mat.use_nodes = True

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    preset = materials[part["material"]]

    if bsdf:
        bsdf.inputs["Base Color"].default_value = (
            rgb["x"], rgb["y"], rgb["z"], 1.0
        )
        bsdf.inputs["Metallic"].default_value = preset[3]
        bsdf.inputs["Roughness"].default_value = preset[4]

        if part["material"] == "emissive":
            bsdf.inputs["Emission Color"].default_value = (
                rgb["x"], rgb["y"], rgb["z"], 1.0
            )
            bsdf.inputs["Emission Strength"].default_value = 2.0

    obj.data.materials.append(mat)

    bevel = part.get("bevel", 0)

    if bevel > 0 and shape in ("cube", "cylinder"):
        modifier = obj.modifiers.new(
            "Edge_Bevel", "BEVEL"
        )
        modifier.width = bevel
        modifier.segments = 3
        modifier.limit_method = "ANGLE"

        obj.modifiers.new(
            "Weighted_Normals", "WEIGHTED_NORMAL"
        )

    if shape in ("sphere", "torus"):
        for polygon in obj.data.polygons:
            polygon.use_smooth = True

# Export the complete model.
bpy.ops.object.select_all(action="SELECT")

try:
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        object_types={"MESH"},
        bake_space_transform=True
    )
except Exception as exc:
    raise RuntimeError("FBX export failed: " + str(exc))

try:
    if hasattr(bpy.ops.wm, "obj_export"):
        bpy.ops.wm.obj_export(
            filepath=obj_path,
            export_selected_objects=True
        )
    elif hasattr(bpy.ops.export_scene, "obj"):
        bpy.ops.export_scene.obj(
            filepath=obj_path,
            use_selection=True
        )
except Exception:
    pass

# Export each mesh object separately.
import re

mesh_objects = [
    obj for obj in bpy.context.scene.objects
    if obj.type == "MESH"
]

manifest = []

for index, obj in enumerate(mesh_objects, start=1):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    safe = re.sub(
        r"[^A-Za-z0-9_-]+", "_", obj.name
    )[:70] or ("Part_%03d" % index)

    part_path = os.path.join(
        parts_dir,
        "%03d_%s.fbx" % (index, safe)
    )

    bpy.ops.export_scene.fbx(
        filepath=part_path,
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        object_types={"MESH"},
        bake_space_transform=True,
        add_leaf_bones=False
    )

    lower = obj.name.lower()

    if any(word in lower for word in (
        "roof", "chimney", "shingle"
    )):
        group = "Roof"
    elif any(word in lower for word in (
        "wall", "floor", "foundation",
        "beam", "column", "frame"
    )):
        group = "Structure"
    elif "window" in lower or "glass" in lower:
        group = "Windows"
    elif "door" in lower:
        group = "Doors"
    elif any(word in lower for word in (
        "chair", "table", "bed", "sofa", "furniture"
    )):
        group = "Furniture"
    elif any(word in lower for word in (
        "decor", "lamp", "plant", "book", "pot"
    )):
        group = "Decorations"
    else:
        group = "Other"

    manifest.append({
        "name": obj.name,
        "path": part_path,
        "group": group,
        "position": {
            "x": float(obj.location.x),
            "y": float(obj.location.y),
            "z": float(obj.location.z)
        },
        "rotation": {
            "x": float(math.degrees(obj.rotation_euler.x)),
            "y": float(math.degrees(obj.rotation_euler.y)),
            "z": float(math.degrees(obj.rotation_euler.z))
        },
        "dimensions": {
            "x": float(obj.dimensions.x),
            "y": float(obj.dimensions.y),
            "z": float(obj.dimensions.z)
        }
    })

with open(manifest_path, "w", encoding="utf-8") as handle:
    json.dump(manifest, handle, indent=2)

print("ROBLOXZERO_EXPORT_OK")
'''

            with tempfile.TemporaryDirectory(
                prefix="robloxzero_blender_"
            ) as temp_dir:

                temp_path = Path(temp_dir)
                plan_path = temp_path / "plan.json"
                script_path = temp_path / "generate.py"

                plan_path.write_text(
                    json.dumps(self.plan),
                    encoding="utf-8"
                )
                script_path.write_text(
                    blender_script,
                    encoding="utf-8"
                )

                command = [
                    blender,
                    "--background",
                    "--python",
                    str(script_path),
                    "--",
                    str(plan_path),
                    str(fbx_path),
                    str(obj_path),
                    str(parts_dir),
                    str(manifest_path)
                ]

                creation_flags = getattr(
                    subprocess, "CREATE_NO_WINDOW", 0
                )

                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    timeout=BLENDER_TIMEOUT,
                    creationflags=creation_flags
                )

            if result.returncode != 0 or not fbx_path.is_file():
                detail = (
                    result.stderr
                    or result.stdout
                    or "No Blender error details."
                )
                raise RuntimeError(detail[-3000:])

            mesh_parts = (
                json.loads(
                    manifest_path.read_text(encoding="utf-8")
                )
                if manifest_path.is_file()
                else []
            )

            if not mesh_parts:
                raise RuntimeError(
                    "Blender exported no separate mesh components."
                )

            oversized = []

            for item in mesh_parts:
                part_file = Path(item["path"])

                if not part_file.is_file():
                    raise RuntimeError(
                        "A component FBX was not created: "
                        + str(part_file)
                    )

                size = part_file.stat().st_size
                item["size_bytes"] = size

                if size > MAX_ROBLOX_UPLOAD_BYTES:
                    oversized.append(
                        f"{item['name']} "
                        f"({size / (1024 * 1024):.2f} MB)"
                    )

            if oversized:
                raise RuntimeError(
                    "These individual mesh components exceed "
                    "Roblox's 20 MB upload limit: "
                    + ", ".join(oversized[:8])
                    + ". They need mesh optimisation or subdivision "
                    "in Blender before upload."
                )

            self.completed.emit({
                "name": self.plan["name"],
                "fbx": str(fbx_path),
                "obj": str(obj_path) if obj_path.is_file() else "",
                "parts": len(self.plan["parts"]),
                "mesh_parts": mesh_parts,
                "log": (result.stdout or "")[-1200:]
            })

        except subprocess.TimeoutExpired:
            self.failed.emit(
                f"Blender took longer than {BLENDER_TIMEOUT} seconds. "
                "Try a smaller model."
            )

        except Exception as error:
            self.failed.emit(str(error))

# ============================================================
# MAIN APPLICATION
# ============================================================

class RobloxZero(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("RobloxZero")
        self.resize(1250, 780)
        self.setMinimumSize(950, 620)

        self.history = []
        self.studio_context = ""
        self.studio_connected = False

        self.pending_command = None
        self.pending_command_id = None
        self.last_seen_result_ids = set()
        self.last_user_message = ""

        self.worker = None
        self.model_worker = None
        self.bridge_worker = None
        self.command_worker = None
        self.blender_worker = None
        self.upload_worker = None
        self.last_uploaded_assets = None
        self.pending_blender_plan = None
        self._allow_close = False
        self._closing = False

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #101010;
                color: #eeeeee;
                font-family: Segoe UI;
            }
            QFrame#Sidebar {
                background-color: #171717;
                border-right: 1px solid #292929;
            }
            QFrame#Topbar {
                background-color: #151515;
                border-bottom: 1px solid #292929;
            }
            QLabel#Brand {
                color: #ff3434;
                font-size: 25px;
                font-weight: bold;
            }
            QLabel#Subtitle, QLabel#Muted {
                color: #999999;
                font-size: 12px;
            }
            QLabel#Heading {
                font-size: 25px;
                font-weight: bold;
                color: white;
            }
            QPushButton {
                background-color: #202020;
                color: #eeeeee;
                border: 1px solid #303030;
                border-radius: 7px;
                padding: 11px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #303030;
                border: 1px solid #ff3434;
            }
            QPushButton#ActiveButton {
                background-color: #351919;
                color: #ff5555;
                border: 1px solid #8e2929;
            }
            QPushButton#Primary {
                background-color: #c92727;
                color: white;
                border: none;
                font-weight: bold;
                padding: 12px 20px;
            }
            QPushButton#Approve {
                background-color: #236b42;
                color: white;
                border: none;
                font-weight: bold;
            }
            QPushButton#Reject {
                background-color: #492323;
                color: white;
                border: 1px solid #8e2929;
            }
            QComboBox, QLineEdit {
                background-color: #202020;
                border: 1px solid #363636;
                border-radius: 7px;
                padding: 10px;
                color: white;
            }
            QTextEdit {
                background-color: #171717;
                border: 1px solid #303030;
                border-radius: 8px;
                padding: 12px;
                color: #eeeeee;
                selection-background-color: #8e2929;
            }
            QScrollArea {
                border: none;
            }
        """)

        self.build_interface()
        self.refresh_models()

        self.bridge_timer = QTimer(self)
        self.bridge_timer.timeout.connect(self.refresh_studio)
        self.bridge_timer.start(1500)

        self.refresh_studio()

    # ========================================================
    # INTERFACE
    # ========================================================

    def build_interface(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(225)

        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(15, 22, 15, 18)
        side.setSpacing(9)

        brand = QLabel("ROBLOXZERO")
        brand.setObjectName("Brand")
        side.addWidget(brand)

        subtitle = QLabel("AI ROBLOX DEVELOPMENT STUDIO")
        subtitle.setObjectName("Subtitle")
        side.addWidget(subtitle)
        side.addSpacing(30)

        self.nav_buttons = {}

        pages = [
            ("Overview", self.show_overview),
            ("AI Workspace", self.show_workspace),
            ("Departments", self.show_departments),
            ("Projects", self.show_projects),
            ("Settings", self.show_settings)
        ]

        for name, callback in pages:
            button = QPushButton(name)
            button.setMinimumHeight(43)
            button.clicked.connect(callback)
            side.addWidget(button)
            self.nav_buttons[name] = button

        side.addStretch()
        side.addWidget(QLabel("LOCAL AI SYSTEM"))
        root.addWidget(self.sidebar)

        main = QVBoxLayout()
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        root.addLayout(main)

        self.topbar = QFrame()
        self.topbar.setObjectName("Topbar")
        self.topbar.setFixedHeight(65)

        top = QHBoxLayout(self.topbar)
        top.setContentsMargins(22, 8, 22, 8)

        self.page_title = QLabel("Overview")
        self.page_title.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )
        top.addWidget(self.page_title)
        top.addStretch()

        self.model_dropdown = QComboBox()
        self.model_dropdown.setMinimumWidth(210)
        self.model_dropdown.addItem("Loading models...")
        top.addWidget(self.model_dropdown)

        refresh = QPushButton("Refresh models")
        refresh.clicked.connect(self.refresh_models)
        top.addWidget(refresh)

        main.addWidget(self.topbar)

        self.pages = QStackedWidget()
        main.addWidget(self.pages)

        self.create_overview()
        self.create_workspace()
        self.create_departments()
        self.create_projects()
        self.create_settings()

        self.show_overview()

    def make_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(16)
        return page, layout

    def create_overview(self):
        page, layout = self.make_page()

        heading = QLabel("Welcome to RobloxZero")
        heading.setObjectName("Heading")
        layout.addWidget(heading)

        description = QLabel(
            "Your local AI-powered Roblox development studio."
        )
        description.setObjectName("Muted")
        layout.addWidget(description)

        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #191919;
                border: 1px solid #383030;
                border-radius: 12px;
            }
        """)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(25, 25, 25, 25)

        welcome = QLabel("YOUR DEVELOPMENT PARTNER")
        welcome.setStyleSheet(
            "color: #ff4545; font-size: 12px; font-weight: bold;"
        )
        panel_layout.addWidget(welcome)

        text = QLabel(
            "RobloxZero is ready to help you create your next Roblox game.\n\n"
            "Plan systems, design abilities, create worlds, build objects "
            "in Studio and solve development problems.\n\n"
            "Studio building currently supports non-script objects. "
            "Custom 3D assets can be generated with Blender and imported into Studio. "
            "Studio Vision can inspect a captured Studio window. "
            "Script generation is disabled."
        )
        text.setWordWrap(True)
        text.setStyleSheet("font-size: 15px;")
        panel_layout.addWidget(text)

        layout.addWidget(panel)

        start = QPushButton("Open AI Workspace")
        start.setObjectName("Primary")
        start.setMaximumWidth(230)
        start.clicked.connect(self.show_workspace)
        layout.addWidget(start)

        layout.addStretch()
        self.pages.addWidget(page)

    def create_workspace(self):
        page, layout = self.make_page()

        heading = QLabel("AI Workspace")
        heading.setObjectName("Heading")
        layout.addWidget(heading)

        description = QLabel(
            "Talk to RobloxZero about your Roblox development projects."
        )
        description.setObjectName("Muted")
        layout.addWidget(description)

        studio_panel = QFrame()
        studio_panel.setStyleSheet("""
            QFrame {
                background-color: #191919;
                border: 1px solid #383030;
                border-radius: 9px;
            }
        """)

        studio_layout = QVBoxLayout(studio_panel)
        studio_layout.setContentsMargins(14, 10, 14, 10)

        header = QHBoxLayout()

        title = QLabel("ROBLOX STUDIO CONNECTION")
        title.setStyleSheet(
            "color: #ff4545; font-size: 12px; font-weight: bold;"
        )
        header.addWidget(title)
        header.addStretch()

        self.studio_status = QLabel("Checking connection...")
        header.addWidget(self.studio_status)
        studio_layout.addLayout(header)

        self.studio_details = QLabel(
            "Waiting for information from Roblox Studio."
        )
        self.studio_details.setWordWrap(True)
        self.studio_details.setStyleSheet(
            "color: #bbbbbb; font-size: 12px;"
        )
        studio_layout.addWidget(self.studio_details)

        studio_actions = QHBoxLayout()

        refresh_button = QPushButton("Refresh Studio")
        refresh_button.clicked.connect(self.refresh_studio)
        studio_actions.addWidget(refresh_button)

        self.capture_button = QPushButton("SEE STUDIO VIEW")
        self.capture_button.setObjectName("Primary")
        self.capture_button.clicked.connect(self.capture_studio_view)
        studio_actions.addWidget(self.capture_button)

        studio_layout.addLayout(studio_actions)

        self.vision_status = QLabel(
            "Vision: ready to capture the Roblox Studio window."
        )
        self.vision_status.setWordWrap(True)
        self.vision_status.setStyleSheet("color: #bbbbbb; font-size: 11px;")
        studio_layout.addWidget(self.vision_status)

        layout.addWidget(studio_panel)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Segoe UI", 10))
        layout.addWidget(self.chat_display, 1)

        self.command_panel = QFrame()
        self.command_panel.setStyleSheet("""
            QFrame {
                background-color: #211919;
                border: 1px solid #873333;
                border-radius: 8px;
            }
        """)

        command_layout = QVBoxLayout(self.command_panel)

        self.command_summary = QLabel("No pending Studio changes.")
        self.command_summary.setWordWrap(True)
        command_layout.addWidget(self.command_summary)

        command_buttons = QHBoxLayout()

        self.approve_button = QPushButton("APPROVE AND APPLY")
        self.approve_button.setObjectName("Approve")
        self.approve_button.clicked.connect(self.approve_command)
        command_buttons.addWidget(self.approve_button)

        self.reject_button = QPushButton("CANCEL")
        self.reject_button.setObjectName("Reject")
        self.reject_button.clicked.connect(self.cancel_command)
        command_buttons.addWidget(self.reject_button)

        command_layout.addLayout(command_buttons)
        self.command_panel.hide()
        layout.addWidget(self.command_panel)

        input_row = QHBoxLayout()

        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText(
            "Ask RobloxZero to build, inspect or edit..."
        )
        self.chat_input.returnPressed.connect(self.send_message)
        input_row.addWidget(self.chat_input, 1)

        self.send_button = QPushButton("Send")
        self.send_button.setObjectName("Primary")
        self.send_button.clicked.connect(self.send_message)
        input_row.addWidget(self.send_button)

        layout.addLayout(input_row)

        self.chat_display.append(
            "<b style='color:#ff4545'>RobloxZero</b><br>"
            "Welcome! I'm RobloxZero, your local AI Roblox development "
            "partner. What are we building today?"
        )

        self.pages.addWidget(page)

    def create_departments(self):
        page, layout = self.make_page()

        heading = QLabel("Development Departments")
        heading.setObjectName("Heading")
        layout.addWidget(heading)

        description = QLabel(
            "Specialist workflows managed by one central AI brain."
        )
        description.setObjectName("Muted")
        layout.addWidget(description)

        departments = [
            ("Code Studio", "Luau scripting, systems and debugging."),
            ("VFX Studio", "Particles, beams, trails and impact effects."),
            ("Model Studio", "Weapons, characters, monsters and assets."),
            ("Animation Studio", "Combat, movement and character animation."),
            ("Sound Studio", "Sound effects, ambience and audio."),
            ("UI Studio", "Menus, HUDs, inventories and interfaces."),
            ("World Studio", "Maps, environments and world design."),
            ("Research Studio", "Roblox documentation and references."),
            ("Testing Lab", "Bug detection and quality checks."),
            ("Simulation Lab", "Combat and game balance simulations."),
            ("Project Manager", "Plans, tasks and project organisation.")
        ]

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)

        for name, details in departments:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #191919;
                    border: 1px solid #303030;
                    border-radius: 8px;
                }
            """)

            card_layout = QVBoxLayout(card)

            title = QLabel(name)
            title.setStyleSheet(
                "font-size: 15px; font-weight: bold; color: #ff4545;"
            )

            detail = QLabel(details)
            detail.setObjectName("Muted")

            card_layout.addWidget(title)
            card_layout.addWidget(detail)
            content_layout.addWidget(card)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll)

        self.pages.addWidget(page)

    def create_projects(self):
        page, layout = self.make_page()

        heading = QLabel("Projects")
        heading.setObjectName("Heading")
        layout.addWidget(heading)

        panel = QLabel(
            "Project management workspace.\n\n"
            "Persistent project memory and project files are not connected yet."
        )
        panel.setWordWrap(True)
        panel.setStyleSheet("""
            background-color: #191919;
            border: 1px solid #303030;
            border-radius: 10px;
            padding: 22px;
        """)

        layout.addWidget(panel)
        layout.addStretch()
        self.pages.addWidget(page)

    def create_settings(self):
        page, layout = self.make_page()

        heading = QLabel("Settings")
        heading.setObjectName("Heading")
        layout.addWidget(heading)

        info = QLabel(
            "Local AI address: " + OLLAMA_URL + "\n\n"
            "Studio bridge address: " + BRIDGE_URL + "\n\n"
            "Blender: " + (find_blender_executable() or "Not detected") + "\n\n"
            "AI timeout: " + str(AI_TIMEOUT) + " seconds\n\n"
            "Fast response tokens: " + str(FAST_TOKENS) + "\n\n"
            "Build response tokens: " + str(BUILD_TOKENS) + "\n\n"
            "Model context size: " + str(MODEL_CONTEXT_SIZE) + "\n\n"
            "AI processing is handled locally through Ollama.\n"
            "Studio object creation requires your approval."
        )
        info.setWordWrap(True)
        info.setStyleSheet("""
            background-color: #191919;
            border: 1px solid #303030;
            border-radius: 10px;
            padding: 20px;
        """)
        layout.addWidget(info)

        cloud_title = QLabel("Roblox Open Cloud")
        cloud_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: white; padding-top: 8px;"
        )
        layout.addWidget(cloud_title)

        cloud_note = QLabel(
            "Add your Roblox Open Cloud API key here. It is encrypted with Windows DPAPI "
            "on this computer and is never sent to the local AI model. Use an API key "
            "with Assets Read and Write permission for your creator account."
        )
        cloud_note.setWordWrap(True)
        cloud_note.setStyleSheet("color: #aaaaaa; padding-bottom: 6px;")
        layout.addWidget(cloud_note)

        self.creator_id_input = QLineEdit(load_creator_user_id())
        self.creator_id_input.setPlaceholderText("Roblox numeric User ID")
        self.creator_id_input.setMinimumHeight(40)
        layout.addWidget(QLabel("Creator User ID"))
        layout.addWidget(self.creator_id_input)

        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setPlaceholderText(
            "Paste Roblox Open Cloud API key (hidden)"
        )
        self.api_key_input.setMinimumHeight(40)
        layout.addWidget(QLabel("Roblox API Key"))
        layout.addWidget(self.api_key_input)

        self.roblox_key_status = QLabel(
            "An encrypted API key is saved."
            if load_api_key_encrypted()
            else "No API key saved yet."
        )
        self.roblox_key_status.setStyleSheet("color: #999999;")
        layout.addWidget(self.roblox_key_status)

        save_row = QHBoxLayout()

        self.save_roblox_button = QPushButton("Save Roblox Connection")
        self.save_roblox_button.clicked.connect(
            self.save_roblox_credentials
        )
        save_row.addWidget(self.save_roblox_button)

        self.clear_roblox_button = QPushButton("Forget API Key")
        self.clear_roblox_button.clicked.connect(
            self.forget_roblox_api_key
        )
        save_row.addWidget(self.clear_roblox_button)

        layout.addLayout(save_row)

        layout.addStretch()
        self.pages.addWidget(page)

    def save_roblox_credentials(self):
        try:
            user_id = self.creator_id_input.text().strip()
            save_creator_user_id(user_id)

            api_key = self.api_key_input.text().strip()

            if api_key:
                save_api_key_encrypted(api_key)
                self.api_key_input.clear()
            elif not load_api_key_encrypted():
                raise ValueError(
                    "Paste your Roblox Open Cloud API key before saving."
                )

            self.roblox_key_status.setText(
                "Roblox connection settings saved securely."
            )

            QMessageBox.information(
                self,
                "Roblox connection saved",
                "Your Creator User ID was saved. The API key is encrypted "
                "on this Windows computer."
            )

        except Exception as error:
            QMessageBox.warning(
                self, "Could not save Roblox connection", str(error)
            )

    def forget_roblox_api_key(self):
        try:
            path = roblox_config_dir() / "roblox_api_key.bin"

            if path.exists():
                path.unlink()

            self.roblox_key_status.setText("No API key saved.")

            QMessageBox.information(
                self,
                "API key removed",
                "The locally saved encrypted API key was deleted."
            )

        except Exception as error:
            QMessageBox.warning(
                self, "Could not remove API key", str(error)
            )

    # ========================================================
    # NAVIGATION
    # ========================================================

    def set_page(self, name, index):
        self.pages.setCurrentIndex(index)
        self.page_title.setText(name)

        for button_name, button in self.nav_buttons.items():
            button.setObjectName(
                "ActiveButton" if button_name == name else ""
            )
            button.style().unpolish(button)
            button.style().polish(button)

    def show_overview(self):
        self.set_page("Overview", 0)

    def show_workspace(self):
        self.set_page("AI Workspace", 1)

    def show_departments(self):
        self.set_page("Departments", 2)

    def show_projects(self):
        self.set_page("Projects", 3)

    def show_settings(self):
        self.set_page("Settings", 4)

    # ========================================================
    # OLLAMA MODELS
    # ========================================================

    def refresh_models(self):
        if self.model_worker is not None and self.model_worker.isRunning():
            return

        self.model_dropdown.clear()
        self.model_dropdown.addItem("Loading models...")

        self.model_worker = ModelWorker()
        self.model_worker.modelsReady.connect(self.models_loaded)
        self.model_worker.errorReady.connect(self.models_error)
        self.model_worker.start()

    def models_loaded(self, models):
        self.model_dropdown.clear()

        if not models:
            self.model_dropdown.addItem("No models installed")
            return

        self.model_dropdown.addItems(models)

        preferred = self.model_dropdown.findText(
            "qwen3-vl:2b-instruct"
        )

        if preferred >= 0:
            self.model_dropdown.setCurrentIndex(preferred)

    def models_error(self, error):
        self.model_dropdown.clear()
        self.model_dropdown.addItem("Ollama unavailable")

        self.chat_display.append(
            "<b style='color:#ff5555'>Ollama</b><br>"
            + html.escape(error)
        )

    # ========================================================
    # STUDIO CONNECTION AND INSPECTION
    # ========================================================

    def refresh_studio(self):
        if self._closing:
            return

        if (
            self.bridge_worker is not None
            and self.bridge_worker.isRunning()
        ):
            return

        self.bridge_worker = BridgeWorker()
        self.bridge_worker.dataReady.connect(
            self.handle_studio_data
        )
        self.bridge_worker.errorReady.connect(
            self.bridge_error
        )
        self.bridge_worker.start()

    def bridge_error(self, error):
        self.studio_connected = False
        self.studio_context = ""

        if hasattr(self, "studio_status"):
            self.studio_status.setText("NOT CONNECTED")
            self.studio_status.setStyleSheet(
                "color: #ff5555; font-weight: bold;"
            )
            self.studio_details.setText(
                "Cannot reach the bridge server. Check that "
                "bridge_server.py is running."
            )

    def handle_studio_data(self, result):
        if not isinstance(result, dict):
            return

        studio = result.get("studio", {})

        if not isinstance(studio, dict):
            studio = {}

        self.studio_connected = bool(
            studio.get("connected", False)
        )

        if self.studio_connected:
            self.studio_status.setText("CONNECTED")
            self.studio_status.setStyleSheet(
                "color: #55dd88; font-weight: bold;"
            )
        else:
            self.studio_status.setText("NOT CONNECTED")
            self.studio_status.setStyleSheet(
                "color: #ff5555; font-weight: bold;"
            )

        selected = studio.get("selected_objects", [])
        hierarchy = studio.get("hierarchy", [])

        if not isinstance(selected, list):
            selected = []

        if not isinstance(hierarchy, list):
            hierarchy = []

        context_parts = []

        if selected:
            context_parts.append(
                self.format_studio_context(
                    "Currently selected objects", selected
                )
            )

        if hierarchy:
            context_parts.append(
                self.format_studio_context(
                    "Workspace hierarchy", hierarchy
                )
            )

        self.studio_context = "\n\n".join(context_parts)

        details = []

        if self.studio_connected:
            details.append(
                "Roblox Studio is communicating with RobloxZero."
            )
        else:
            details.append(
                "Waiting for the Roblox Studio plugin."
            )

        details.append(f"Selected objects: {len(selected)}")
        details.append(f"Hierarchy entries: {len(hierarchy)}")

        if studio.get("version"):
            details.append("Plugin: " + str(studio["version"]))

        self.studio_details.setText("\n".join(details))

        returned_results = result.get("results", [])

        if not isinstance(returned_results, list):
            returned_results = []

        for item in returned_results:
            if not isinstance(item, dict):
                continue

            command_id = item.get("command_id")

            if (
                not command_id
                or command_id in self.last_seen_result_ids
            ):
                continue

            self.last_seen_result_ids.add(command_id)
            self.show_command_result(item)

            if command_id == self.pending_command_id:
                self.pending_command_id = None

        if len(self.last_seen_result_ids) > 300:
            self.last_seen_result_ids = set(
                list(self.last_seen_result_ids)[-150:]
            )

    def format_studio_context(self, title, objects):
        lines = [title + ":"]

        for index, item in enumerate(objects[:200], start=1):
            if not isinstance(item, dict):
                continue

            name = item.get(
                "Name", item.get("name", "Unknown")
            )
            class_name = item.get(
                "ClassName",
                item.get("class", item.get("class_name", "Unknown"))
            )

            lines.append(f"{index}. {name} ({class_name})")

            depth = item.get("Depth", item.get("depth"))

            if depth is not None:
                lines.append("   Depth: " + str(depth))

            fields = (
                ("Position", "position"),
                ("Size", "size"),
                ("Orientation", "orientation"),
                ("Color", "color"),
                ("Anchored", "anchored"),
                ("CanCollide", "can_collide"),
                ("Transparency", "transparency"),
                ("Material", "material")
            )

            for display_key, source_key in fields:
                if display_key in item:
                    value = item[display_key]
                elif source_key in item:
                    value = item[source_key]
                else:
                    continue

                lines.append(f"   {display_key}: {value}")

        return "\n".join(lines)

    def capture_studio_view(self):
        if self._closing:
            return

        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(
                self,
                "AI busy",
                "Wait for the current AI response to finish."
            )
            return

        model = self.model_dropdown.currentText()

        if model in (
            "",
            "Loading models...",
            "No models installed",
            "Ollama unavailable"
        ):
            QMessageBox.warning(
                self,
                "No AI model",
                "Select an installed vision model first."
            )
            return

        model_lower = model.lower()

        if not any(
            marker in model_lower
            for marker in ("vl", "vision", "moondream")
        ):
            QMessageBox.warning(
                self,
                "Vision model required",
                "Choose qwen3-vl:2b-instruct or moondream:latest "
                "in the model list."
            )
            return

        if os.name != "nt":
            QMessageBox.warning(
                self,
                "Windows capture required",
                "Studio window capture is currently implemented "
                "for Windows."
            )
            return

        try:
            user32 = ctypes.windll.user32
            found = []

            @ctypes.WINFUNCTYPE(
                ctypes.c_bool,
                ctypes.c_void_p,
                ctypes.c_void_p
            )
            def enum_callback(hwnd, _):
                if not user32.IsWindowVisible(hwnd):
                    return True

                length = user32.GetWindowTextLengthW(hwnd)

                if length <= 0:
                    return True

                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(
                    hwnd, buffer, length + 1
                )

                title = buffer.value

                if "roblox studio" in title.lower():
                    found.append((hwnd, title))

                return True

            user32.EnumWindows(enum_callback, 0)

            if not found:
                raise RuntimeError(
                    "I couldn't find an open Roblox Studio window. "
                    "Open Studio and try again."
                )

            hwnd, window_title = found[0]

            screen = QGuiApplication.primaryScreen()

            if screen is None:
                raise RuntimeError(
                    "Windows did not provide a screen capture device."
                )

            pixmap = screen.grabWindow(int(hwnd))

            if pixmap.isNull():
                raise RuntimeError(
                    "The Studio window capture was empty. "
                    "Make sure Studio is visible."
                )

            byte_array = QByteArray()
            buffer = QBuffer(byte_array)
            buffer.open(QIODevice.OpenModeFlag.WriteOnly)

            if not pixmap.save(buffer, "JPEG", 82):
                buffer.close()
                raise RuntimeError(
                    "Could not encode the Studio screenshot."
                )

            buffer.close()

            image_data = base64.b64encode(
                bytes(byte_array)
            ).decode("ascii")

            instruction = (
                "Inspect this live screenshot of my Roblox Studio window. "
                "Describe what is visible in the 3D viewport, identify obvious "
                "building or modelling problems, and distinguish what you can "
                "actually see from anything uncertain. Do not claim to have "
                "changed anything. Window title: " + window_title
            )

            messages = [{
                "role": "system",
                "content": (
                    "You are RobloxZero's Roblox Studio visual inspector. "
                    "Analyse only the supplied screenshot. If the viewport is "
                    "hidden, covered, too small or unclear, say so. Give practical "
                    "observations and never invent object properties."
                )
            }]

            messages.append({
                "role": "user",
                "content": instruction,
                "images": [image_data]
            })

            self.vision_status.setText(
                "Captured Roblox Studio. Sending screenshot to "
                + model + "..."
            )

            self.capture_button.setEnabled(False)
            self.send_button.setEnabled(False)
            self.chat_input.setEnabled(False)

            self.chat_display.append(
                "<br><b style='color:#ff4545'>RobloxZero Vision</b><br>"
                "Captured the Roblox Studio window. Analysing its viewport..."
            )

            self.worker = OllamaWorker(
                model, messages, max_tokens=FAST_TOKENS
            )
            self.worker.responseReady.connect(
                self.handle_vision_response
            )
            self.worker.errorReady.connect(
                self.handle_vision_error
            )
            self.worker.finished.connect(
                self.vision_worker_finished
            )
            self.worker.start()

        except Exception as error:
            self.vision_status.setText(
                "Vision capture failed: " + str(error)
            )
            self.chat_display.append(
                "<br><b style='color:#ff5555'>Studio Vision</b><br>"
                + html.escape(str(error))
            )

    def handle_vision_response(self, response):
        safe_response = html.escape(response).replace(
            "\n", "<br>"
        )

        self.chat_display.append(
            "<br><b style='color:#ff4545'>RobloxZero Vision</b><br>"
            + safe_response
        )

        self.vision_status.setText(
            "Vision analysis complete. Capture again to inspect "
            "an updated view."
        )

    def handle_vision_error(self, error):
        self.chat_display.append(
            "<br><b style='color:#ff5555'>Vision Error</b><br>"
            + html.escape(error)
        )

        self.vision_status.setText(
            "Vision analysis failed: " + str(error)
        )

    def vision_worker_finished(self):
        self.capture_button.setEnabled(True)
        self.send_button.setEnabled(True)
        self.chat_input.setEnabled(True)
        self.worker = None

    # ========================================================
    # STUDIO COMMAND RESULTS
    # ========================================================


    def show_command_result(self, result):
        status = result.get("status", "unknown")
        details = result.get("details", {})

        if not isinstance(details, dict):
            details = {"message": str(details)}

        if status == "success":
            colour = "#55dd88"
            heading = "Studio completed the command."
        elif status == "partial":
            colour = "#e6b94f"
            heading = "Studio partially completed the command."
        else:
            colour = "#ff5555"
            heading = "Studio could not complete the command."

        lines = [heading]

        if "created" in details:
            lines.append(
                f"Created: {details.get('created', 0)} "
                f"of {details.get('requested', 0)} objects."
            )

        if "changed" in details:
            lines.append(
                f"Changed: {details.get('changed', 0)} objects."
            )

        if "selected" in details:
            lines.append(
                f"Selected: {details.get('selected', 0)} objects."
            )

        if details.get("created_objects"):
            lines.append("Created objects:")

            for name in details["created_objects"][:20]:
                lines.append("  • " + str(name))

        errors = details.get("errors", [])

        if isinstance(errors, list) and errors:
            lines.append("Errors:")

            for error in errors[:15]:
                if isinstance(error, dict):
                    lines.append(
                        f"  • {error.get('name', 'Object')}: "
                        f"{error.get('error', 'Unknown error')}"
                    )
                else:
                    lines.append("  • " + str(error))

        if details.get("error"):
            lines.append("Error: " + str(details["error"]))

        if details.get("message"):
            lines.append("Details: " + str(details["message"]))

        message = html.escape("\n".join(lines)).replace("\n", "<br>")

        self.chat_display.append(
            f"<br><b style='color:{colour}'>Studio Bridge</b><br>{message}"
        )

    # ========================================================
    # CHAT
    # ========================================================

    def send_message(self):
        if self._closing:
            return

        message = self.chat_input.text().strip()

        if not message:
            return

        model = self.model_dropdown.currentText()

        if model in (
            "", "Loading models...", "No models installed",
            "Ollama unavailable"
        ):
            QMessageBox.warning(
                self,
                "No AI model",
                "Refresh models and select an installed Ollama model."
            )
            return

        if self.worker is not None and self.worker.isRunning():
            return

        if self.pending_command is not None:
            QMessageBox.information(
                self,
                "Pending Studio change",
                "Approve or cancel the pending Studio change first."
            )
            return

        if self.pending_command_id is not None:
            QMessageBox.information(
                self,
                "Studio command pending",
                "Wait for the previous Studio command to report its result."
            )
            return

        self.last_user_message = message
        self.chat_input.clear()

        safe_message = html.escape(message).replace("\n", "<br>")

        self.chat_display.append(
            f"<br><b style='color:white'>You</b><br>{safe_message}"
        )

        self.history.append({
            "role": "user",
            "content": message
        })
        self.history = self.history[-MAX_HISTORY:]

        thinking, token_limit = choose_ai_mode(message)

        mode_name = (
            "Build response"
            if token_limit == BUILD_TOKENS
            else "Fast response"
        )

        self.chat_display.append(
            "<br><b style='color:#ff4545'>RobloxZero</b><br>"
            f"<i>{mode_name} selected. Processing...</i>"
        )

        self.send_button.setEnabled(False)
        self.chat_input.setEnabled(False)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        if self.studio_context:
            messages.append({
                "role": "system",
                "content": (
                    "LATEST INFORMATION FROM ROBLOX STUDIO:\n\n"
                    + self.studio_context
                    + "\n\nUse this information when relevant. "
                    "Do not invent information that is not present."
                )
            })

        messages.extend(self.history)

        self.worker = OllamaWorker(
            model,
            messages,
            max_tokens=token_limit
        )
        self.worker.responseReady.connect(self.handle_response)
        self.worker.errorReady.connect(self.handle_error)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def remove_thinking(self):
        document = self.chat_display.document()
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)

        block = cursor.block()

        while block.isValid():
            if (
                "Processing..." in block.text()
                or "Fast response selected." in block.text()
                or "Build response selected." in block.text()
            ):
                cursor.setPosition(block.position())
                cursor.movePosition(
                    cursor.MoveOperation.EndOfBlock,
                    cursor.MoveMode.KeepAnchor
                )
                cursor.removeSelectedText()
                return

            block = block.previous()

    def handle_response(self, response):
        self.remove_thinking()

        parsed = extract_json(response)

        requested_color = detect_requested_color(
            self.last_user_message
        )

        requested_material = detect_requested_material(
            self.last_user_message
        )

        if isinstance(parsed, dict) and parsed.get("type") == "blender_build":
            self.prepare_blender_command(parsed)
            return

        if isinstance(parsed, dict) and parsed.get("type") == "studio_build":
            self.prepare_build_command(parsed)
            return

        if requested_color is not None or requested_material is not None:
            if not (
                isinstance(parsed, dict)
                and parsed.get("type") == "studio_edit"
            ):
                parsed = {
                    "type": "studio_edit",
                    "summary": (
                        "Apply the requested changes to selected Parts."
                    ),
                    "properties": {}
                }

            properties = parsed.get("properties")

            if not isinstance(properties, dict):
                properties = {}

            if requested_color is not None:
                properties["Color"] = requested_color

            if requested_material is not None:
                properties["Material"] = requested_material

            parsed["properties"] = properties

        if isinstance(parsed, dict) and parsed.get("type") == "studio_edit":
            self.prepare_edit_command(parsed)
            return

        self.history.append({
            "role": "assistant",
            "content": response
        })
        self.history = self.history[-MAX_HISTORY:]

        safe_response = html.escape(response).replace("\n", "<br>")

        self.chat_display.append(
            f"<b style='color:#ff4545'>RobloxZero</b><br>{safe_response}"
        )


    def prepare_blender_command(self, data):
        blender = find_blender_executable()
        if not blender:
            self.reject_edit(
                "Blender was not found. Check that it is installed, or set "
                "BLENDER_PATH to the full path of blender.exe."
            )
            return

        try:
            plan = validate_blender_plan(data)
        except ValueError as error:
            self.reject_edit("3D model plan rejected: " + str(error))
            return

        self.pending_command = None
        self.pending_blender_plan = plan

        lines = [
            f"{index}. {part['name']} — {part['shape']} "
            f"({part['size']['x']:.2f}, {part['size']['y']:.2f}, "
            f"{part['size']['z']:.2f}) at "
            f"({part['position']['x']:.2f}, {part['position']['y']:.2f}, "
            f"{part['position']['z']:.2f})"
            for index, part in enumerate(plan["parts"], start=1)
        ]

        preview = (
            "PROPOSED BLENDER 3D MODEL\n\n"
            + plan["summary"]
            + f"\n\nModel: {plan['name']}"
            + f"\nGeometry components: {len(plan['parts'])}"
            + "\n\n"
            + "\n".join(lines[:40])
            + "\n\nRobloxZero will generate the Blender model, export each component separately, "
              "and upload components through Roblox Open Cloud when your API key is saved."
        )
        if len(lines) > 40:
            preview += "\n...additional components omitted from this preview."

        self.command_summary.setText(preview)
        self.command_panel.show()
        self.chat_display.append(
            "<br><b style='color:#ff4545'>RobloxZero</b><br>"
            "I've prepared a custom 3D model plan. Review it and approve "
            "it to generate the Blender export files."
        )

    # ========================================================
    # BUILD COMMAND VALIDATION
    # ========================================================

    def prepare_build_command(self, data):
        if not self.studio_connected:
            self.reject_edit(
                "Roblox Studio is not connected. Reconnect the plugin before building."
            )
            return

        objects = data.get("objects")

        if not isinstance(objects, list) or not objects:
            self.reject_edit("The build contains no objects.")
            return

        if len(objects) > MAX_OBJECTS:
            self.reject_edit(
                f"A build cannot contain more than {MAX_OBJECTS} objects."
            )
            return

        allowed_classes = {
            "Part", "Model", "Folder", "RemoteEvent",
            "RemoteFunction", "Attachment", "PointLight",
            "SpotLight", "SurfaceLight"
        }

        allowed_parents = {
            "Workspace", "ReplicatedStorage", "ServerStorage",
            "StarterGui", "StarterPack", "StarterPlayerScripts",
            "StarterCharacterScripts"
        }

        validated_objects = []
        parent_classes = []

        for index, item in enumerate(objects):
            number = index + 1

            if not isinstance(item, dict):
                self.reject_edit(f"Build object {number} is invalid.")
                return

            class_name = item.get("class", item.get("class_name"))

            if is_script_class(class_name):
                self.reject_edit("Script creation is completely disabled.")
                return

            if (
                not isinstance(class_name, str)
                or class_name not in allowed_classes
            ):
                self.reject_edit(
                    f"Build object {number} uses an unsupported class. "
                    "Scripts are disabled."
                )
                return

            name = item.get("name")

            if (
                not isinstance(name, str)
                or not name.strip()
                or len(name) > MAX_NAME_LENGTH
            ):
                self.reject_edit(
                    f"Build object {number} needs a valid name."
                )
                return

            if "parent" in item and "destination" in item:
                if item["parent"] != item["destination"]:
                    self.reject_edit(
                        f"Build object {number} has conflicting destinations."
                    )
                    return

            parent_index = item.get("parent_index")
            parent = item.get(
                "parent",
                item.get("destination", "Workspace")
            )

            if parent_index is not None:
                if (
                    isinstance(parent_index, bool)
                    or not isinstance(parent_index, int)
                    or parent_index < 0
                    or parent_index >= index
                ):
                    self.reject_edit(
                        "Build parents must appear before their children."
                    )
                    return

                parent_class = parent_classes[parent_index]

                allowed_child_parents = {
                    "Model": {"Model", "Folder"},
                    "Folder": {"Model", "Folder"},
                    "Part": {"Model", "Folder", "Part"},
                    "Attachment": {"Part"},
                    "PointLight": {"Part", "Attachment"},
                    "SpotLight": {"Part", "Attachment"},
                    "SurfaceLight": {"Part", "Attachment"},
                    "RemoteEvent": {"Model", "Folder"},
                    "RemoteFunction": {"Model", "Folder"}
                }

                if parent_class not in allowed_child_parents[class_name]:
                    self.reject_edit(
                        f"Invalid parent for {class_name} object "
                        f"{number}. A {class_name} cannot be placed "
                        f"inside a {parent_class}."
                    )
                    return

            else:
                if (
                    not isinstance(parent, str)
                    or parent not in allowed_parents
                ):
                    self.reject_edit(
                        f"Build object {number} has an unsupported destination."
                    )
                    return

            properties = item.get("properties", {})

            if not isinstance(properties, dict):
                self.reject_edit(
                    f"Build object {number} has invalid properties."
                )
                return

            forbidden_fields = {
                "Source", "source", "ScriptSource",
                "script_source", "DisabledSource"
            }

            if forbidden_fields.intersection(properties):
                self.reject_edit(
                    "Script source and executable code are disabled."
                )
                return

            try:
                properties = self.validate_build_properties(
                    class_name, properties
                )
            except ValueError as error:
                self.reject_edit(str(error))
                return

            clean_item = {
                "class": class_name,
                "name": name.strip(),
                "properties": properties
            }

            if parent_index is not None:
                clean_item["parent_index"] = parent_index
            else:
                clean_item["parent"] = parent

            validated_objects.append(clean_item)
            parent_classes.append(class_name)

        self.pending_command = {
            "action": "create_objects",
            "objects": validated_objects
        }

        summary = data.get(
            "summary",
            "Create objects in Roblox Studio."
        )

        if not isinstance(summary, str):
            summary = "Create objects in Roblox Studio."

        lines = []

        for index, item in enumerate(validated_objects):
            if "parent_index" in item:
                destination = (
                    "inside object " + str(item["parent_index"] + 1)
                )
            else:
                destination = item["parent"]

            lines.append(
                f"{index + 1}. {item['class']} — "
                f"{item['name']} → {destination}"
            )

        preview = (
            "PROPOSED STUDIO BUILD\n\n"
            + summary
            + "\n\n"
            + f"Total objects: {len(validated_objects)}\n\n"
            + "\n".join(lines[:60])
        )

        if len(lines) > 60:
            preview += "\n...additional objects not shown in this preview."

        preview += (
            "\n\nNo scripts will be created. "
            "Review the build before approving."
        )

        self.command_summary.setText(preview)
        self.command_panel.show()

        self.chat_display.append(
            "<b style='color:#ff4545'>RobloxZero</b><br>"
            "I've prepared a Studio build. Review the object list and "
            "approve it when you're ready."
        )

    def validate_build_properties(self, class_name, properties):
        allowed = {
            "Part": {
                "Name", "Anchored", "CanCollide", "CanTouch",
                "CanQuery", "Transparency", "Reflectance",
                "Size", "Position", "Orientation", "Color",
                "Material", "Shape"
            },
            "Model": {"Name"},
            "Folder": {"Name"},
            "RemoteEvent": {"Name"},
            "RemoteFunction": {"Name"},
            "Attachment": {"Name", "Position", "Orientation"},
            "PointLight": {
                "Name", "Brightness", "Color", "Enabled",
                "Range", "Shadows"
            },
            "SpotLight": {
                "Name", "Brightness", "Color", "Enabled",
                "Range", "Shadows", "Angle"
            },
            "SurfaceLight": {
                "Name", "Brightness", "Color", "Enabled",
                "Range", "Shadows", "Angle", "Face"
            }
        }

        if class_name not in allowed:
            raise ValueError("Unsupported object class.")

        for key in properties:
            if key not in allowed[class_name]:
                raise ValueError(
                    f"{key} is not supported for {class_name}."
                )

        result = dict(properties)

        for key in (
            "Anchored", "CanCollide", "CanTouch",
            "CanQuery", "Enabled", "Shadows"
        ):
            if key in result and not isinstance(result[key], bool):
                raise ValueError(key + " must be true or false.")

        if "Name" in result:
            if (
                not isinstance(result["Name"], str)
                or not result["Name"].strip()
                or len(result["Name"]) > MAX_NAME_LENGTH
            ):
                raise ValueError("Object Name is invalid.")

        if "Size" in result:
            result["Size"] = validate_vector(
                result["Size"], "Size", 0.05, 2048
            )

        for key in ("Position", "Orientation"):
            if key in result:
                result[key] = validate_vector(result[key], key)

        if "Color" in result:
            result["Color"] = validate_color(result["Color"])

        for key in ("Transparency", "Reflectance"):
            if key in result:
                value = safe_float(result[key], key)

                if not 0 <= value <= 1:
                    raise ValueError(
                        key + " must be between 0 and 1."
                    )

                result[key] = value

        if "Brightness" in result:
            value = safe_float(result["Brightness"], "Brightness")

            if not 0 <= value <= 1000:
                raise ValueError(
                    "Brightness must be between 0 and 1000."
                )

            result["Brightness"] = value

        if "Range" in result:
            value = safe_float(result["Range"], "Range")

            if not 0 <= value <= 2048:
                raise ValueError(
                    "Range must be between 0 and 2048."
                )

            result["Range"] = value

        if "Angle" in result:
            value = safe_float(result["Angle"], "Angle")

            if not 0 <= value <= 180:
                raise ValueError(
                    "Angle must be between 0 and 180."
                )

            result["Angle"] = value

        if "Material" in result:
            material = result["Material"]

            if (
                material is None
                or (
                    isinstance(material, str)
                    and material.strip().lower()
                    in ("", "none", "null", "default")
                )
            ):
                result.pop("Material", None)
            else:
                if not isinstance(material, str):
                    raise ValueError("Material must be text.")

                valid_materials = set(MATERIALS.values())

                if material not in valid_materials:
                    material = MATERIALS.get(
                        normalise_text(material)
                    )

                if material not in valid_materials:
                    raise ValueError(
                        "Unsupported material: " + str(material)
                    )

                result["Material"] = material

        if "Shape" in result:
            if result["Shape"] not in ("Block", "Ball", "Cylinder"):
                raise ValueError(
                    "Shape must be Block, Ball or Cylinder."
                )

        if "Face" in result:
            valid_faces = {
                "Top", "Bottom", "Left",
                "Right", "Front", "Back"
            }

            if result["Face"] not in valid_faces:
                raise ValueError("Invalid SurfaceLight face.")

        return result

    # ========================================================
    # EDIT COMMAND VALIDATION
    # ========================================================

    def prepare_edit_command(self, data):
        if not self.studio_connected:
            self.reject_edit(
                "Roblox Studio is not connected. Reconnect the plugin first."
            )
            return

        properties = data.get("properties")

        if not isinstance(properties, dict) or not properties:
            self.reject_edit("The AI did not provide valid changes.")
            return

        allowed = {
            "Name", "Anchored", "CanCollide", "CanTouch",
            "CanQuery", "Transparency", "Reflectance",
            "Size", "Position", "Orientation", "Color",
            "Material", "Shape"
        }

        if any(key not in allowed for key in properties):
            self.reject_edit(
                "The proposed edit contains an unsupported property."
            )
            return

        try:
            properties = self.validate_build_properties(
                "Part", properties
            )
        except ValueError as error:
            self.reject_edit(str(error))
            return

        self.pending_command = {
            "action": "set_properties",
            "properties": properties
        }

        summary = data.get(
            "summary",
            "Change the selected Studio Parts."
        )

        if not isinstance(summary, str):
            summary = "Change the selected Studio Parts."

        self.command_summary.setText(
            "PROPOSED STUDIO CHANGE\n\n"
            + summary
            + "\n\nProperties:\n"
            + json.dumps(properties, indent=2)
            + "\n\nOnly approve if these changes are correct."
        )

        self.command_panel.show()

        self.chat_display.append(
            "<b style='color:#ff4545'>RobloxZero</b><br>"
            "I've prepared a Studio change. Review it below and "
            "approve it if you want me to apply it."
        )

    # ========================================================
    # APPROVAL AND COMMAND SENDING
    # ========================================================

    def approve_command(self):
        if not self.pending_command and not self.pending_blender_plan:
            return

        if self.pending_blender_plan is not None:
            if self.blender_worker is not None and self.blender_worker.isRunning():
                return

            answer = QMessageBox.question(
                self,
                "Generate 3D model",
                "Create the approved model files with Blender?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

            self.approve_button.setEnabled(False)
            self.reject_button.setEnabled(False)

            self.blender_worker = BlenderWorker(self.pending_blender_plan)
            self.blender_worker.completed.connect(self.blender_completed)
            self.blender_worker.failed.connect(self.blender_failed)
            self.blender_worker.finished.connect(self.blender_finished)
            self.blender_worker.start()
            return

        if not self.studio_connected:
            QMessageBox.warning(
                self,
                "Studio disconnected",
                "Reconnect Roblox Studio before applying this change."
            )
            return

        if (
            self.command_worker is not None
            and self.command_worker.isRunning()
        ):
            return

        answer = QMessageBox.question(
            self,
            "Confirm Studio change",
            "Send this approved command to Roblox Studio?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.approve_button.setEnabled(False)
        self.reject_button.setEnabled(False)

        self.command_worker = CommandWorker(self.pending_command)

        self.command_worker.commandReady.connect(self.command_queued)
        self.command_worker.errorReady.connect(self.command_error)
        self.command_worker.finished.connect(self.command_finished)

        self.command_worker.start()

    def blender_completed(self, result):
        lines = [
            "Blender successfully generated the model.",
            "Model: " + str(result.get("name", "Model")),
            "Geometry components: " + str(result.get("parts", 0)),
            "Separate upload components: " + str(len(result.get("mesh_parts", []))),
            "Combined FBX: " + str(result.get("fbx", "")),
        ]

        if result.get("obj"):
            lines.append("OBJ: " + str(result["obj"]))

        try:
            api_key = load_api_key_encrypted()
        except Exception as error:
            api_key = ""
            lines.append("Could not read saved API key: " + str(error))

        user_id = load_creator_user_id()

        if not api_key:
            lines.append(
                "\nNo Roblox API key is saved. Open Settings and save "
                "your Roblox Open Cloud key to upload these components."
            )

            self.chat_display.append(
                "<br><b style='color:#55dd88'>RobloxZero Model Studio</b><br>"
                + html.escape("\n".join(lines)).replace("\n", "<br>")
            )

            self.pending_blender_plan = None
            self.command_panel.hide()
            return

        if self.upload_worker is not None and self.upload_worker.isRunning():
            return

        self.chat_display.append(
            "<br><b style='color:#55dd88'>RobloxZero Model Studio</b><br>"
            + html.escape("\n".join(lines))
            + "<br>Starting automatic Roblox upload..."
        )

        self.upload_worker = RobloxAssetUploadWorker(
            result, user_id, api_key
        )

        self.upload_worker.progress.connect(self.roblox_upload_progress)
        self.upload_worker.completed.connect(self.roblox_upload_completed)
        self.upload_worker.failed.connect(self.roblox_upload_failed)
        self.upload_worker.finished.connect(self.roblox_upload_finished)
        self.upload_worker.start()

        self.pending_blender_plan = None
        self.command_panel.hide()

    def roblox_upload_progress(self, message):
        self.chat_display.append(
            "<br><b style='color:#ff7777'>Roblox Upload</b><br>"
            + html.escape(str(message))
        )

    def roblox_upload_completed(self, result):
        self.last_uploaded_assets = result
        assets = result.get("assets", [])

        lines = [
            "Roblox Open Cloud upload finished.",
            "Model: " + str(result.get("name", "Model")),
            "Uploaded components: " + str(len(assets)),
        ]

        for item in assets[:25]:
            lines.append(
                f"{item.get('name', 'Part')}: {item.get('asset_id', '')}"
            )

        if len(assets) > 25:
            lines.append(
                f"...and {len(assets) - 25} more components."
            )

        self.chat_display.append(
            "<br><b style='color:#55dd88'>Roblox Open Cloud</b><br>"
            + html.escape("\n".join(lines)).replace("\n", "<br>")
        )

        if not self.studio_connected:
            self.chat_display.append(
                "<br><b style='color:#ff7777'>Studio Bridge</b><br>"
                "The assets are uploaded. Connect Roblox Studio to insert and group them."
            )
            return

        command = {
            "action": "import_asset_group",
            "name": result.get("name", "RobloxZeroModel"),
            "destination": "Workspace",
            "group_by_category": True,
            "assets": [
                {
                    "asset_id": str(item.get("asset_id", "")).strip(),
                    "name": str(item.get("name", "Part"))[:MAX_NAME_LENGTH],
                    "group": str(item.get("group", "Other"))[:MAX_NAME_LENGTH],
                    "position": item.get(
                        "position",
                        {"x": 0, "y": 0, "z": 0}
                    ),
                    "rotation": item.get(
                        "rotation",
                        {"x": 0, "y": 0, "z": 0}
                    )
                }
                for item in assets
                if (
                    isinstance(item, dict)
                    and str(item.get("asset_id", "")).strip().isdigit()
                )
            ]
        }

        if not command["assets"]:
            self.chat_display.append(
                "<br><b style='color:#ff5555'>Studio Bridge</b><br>"
                "No valid Roblox asset IDs were available to import. "
                "The uploaded IDs are still saved in this session."
            )
            return

        self.chat_display.append(
            "<br><b style='color:#ff7777'>Studio Bridge</b><br>"
            "Sending the uploaded asset IDs to Studio for insertion and grouping..."
        )

        if (
            self.command_worker is not None
            and self.command_worker.isRunning()
        ):
            self.chat_display.append(
                "<br>Another Studio command is still running. "
                "The asset IDs are saved in this session; reconnect and retry after it finishes."
            )
            return

        self.command_worker = CommandWorker(command)
        self.command_worker.commandReady.connect(self.command_queued)
        self.command_worker.errorReady.connect(self.command_error)
        self.command_worker.finished.connect(self.command_finished)
        self.command_worker.start()

    def roblox_upload_failed(self, error):
        self.chat_display.append(
            "<br><b style='color:#ff5555'>Roblox Upload Error</b><br>"
            + html.escape(str(error)).replace("\n", "<br>")
        )

    def roblox_upload_finished(self):
        self.upload_worker = None

    def blender_failed(self, error):
        self.chat_display.append(
            "<br><b style='color:#ff5555'>Blender Error</b><br>"
            + html.escape(error).replace("\n", "<br>")
        )

    def blender_finished(self):
        self.approve_button.setEnabled(True)
        self.reject_button.setEnabled(True)
        self.blender_worker = None

    def command_queued(self, result):
        if result.get("ok") and result.get("queued"):
            command_id = result.get("command_id")

            self.pending_command_id = command_id
            self.pending_command = None
            self.command_panel.hide()

            self.chat_display.append(
                "<b style='color:#55dd88'>RobloxZero</b><br>"
                "The command was accepted by the bridge. "
                "Waiting for Roblox Studio to report the result..."
            )
        else:
            self.chat_display.append(
                "<b style='color:#ff5555'>Bridge Error</b><br>"
                + html.escape(
                    str(
                        result.get(
                            "error",
                            "The bridge rejected the command."
                        )
                    )
                )
            )

    def command_error(self, error):
        self.chat_display.append(
            "<b style='color:#ff5555'>Bridge Error</b><br>"
            + html.escape(error)
        )

        self.pending_command_id = None

    def command_finished(self):
        self.approve_button.setEnabled(True)
        self.reject_button.setEnabled(True)
        self.command_worker = None

    def cancel_command(self):
        self.pending_command = None
        self.pending_blender_plan = None
        self.command_panel.hide()

        self.chat_display.append(
            "<b style='color:#aaaaaa'>RobloxZero</b><br>"
            "Studio change cancelled. Nothing was sent."
        )

    def reject_edit(self, message):
        self.chat_display.append(
            "<b style='color:#ff5555'>RobloxZero</b><br>"
            + html.escape(message)
        )

    # ========================================================
    # AI ERRORS AND CLEANUP
    # ========================================================

    def handle_error(self, error):
        self.remove_thinking()

        self.chat_display.append(
            "<b style='color:#ff5555'>RobloxZero Error</b><br>"
            + html.escape(error).replace("\n", "<br>")
        )

        if self.history and self.history[-1]["role"] == "user":
            self.history.pop()

    def worker_finished(self):
        self.send_button.setEnabled(True)
        self.chat_input.setEnabled(True)
        self.chat_input.setFocus()
        self.worker = None

    # ========================================================
    # SAFE APPLICATION SHUTDOWN
    # ========================================================

    def closeEvent(self, event):
        if self._allow_close:
            event.accept()
            return

        self._closing = True
        self.bridge_timer.stop()

        workers = (
            self.bridge_worker,
            self.worker,
            self.model_worker,
            self.command_worker,
            self.blender_worker,
            self.upload_worker
        )

        running = [
            worker for worker in workers
            if worker is not None and worker.isRunning()
        ]

        if not running:
            event.accept()
            return

        event.ignore()
        self.setEnabled(False)

        if not hasattr(self, "_close_waiting"):
            self._close_waiting = set()

        for worker in running:
            if worker not in self._close_waiting:
                self._close_waiting.add(worker)
                worker.finished.connect(self._check_close_ready)

        self.statusBar().showMessage(
            "Waiting for active local requests to finish..."
        )

    def _check_close_ready(self):
        self._close_waiting = {
            worker for worker in self._close_waiting
            if worker.isRunning()
        }

        if not self._close_waiting:
            self._allow_close = True
            QTimer.singleShot(0, self.close)


# ============================================================
# APPLICATION START
# ============================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = RobloxZero()
    window.show()

    sys.exit(app.exec())
