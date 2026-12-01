"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
User Interface Components Module (ui.py)
Temple aesthetic buttons, HUD cards, power meters, banners, and modals.
"""

import pygame
from config import COLORS

class Button:
    """Temple-styled interactive button with hover animations and audio triggers."""
    def __init__(self, rect, text, subtext="", bg_color=None, text_color=None, callback=None, enabled=True):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.subtext = subtext
        self.bg_color = bg_color or COLORS["temple_gold"]
        self.hover_color = COLORS["sun_yellow"]
        self.text_color = text_color or COLORS["text_light"]
        self.callback = callback
        self.enabled = enabled
        self.is_hovered = False

    def handle_event(self, event, audio_manager=None):
        """Processes mouse hover and click events. Returns True if clicked."""
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if audio_manager:
                    audio_manager.play("hop")
                if self.callback:
                    self.callback()
                return True

        return False

    def draw(self, surface, font_main, font_sub=None):
        """Draws the button with layered borders and gold bevel."""
        color = self.bg_color
        if not self.enabled:
            color = (120, 110, 100) # Grayed out
        elif self.is_hovered:
            color = self.hover_color

        # Subtle shadow
        shadow_rect = self.rect.move(2, 3)
        pygame.draw.rect(surface, (20, 15, 10, 140), shadow_rect, border_radius=8)

        # Main button fill
        pygame.draw.rect(surface, color, self.rect, border_radius=8)

        # Ornate borders (double border)
        border_col = COLORS["border_gold"] if self.enabled else (80, 75, 70)
        pygame.draw.rect(surface, border_col, self.rect, 3, border_radius=8)
        inner_rect = self.rect.inflate(-6, -6)
        pygame.draw.rect(surface, (255, 255, 255, 60), inner_rect, 1, border_radius=6)

        # Render Text
        if font_main:
            txt_surf = font_main.render(self.text, True, self.text_color if self.enabled else (180, 175, 170))
            if self.subtext and font_sub:
                sub_surf = font_sub.render(self.subtext, True, (240, 230, 200))
                # Stack main and sub
                total_h = txt_surf.get_height() + sub_surf.get_height()
                start_y = self.rect.centery - total_h // 2
                surface.blit(txt_surf, txt_surf.get_rect(center=(self.rect.centerx, start_y + txt_surf.get_height() // 2)))
                surface.blit(sub_surf, sub_surf.get_rect(center=(self.rect.centerx, start_y + txt_surf.get_height() + sub_surf.get_height() // 2)))
            else:
                surface.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))


class HUDCard:
    """Parchment-style information panel with gold accents."""
    def __init__(self, rect, title=""):
        self.rect = pygame.Rect(rect)
        self.title = title

    def draw(self, surface, font_title=None):
        # Translucent parchment body
        card_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (255, 250, 240, 225), card_surf.get_rect(), border_radius=10)
        surface.blit(card_surf, self.rect.topleft)

        # Ornate copper/gold trim
        pygame.draw.rect(surface, COLORS["border_gold"], self.rect, 2, border_radius=10)

        # Title bar if present
        if self.title and font_title:
            header_rect = pygame.Rect(self.rect.left, self.rect.top, self.rect.width, 32)
            pygame.draw.rect(surface, COLORS["temple_red"], header_rect, border_top_left_radius=10, border_top_right_radius=10)
            txt = font_title.render(self.title, True, COLORS["text_light"])
            surface.blit(txt, txt.get_rect(center=header_rect.center))


class PowerMeter:
    """Visual charge meter for stone tossing with target sweet-spot marker."""
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)

    def draw(self, surface, power, sweet_spot_center=0.5, font=None):
        # Background slot
        pygame.draw.rect(surface, (30, 25, 20), self.rect, border_radius=6)
        pygame.draw.rect(surface, COLORS["border_gold"], self.rect, 2, border_radius=6)

        # Fill bar with power
        fill_w = int((self.rect.width - 4) * max(0.0, min(1.0, power)))
        if fill_w > 0:
            fill_rect = pygame.Rect(self.rect.left + 2, self.rect.top + 2, fill_w, self.rect.height - 4)
            # Color shifts from yellow to green to red
            if power < 0.4:
                bar_color = (234, 179, 8)   # Yellow
            elif power < 0.75:
                bar_color = (34, 197, 94)   # Green
            else:
                bar_color = (239, 68, 68)   # Red
            pygame.draw.rect(surface, bar_color, fill_rect, border_radius=4)

        # Draw ideal target sweet-spot line
        spot_x = self.rect.left + int((self.rect.width - 4) * sweet_spot_center)
        pygame.draw.line(surface, (255, 255, 255), (spot_x, self.rect.top - 2), (spot_x, self.rect.bottom + 2), 3)

        if font:
            txt = font.render(f"POWER: {int(power * 100)}%", True, COLORS["text_dark"])
            surface.blit(txt, (self.rect.left, self.rect.top - 18))


class ToastBanner:
    """Notification toast with timer for in-game announcements and fouls."""
    def __init__(self):
        self.message = ""
        self.duration = 0.0
        self.timer = 0.0
        self.is_foul = False
        self.is_active = False

    def show(self, message, duration=2.5, is_foul=False):
        self.message = message
        self.duration = duration
        self.timer = duration
        self.is_foul = is_foul
        self.is_active = True

    def update(self, dt):
        if self.is_active:
            self.timer -= dt
            if self.timer <= 0:
                self.is_active = False

    def draw(self, surface, font):
        if not self.is_active or not font:
            return

        txt_surf = font.render(self.message, True, COLORS["text_light"])
        pad_x, pad_y = 24, 12
        banner_w = txt_surf.get_width() + pad_x * 2
        banner_h = txt_surf.get_height() + pad_y * 2
        banner_rect = pygame.Rect(0, 0, banner_w, banner_h)
        banner_rect.center = (surface.get_width() // 2, 72)

        # Background color: red for foul, dark gold/crimson for announcements
        bg_col = COLORS["foul_red"] if self.is_foul else (30, 20, 10, 230)
        border_col = (255, 215, 0) if not self.is_foul else (255, 255, 255)

        banner_surf = pygame.Surface((banner_w, banner_h), pygame.SRCALPHA)
        pygame.draw.rect(banner_surf, bg_col, banner_surf.get_rect(), border_radius=10)
        pygame.draw.rect(banner_surf, border_col, banner_surf.get_rect(), 2, border_radius=10)

        surface.blit(banner_surf, banner_rect.topleft)
        surface.blit(txt_surf, txt_surf.get_rect(center=banner_rect.center))
