"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Configuration & Settings Module (config.py)
"""

import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
AUDIO_DIR = ASSETS_DIR / "audio"
FONTS_DIR = ASSETS_DIR / "fonts"

# Detect Android runtime (python-for-android / SDL2)
IS_ANDROID = ("ANDROID_ARGUMENT" in os.environ) or ("P4A_BOOTSTRAP" in os.environ)

# Ensure asset directories exist (safe on read-only mobile app bundles)
for _dir in (IMAGES_DIR, AUDIO_DIR):
    try:
        _dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass

# Display & Screen Settings
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
WINDOW_TITLE = "Nondi - Traditional Tamil Hopscotch (நொண்டி விளையாட்டு)"

# Traditional South Indian & Tamil Village Color Palette
COLORS = {
    "bg_sky": (254, 243, 226),            # Warm daylight village glow
    "earth_clay": (180, 83, 39),          # Terracotta red / Semman
    "earth_dark": (120, 53, 15),          # Deep mud earth
    "temple_gold": (217, 119, 6),         # Gopuram gold
    "temple_deep_gold": (180, 83, 9),     # Antique brass
    "temple_red": (153, 27, 27),          # Kumkum / Crimson
    "kolam_white": (255, 255, 255),       # Rice flour chalk white
    "kolam_shadow": (200, 200, 200),      # Subtle chalk shadow
    "sand_stone": (230, 215, 185),        # Village courtyard stone
    "slate_dark": (30, 41, 59),           # Midnight stone slate
    "forest_green": (22, 101, 52),        # Mango / Banyan leaf green
    "peacock_blue": (14, 116, 144),       # Vibrant peacock teal
    "sun_yellow": (245, 158, 11),         # Bright turmeric yellow
    "foul_red": (220, 38, 38),            # Foul indicator red
    "success_green": (16, 185, 129),      # Success indicator green
    "text_dark": (38, 24, 14),            # Deep warm brown
    "text_light": (255, 251, 235),        # Warm off-white
    "hud_bg": (255, 251, 235),            # Parchment card background
    "border_gold": (180, 120, 30),        # Ornate gold border
    "translucent_dark": (20, 15, 10, 180),# Dark modal overlay
}

# Hopscotch Grid Specifications (8 Boxes)
# Layout:
# Box 8: Peak Semicircle ("Malai" / Safe Heaven)
# Box 6 & 7: Double pair (Left 6, Right 7)
# Box 5: Single box (Center)
# Box 3 & 4: Double pair (Left 3, Right 4)
# Box 2: Single box (Center)
# Box 1: Single box (Center)
GRID_CONFIG = {
    "total_boxes": 8,
    "box_width": 110,
    "box_height": 95,
    "double_box_width": 105,
    "line_thickness": 4,
    "board_center_x": 420,               # Left-aligned to leave room for controls HUD on right
    "board_start_y": 660,                # Box 1 starts near bottom
    "safe_haven_id": 8,
    "double_pairs": [(3, 4), (6, 7)],
    "single_boxes": [1, 2, 5],
}

# Scoring Rules (Authentic & Gamified)
SCORING = {
    "clean_toss": 50,                    # Stone cleanly landed in target box
    "bullseye_toss_bonus": 25,           # Stone landed near center of target box
    "hop_success": 10,                   # Each successful single-leg hop
    "straddle_success": 15,              # Clean two-foot split landing
    "pickup_success": 40,                # Clean stone retrieval on one leg
    "round_completion_bonus": 100,       # Completing the full round
    "house_capture_bonus": 300,          # Winning a box as a private "Veedu" / House
    "foul_line_touch": -20,              # Stepping on a boundary line
    "foul_stone_box_step": -30,          # Stepping into the stone box
    "foul_wrong_toss": -15,              # Stone landed out of target box
    "foul_balance_loss": -25,            # Two feet landed on a single box
    "max_fouls_per_turn": 3,             # 3 strikes ends player's turn
}

# Single-Leg Hop Rules
HOP_RULES = {
    "single_leg_mode": "left",           # Default hop leg: left or right
    "allow_leg_switch_at_malai": True,   # Can switch hopping leg at Box 8 (Malai)
    "balance_decay_rate": 0.05,          # Mild balance challenge during stone pickup
}

# Stone Toss Physics & Aim Meter
STONE_CONFIG = {
    "radius": 14,
    "aim_speed": 1.8,                    # Oscillation frequency in rad/s
    "aim_max_angle": 0.45,               # Max horizontal deflection
    "power_charge_speed": 1.2,           # Oscillations per sec
    "stone_color": (75, 85, 99),         # Smooth river pebble gray
    "stone_highlight": (156, 163, 175),
}

# AI Difficulty Scaling Parameters
AI_SETTINGS = {
    "Easy": {
        "toss_accuracy": 0.65,           # 65% chance of valid toss
        "hop_delay": 0.55,               # Seconds per hop
        "foul_risk": 0.25,               # 25% chance of line-touch foul
        "name": "Muthu (முத்து - Beginner)",
    },
    "Medium": {
        "toss_accuracy": 0.85,           # 85% chance of valid toss
        "hop_delay": 0.40,               # Seconds per hop
        "foul_risk": 0.10,               # 10% chance of foul
        "name": "Selvi (செல்வி - Skilled)",
    },
    "Hard": {
        "toss_accuracy": 0.96,           # 96% chance of valid toss
        "hop_delay": 0.28,               # Seconds per hop
        "foul_risk": 0.03,               # 3% chance of foul
        "name": "Velu (வேலு - Champion)",
    }
}

# Audio Default Settings
AUDIO_CONFIG = {
    "sound_enabled": True,
    "music_enabled": True,
    "sfx_volume": 0.8,
    "music_volume": 0.5,
    "voice_narration": True,
}
