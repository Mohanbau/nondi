"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Main Menu Screen Module (screens/main_menu.py)
Options: Start Game (vs AI), Two Players, How to Play, and Settings.
"""

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, AI_SETTINGS
from ui import Button, HUDCard

class MainMenuScreen:
    """Renders the main menu with cultural artwork, options, and rules guide."""
    def __init__(self, asset_manager, audio_manager, on_start_game, on_two_player):
        self.asset_manager = asset_manager
        self.audio_manager = audio_manager
        self.on_start_game = on_start_game
        self.on_two_player = on_two_player

        # Settings state
        self.ai_difficulties = ["Easy", "Medium", "Hard"]
        self.current_diff_idx = 1 # Medium default
        self.sound_enabled = audio_manager.enabled

        # Modals visibility
        self.show_rules_modal = False
        self.show_settings_modal = False

        self.init_buttons()

    def init_buttons(self):
        """Initializes menu interactive buttons."""
        center_x = SCREEN_WIDTH // 2
        btn_w, btn_h = 320, 54
        start_y = 390
        spacing = 68

        # 1. Start Game (vs AI)
        self.btn_start = Button(
            (center_x - btn_w // 2, start_y, btn_w, btn_h),
            "START GAME (ஒற்றையர் ஆட்டம்)",
            subtext="Single Player vs AI Opponent",
            bg_color=COLORS["temple_gold"],
            callback=self.handle_start_ai
        )

        # 2. Two Players
        self.btn_two_player = Button(
            (center_x - btn_w // 2, start_y + spacing, btn_w, btn_h),
            "TWO PLAYERS (இரட்டையர் ஆட்டம்)",
            subtext="Pass & Play Local Multiplayer",
            bg_color=COLORS["peacock_blue"],
            callback=self.handle_start_two_player
        )

        # 3. How to Play
        self.btn_rules = Button(
            (center_x - btn_w // 2, start_y + spacing * 2, btn_w, btn_h),
            "HOW TO PLAY (விளையாட்டு முறை)",
            subtext="Rules, Single-Leg Hops & Cultural Guide",
            bg_color=COLORS["earth_clay"],
            callback=self.toggle_rules
        )

        # 4. Settings
        self.btn_settings = Button(
            (center_x - btn_w // 2, start_y + spacing * 3, btn_w, btn_h),
            "SETTINGS (அமைப்புகள்)",
            subtext="AI Difficulty & Sound Controls",
            bg_color=(80, 50, 30),
            callback=self.toggle_settings
        )

        # Modal close buttons
        self.btn_close_rules = Button(
            (center_x - 100, 680, 200, 44),
            "CLOSE (மூடு)",
            bg_color=COLORS["temple_red"],
            callback=self.toggle_rules
        )

        self.btn_diff_toggle = Button(
            (center_x - 140, 360, 280, 46),
            f"AI SKILL: {self.get_current_difficulty()}",
            bg_color=COLORS["temple_gold"],
            callback=self.cycle_difficulty
        )

        self.btn_audio_toggle = Button(
            (center_x - 140, 430, 280, 46),
            f"SOUND: {'ON' if self.sound_enabled else 'OFF'}",
            bg_color=COLORS["peacock_blue"],
            callback=self.toggle_sound
        )

        self.btn_close_settings = Button(
            (center_x - 100, 520, 200, 44),
            "DONE (முடிந்தது)",
            bg_color=COLORS["temple_red"],
            callback=self.toggle_settings
        )

    def get_current_difficulty(self):
        return self.ai_difficulties[self.current_diff_idx]

    def cycle_difficulty(self):
        self.current_diff_idx = (self.current_diff_idx + 1) % len(self.ai_difficulties)
        diff = self.get_current_difficulty()
        self.btn_diff_toggle.text = f"AI SKILL: {diff}"

    def toggle_sound(self):
        self.sound_enabled = self.audio_manager.toggle_mute()
        self.btn_audio_toggle.text = f"SOUND: {'ON' if self.sound_enabled else 'OFF'}"

    def handle_start_ai(self):
        diff = self.get_current_difficulty()
        self.on_start_game(diff)

    def handle_start_two_player(self):
        self.on_two_player()

    def toggle_rules(self):
        self.show_rules_modal = not self.show_rules_modal

    def toggle_settings(self):
        self.show_settings_modal = not self.show_settings_modal

    def handle_event(self, event):
        """Routes mouse and keyboard events to buttons and modals."""
        if self.show_rules_modal:
            self.btn_close_rules.handle_event(event, self.audio_manager)
            if event.type == pygame.KEYDOWN and event.key in [pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN]:
                self.show_rules_modal = False
            return

        if self.show_settings_modal:
            self.btn_diff_toggle.handle_event(event, self.audio_manager)
            self.btn_audio_toggle.handle_event(event, self.audio_manager)
            self.btn_close_settings.handle_event(event, self.audio_manager)
            if event.type == pygame.KEYDOWN and event.key in [pygame.K_ESCAPE, pygame.K_RETURN]:
                self.show_settings_modal = False
            return

        # Main buttons
        self.btn_start.handle_event(event, self.audio_manager)
        self.btn_two_player.handle_event(event, self.audio_manager)
        self.btn_rules.handle_event(event, self.audio_manager)
        self.btn_settings.handle_event(event, self.audio_manager)

    def update(self, dt):
        pass

    def draw(self, surface):
        """Renders the main menu scene."""
        # 1. Background image
        banner_img = self.asset_manager.get_image("menu_banner")
        if banner_img:
            surface.blit(banner_img, (0, 0))
        else:
            surface.fill(COLORS["earth_clay"])

        # Dark overlay on bottom half to make buttons pop cleanly
        overlay = pygame.Surface((SCREEN_WIDTH, 420), pygame.SRCALPHA)
        overlay.fill((15, 10, 5, 200))
        surface.blit(overlay, (0, 350))

        # 2. Main title text banner if banner art is procedural
        font_title = self.asset_manager.get_font("title")
        font_heading = self.asset_manager.get_font("heading")
        font_body = self.asset_manager.get_font("body")
        font_small = self.asset_manager.get_font("small")

        # 3. Draw Main Menu Buttons
        self.btn_start.draw(surface, font_body, font_small)
        self.btn_two_player.draw(surface, font_body, font_small)
        self.btn_rules.draw(surface, font_body, font_small)
        self.btn_settings.draw(surface, font_body, font_small)

        # 4. Rules Modal Overlay
        if self.show_rules_modal:
            self.draw_rules_modal(surface, font_heading, font_body, font_small)

        # 5. Settings Modal Overlay
        if self.show_settings_modal:
            self.draw_settings_modal(surface, font_heading, font_body, font_small)

    def draw_rules_modal(self, surface, font_head, font_body, font_small):
        """Draws cultural rules modal explaining Nondi gameplay."""
        dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim_surf.fill((0, 0, 0, 190))
        surface.blit(dim_surf, (0, 0))

        card_rect = pygame.Rect(100, 60, SCREEN_WIDTH - 200, 640)
        pygame.draw.rect(surface, (254, 250, 240), card_rect, border_radius=14)
        pygame.draw.rect(surface, COLORS["border_gold"], card_rect, 4, border_radius=14)

        # Header
        head_rect = pygame.Rect(card_rect.left, card_rect.top, card_rect.width, 50)
        pygame.draw.rect(surface, COLORS["temple_red"], head_rect, border_top_left_radius=14, border_top_right_radius=14)
        title_txt = font_head.render("TRADITIONAL NONDI RULES (நொண்டி விதிமுறைகள்)", True, COLORS["text_light"])
        surface.blit(title_txt, title_txt.get_rect(center=head_rect.center))

        # Rules text items
        rules = [
            ("1. The Grid (களம்)", "8 numbered chalk boxes drawn in village courtyards: Single (1, 2, 5), Double (3&4, 6&7), and Malai (8)."),
            ("2. Stone Toss (சில்லு எறிதல்)", "Toss your flat stone (Kattakoi) into sequential target boxes (1 to 8)."),
            ("3. Single-Leg Hopping (நொண்டி துள்ளல்)", "Hop on ONE leg through single boxes (1, 2, 5). Stepping with two feet is a foul!"),
            ("4. Double Straddle (இரட்டைக் கால்)", "Boxes 3&4 and 6&7 allow two feet split landings (one in each box), unless a box has the stone!"),
            ("5. The Stone Rule (சில்லு விதி)", "You must NEVER step into the box that holds the stone. You must hop completely over it!"),
            ("6. Malai Peak & Turn (மலை & திரும்புதல்)", "Box 8 (Malai) is a safe haven. Rest on both feet and turn 180° to return home."),
            ("7. Stone Retrieval (சில்லு எடுத்தல்)", "On return, balance on ONE leg before the stone's box, pick it up, hop over, and exit!"),
            ("8. Fouls (தவறுகள் / அவுட்)", "Touching any chalk line, landing 2 feet on a single box, or wrong stone toss gives a foul!"),
        ]

        cur_y = card_rect.top + 70
        for title, desc in rules:
            r_title = font_body.render(title, True, COLORS["earth_clay"])
            r_desc = font_small.render(desc, True, COLORS["text_dark"])
            surface.blit(r_title, (card_rect.left + 35, cur_y))
            surface.blit(r_desc, (card_rect.left + 45, cur_y + 22))
            cur_y += 48

        self.btn_close_rules.draw(surface, font_body)

    def draw_settings_modal(self, surface, font_head, font_body, font_small):
        """Draws settings dialog for AI difficulty and audio toggles."""
        dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim_surf.fill((0, 0, 0, 190))
        surface.blit(dim_surf, (0, 0))

        card_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, 220, 440, 370)
        pygame.draw.rect(surface, (254, 250, 240), card_rect, border_radius=14)
        pygame.draw.rect(surface, COLORS["border_gold"], card_rect, 4, border_radius=14)

        head_rect = pygame.Rect(card_rect.left, card_rect.top, card_rect.width, 50)
        pygame.draw.rect(surface, COLORS["temple_red"], head_rect, border_top_left_radius=14, border_top_right_radius=14)
        title_txt = font_head.render("GAME SETTINGS (அமைப்புகள்)", True, COLORS["text_light"])
        surface.blit(title_txt, title_txt.get_rect(center=head_rect.center))

        # Info line
        cur_ai = AI_SETTINGS[self.get_current_difficulty()]
        info_txt = font_small.render(f"AI: {cur_ai['name']}", True, COLORS["earth_clay"])
        surface.blit(info_txt, info_txt.get_rect(center=(card_rect.centerx, 320)))

        self.btn_diff_toggle.draw(surface, font_body)
        self.btn_audio_toggle.draw(surface, font_body)
        self.btn_close_settings.draw(surface, font_body)
