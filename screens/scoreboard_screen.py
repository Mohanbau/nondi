"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Scoreboard Screen Module (screens/scoreboard_screen.py)
Displays round breakdown, head-to-head comparison, and Next Turn button.
"""

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS
from ui import Button, HUDCard

class ScoreboardScreen:
    """Displays round statistics and transitions to next player's turn."""
    def __init__(self, asset_manager, audio_manager, score_manager, on_next_turn, on_main_menu):
        self.asset_manager = asset_manager
        self.audio_manager = audio_manager
        self.score_manager = score_manager
        self.on_next_turn = on_next_turn
        self.on_main_menu = on_main_menu

        center_x = SCREEN_WIDTH // 2
        btn_w, btn_h = 280, 52

        # Next Turn Button
        self.btn_next = Button(
            (center_x - btn_w // 2, 630, btn_w, btn_h),
            "START NEXT TURN >>",
            subtext="Hand over to next player",
            bg_color=COLORS["peacock_blue"],
            callback=self.handle_next_turn
        )

        # Menu Button
        self.btn_menu = Button(
            (SCREEN_WIDTH - 140, 25, 110, 36),
            "MAIN MENU",
            bg_color=(60, 40, 30),
            callback=self.handle_menu
        )

    def handle_next_turn(self):
        self.score_manager.switch_turn()
        self.on_next_turn()

    def handle_menu(self):
        self.on_main_menu()

    def handle_event(self, event):
        self.btn_next.handle_event(event, self.audio_manager)
        self.btn_menu.handle_event(event, self.audio_manager)
        if event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_RETURN]:
            self.handle_next_turn()

    def update(self, dt):
        pass

    def draw(self, surface):
        # 1. Background image with dark parchment overlay
        bg = self.asset_manager.get_image("village_bg")
        if bg:
            surface.blit(bg, (0, 0))
        else:
            surface.fill(COLORS["earth_clay"])

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 10, 5, 215))
        surface.blit(overlay, (0, 0))

        font_title = self.asset_manager.get_font("title")
        font_head = self.asset_manager.get_font("heading")
        font_body = self.asset_manager.get_font("body")
        font_small = self.asset_manager.get_font("small")

        # 2. Scoreboard Header
        title_surf = font_title.render("NONDI SCOREBOARD (மதிப்பெண் பலகை)", True, COLORS["sun_yellow"])
        surface.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, 70)))

        sub_surf = font_small.render("ROUND SUMMARY & HEAD-TO-HEAD STANDINGS", True, COLORS["sand_stone"])
        surface.blit(sub_surf, sub_surf.get_rect(center=(SCREEN_WIDTH // 2, 108)))

        # 3. Two Comparison Cards for Player 1 and Player 2 / AI
        card_w, card_h = 380, 430
        p1_rect = pygame.Rect(100, 150, card_w, card_h)
        p2_rect = pygame.Rect(544, 150, card_w, card_h)

        self.draw_player_card(surface, p1_rect, self.score_manager.player1, COLORS["peacock_blue"], font_head, font_body, font_small)
        self.draw_player_card(surface, p2_rect, self.score_manager.player2, COLORS["temple_red"], font_head, font_body, font_small)

        # 4. Next Turn Banner in center
        next_p = self.score_manager.other_player
        next_txt = font_body.render(f"UP NEXT: {next_p.name.upper()} (Target: Box {next_p.current_round})", True, COLORS["kolam_white"])
        surface.blit(next_txt, next_txt.get_rect(center=(SCREEN_WIDTH // 2, 595)))

        # 5. Buttons
        self.btn_next.draw(surface, font_body, font_small)
        self.btn_menu.draw(surface, font_small)

    def draw_player_card(self, surface, rect, player, header_color, font_head, font_body, font_small):
        # Card parchment body
        card_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (254, 250, 240, 240), card_surf.get_rect(), border_radius=14)
        pygame.draw.rect(card_surf, COLORS["border_gold"], card_surf.get_rect(), 3, border_radius=14)
        surface.blit(card_surf, rect.topleft)

        # Card Header
        head_rect = pygame.Rect(rect.left, rect.top, rect.width, 54)
        pygame.draw.rect(surface, header_color, head_rect, border_top_left_radius=14, border_top_right_radius=14)
        name_txt = font_head.render(player.name, True, COLORS["text_light"])
        surface.blit(name_txt, name_txt.get_rect(center=head_rect.center))

        # Big Total Score
        score_val = font_head.render(f"{player.total_score} PTS", True, COLORS["earth_clay"])
        surface.blit(score_val, score_val.get_rect(center=(rect.centerx, rect.top + 95)))

        # Stats Table
        stats = [
            ("Current Target Box", f"Box {player.current_round} / 8"),
            ("Rounds Completed", f"{player.rounds_won} Rounds"),
            ("Total Fouls Incurred", f"{player.total_fouls}"),
            ("Houses Owned (வீடு)", f"{len(player.houses_owned)}"),
        ]

        row_y = rect.top + 140
        for label, val in stats:
            pygame.draw.line(surface, (220, 210, 190), (rect.left + 25, row_y - 8), (rect.right - 25, row_y - 8), 1)
            lbl_surf = font_small.render(label, True, (90, 75, 60))
            val_surf = font_body.render(val, True, COLORS["text_dark"])
            surface.blit(lbl_surf, (rect.left + 30, row_y))
            surface.blit(val_surf, (rect.right - val_surf.get_width() - 30, row_y - 2))
            row_y += 50

        # Recent History
        hist_title = font_small.render("Recent Point Events:", True, COLORS["temple_red"])
        surface.blit(hist_title, (rect.left + 30, row_y + 10))
        recent = player.history[-3:] if player.history else []
        hist_y = row_y + 35
        for h in recent:
            sign = "+" if h["points"] > 0 else ""
            htxt = font_small.render(f"• {sign}{h['points']} : {h['reason']}", True, COLORS["text_dark"])
            surface.blit(htxt, (rect.left + 35, hist_y))
            hist_y += 24
