"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Asset Generator & Art Manager Module (asset_generator.py)
Loads AI-generated Tamil village art, renders procedural fallbacks, and manages fonts.
"""

import os
from pathlib import Path
import pygame
from config import IMAGES_DIR, FONTS_DIR, SCREEN_WIDTH, SCREEN_HEIGHT, COLORS

class AssetManager:
    """Manages visual assets, background images, and font rendering."""
    def __init__(self):
        self.images = {}
        self.fonts = {}
        self.init_fonts()
        self.load_images()

    @staticmethod
    def _font_supports(font_path, sample_text):
        """Returns True if the TTF/OTF font has glyphs for all chars in sample_text."""
        try:
            test_font = pygame.font.Font(str(font_path), 18)
            metrics = test_font.metrics(sample_text)
            return metrics is not None and all(m is not None for m in metrics)
        except Exception:
            return False

    def init_fonts(self):
        """Initializes clear typography with Tamil script & Android/Linux fallback support."""
        pygame.font.init()

        candidate_paths = []
        # 1. Bundled custom fonts inside assets/fonts/
        if FONTS_DIR.exists():
            for ext in ("*.ttf", "*.otf"):
                candidate_paths.extend(sorted(FONTS_DIR.glob(ext)))

        # 2. Android system fonts (common paths on AOSP / Android 8-14)
        android_font_paths = [
            Path("/system/fonts/NotoSansTamil-Regular.ttf"),
            Path("/system/fonts/NotoSansTamilUI-Regular.ttf"),
            Path("/system/fonts/DroidSansTamil-Regular.ttf"),
            Path("/system/fonts/Roboto-Regular.ttf"),
        ]
        candidate_paths.extend(p for p in android_font_paths if p.exists())

        # 3. Desktop & Linux font names via pygame.font.match_font
        font_names = [
            "nirmalaui", "latha", "vijaya", "arialunicode",
            "notosanstamil", "lohittamil", "samyaktamil",
            "freesans", "dejavusans", "segoeui", "arial", "roboto",
        ]
        for name in font_names:
            matched = pygame.font.match_font(name)
            if matched:
                candidate_paths.append(Path(matched))

        chosen_font_path = None
        latin_fallback_path = None

        for path in candidate_paths:
            if not path.exists():
                continue
            has_latin = self._font_supports(path, "AZ09")
            has_tamil = self._font_supports(path, "நொண்டி")
            if has_latin and has_tamil:
                chosen_font_path = str(path)
                break
            if has_latin and latin_fallback_path is None:
                latin_fallback_path = str(path)

        chosen_font_path = chosen_font_path or latin_fallback_path

        try:
            if chosen_font_path:
                self.fonts["title"] = pygame.font.Font(chosen_font_path, 38)
                self.fonts["heading"] = pygame.font.Font(chosen_font_path, 26)
                self.fonts["body"] = pygame.font.Font(chosen_font_path, 19)
                self.fonts["small"] = pygame.font.Font(chosen_font_path, 14)
                self.fonts["badge"] = pygame.font.Font(chosen_font_path, 12)
            else:
                self.fonts["title"] = pygame.font.Font(None, 42)
                self.fonts["heading"] = pygame.font.Font(None, 30)
                self.fonts["body"] = pygame.font.Font(None, 22)
                self.fonts["small"] = pygame.font.Font(None, 16)
                self.fonts["badge"] = pygame.font.Font(None, 14)
        except Exception:
            self.fonts["title"] = pygame.font.Font(None, 42)
            self.fonts["heading"] = pygame.font.Font(None, 30)
            self.fonts["body"] = pygame.font.Font(None, 22)
            self.fonts["small"] = pygame.font.Font(None, 16)
            self.fonts["badge"] = pygame.font.Font(None, 14)

    def load_images(self):
        """Loads AI-generated artworks or creates high-fidelity procedural fallbacks."""
        has_display = pygame.display.get_surface() is not None

        # 1. Gameplay Village Courtyard Background
        bg_path = IMAGES_DIR / "village_bg.jpg"
        if bg_path.exists():
            try:
                raw_bg = pygame.image.load(str(bg_path))
                if has_display:
                    raw_bg = raw_bg.convert()
                self.images["village_bg"] = pygame.transform.smoothscale(raw_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
            except Exception as e:
                print(f"[AssetManager] Could not load village_bg.jpg: {e}")
                self.images["village_bg"] = self.create_procedural_village_bg()
        else:
            self.images["village_bg"] = self.create_procedural_village_bg()

        # 2. Main Menu Festival Banner
        banner_path = IMAGES_DIR / "menu_banner.jpg"
        if banner_path.exists():
            try:
                raw_banner = pygame.image.load(str(banner_path))
                if has_display:
                    raw_banner = raw_banner.convert()
                self.images["menu_banner"] = pygame.transform.smoothscale(raw_banner, (SCREEN_WIDTH, SCREEN_HEIGHT))
            except Exception as e:
                print(f"[AssetManager] Could not load menu_banner.jpg: {e}")
                self.images["menu_banner"] = self.create_procedural_menu_banner()
        else:
            self.images["menu_banner"] = self.create_procedural_menu_banner()

    def create_procedural_village_bg(self):
        """Generates a warm, authentic South Indian village courtyard texture procedurally."""
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill(COLORS["bg_sky"])

        # Horizon ground line
        horizon_y = 220
        # Sky warm gradient
        for y in range(horizon_y):
            ratio = y / horizon_y
            r = int(255 - ratio * 20)
            g = int(240 - ratio * 40)
            b = int(210 - ratio * 70)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Temple Gopuram silhouette on the left horizon
        gopuram_color = (190, 150, 110)
        gop_rects = [
            (90, 190, 100, 30),
            (100, 160, 80, 30),
            (110, 130, 60, 30),
            (120, 105, 40, 25),
            (130, 85, 20, 20),
            (138, 70, 4, 15), # Kalasam peak
        ]
        for gr in gop_rects:
            pygame.draw.rect(surf, gopuram_color, gr)

        # Courtyard Red Mud/Stone Ground
        ground_rect = pygame.Rect(0, horizon_y, SCREEN_WIDTH, SCREEN_HEIGHT - horizon_y)
        pygame.draw.rect(surf, COLORS["earth_clay"], ground_rect)

        # Stone paving slabs pattern
        slab_color = (165, 75, 30)
        for row in range(horizon_y, SCREEN_HEIGHT, 40):
            pygame.draw.line(surf, slab_color, (0, row), (SCREEN_WIDTH, row), 2)
            offset = 30 if (row // 40) % 2 == 0 else 0
            for col in range(offset, SCREEN_WIDTH, 80):
                pygame.draw.line(surf, slab_color, (col, row), (col, row + 40), 2)

        return surf

    def create_procedural_menu_banner(self):
        """Generates a festive Tamil temple entrance background procedurally."""
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill((45, 20, 10)) # Deep wood / temple pillar tone

        # Warm center arch light
        pygame.draw.circle(surf, (254, 240, 200), (SCREEN_WIDTH // 2, 280), 300)

        # Ornate Temple Arch frame
        arch_rect = pygame.Rect(80, 50, SCREEN_WIDTH - 160, SCREEN_HEIGHT - 100)
        pygame.draw.rect(surf, COLORS["temple_deep_gold"], arch_rect, 14, border_radius=20)
        pygame.draw.rect(surf, COLORS["temple_gold"], arch_rect.inflate(-16, -16), 4, border_radius=16)

        return surf

    def get_image(self, name):
        """Retrieves a cached background surface."""
        return self.images.get(name)

    def get_font(self, name="body"):
        """Retrieves a cached font object."""
        return self.fonts.get(name, self.fonts["body"])
