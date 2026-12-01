"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Final Score Screen Module (screens/final_score_screen.py)
Displays game completion, winner ceremony, comprehensive score breakdown, and replay options.
"""

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS
from ui import Button

class FinalScoreScreen:
    """Celebratory final podium and victory screen."""
    def __init__(self, asset_manager, audio_manager, score_manager, on_play_again, on_main_menu):
        self.asset_manager = asset_manager
        self.audio_manager = audio_manager
        self.score_manager = score_manager
        self.on_play_again = on_play_again
        self.on_main_menu = on_main_menu

        center_x = SCREEN_WIDTH // 2
        btn_w, btn_h = 240, 50

        # Play Again Button
        self.btn_play_again = Button(
            (center_x - btn_w - 15, 640, btn_w, btn_h),
            "PLAY AGAIN (மீண்டும் ஆடு)",
            bg_color=COLORS["peacock_blue"],
            callback=self.handle_play_again
        )

        # Main Menu Button
        self.btn_menu = Button(
            (center_x + 15, 640, btn_w, btn_h),
            "MAIN MENU (முகப்பு)",
            bg_color=COLORS["earth_clay"],
            callback=self.handle_menu
        )

        # Trigger victory sound
        self.audio_manager.play("victory")

    def handle_play_again(self):
        self.on_play_again()

    def handle_menu(self):
        self.on_main_menu()

    def handle_event(self, event):
        self.btn_play_again.handle_event(event, self.audio_manager)
        self.btn_menu.handle_event(event, self.audio_manager)

    def update(self, dt):
        pass

    def draw(self, surface):
        # 1. Background image with dark festive overlay
        bg = self.asset_manager.get_image("menu_banner")
        if bg:
            surface.blit(bg, (0, 0))
        else:
            surface.fill(COLORS["earth_clay"])

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 15, 10, 220))
        surface.blit(overlay, (0, 0))

        font_title = self.asset_manager.get_font("title")
        font_head = self.asset_manager.get_font("heading")
        font_body = self.asset_manager.get_font("body")
        font_small = self.asset_manager.get_font("small")

        # 2. Victory Header
        title_surf = font_title.render("AATAM NIRAI VUTRATHU (ஆட்டம் நிறைவுற்றது!)", True, COLORS["sun_yellow"])
        surface.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        # 3. Winner Podium Banner
        winner_name = self.score_manager.winner or "Player 1"
        win_card = pygame.Rect(SCREEN_WIDTH // 2 - 280, 110, 560, 90)
        pygame.draw.rect(surface, (254, 250, 240), win_card, border_radius=14)
        pygame.draw.rect(surface, COLORS["border_gold"], win_card, 4, border_radius=14)

        cup_icon = "👑 "
        crown_txt = font_head.render(f"{cup_icon}WINNER: {winner_name.upper()}!{cup_icon}", True, COLORS["temple_red"])
        surface.blit(crown_txt, crown_txt.get_rect(center=(win_card.centerx, win_card.centery - 12)))

        p1_score = self.score_manager.player1.total_score
        p2_score = self.score_manager.player2.total_score
        lead_msg = f"Final Score Margin: {abs(p1_score - p2_score)} Points"
        lead_surf = font_small.render(lead_msg, True, COLORS["earth_clay"])
        surface.blit(lead_surf, lead_surf.get_rect(center=(win_card.centerx, win_card.centery + 22)))

        # 4. Detailed Side-by-side Score Cards
        card_w, card_h = 380, 390
        p1_rect = pygame.Rect(100, 225, card_w, card_h)
        p2_rect = pygame.Rect(544, 225, card_w, card_h)

        self.draw_final_player_card(surface, p1_rect, self.score_manager.player1, COLORS["peacock_blue"], font_head, font_body, font_small)
        self.draw_final_player_card(surface, p2_rect, self.score_manager.player2, COLORS["temple_red"], font_head, font_body, font_small)

        # 5. Buttons
        self.btn_play_again.draw(surface, font_body, font_small)
        self.btn_menu.draw(surface, font_body, font_small)

    def draw_final_player_card(self, surface, rect, player, header_color, font_head, font_body, font_small):
        card_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (254, 250, 240, 245), card_surf.get_rect(), border_radius=14)
        pygame.draw.rect(card_surf, COLORS["border_gold"], card_surf.get_rect(), 3, border_radius=14)
        surface.blit(card_surf, rect.topleft)

        head_rect = pygame.Rect(rect.left, rect.top, rect.width, 50)
        pygame.draw.rect(surface, header_color, head_rect, border_top_left_radius=14, border_top_right_radius=14)
        name_txt = font_head.render(player.name, True, COLORS["text_light"])
        surface.blit(name_txt, name_txt.get_rect(center=head_rect.center))

        # Total points badge
        pts_txt = font_head.render(f"{player.total_score} TOTAL POINTS", True, COLORS["earth_clay"])
        surface.blit(pts_txt, pts_txt.get_rect(center=(rect.centerx, rect.top + 85)))

        # Detailed breakdown
        metrics = [
            ("Rounds Completed (சுற்றுகள்)", f"{player.rounds_won} / 8"),
            ("Target Box Reached", f"Box {player.current_round}"),
            ("Total Fouls Committed", f"{player.total_fouls}"),
            ("Houses Captured (வீடு)", f"{len(player.houses_owned)}"),
            ("Sportsmanship Rating", "Traditional Champion" if player.total_fouls <= 2 else "Courtyard Veteran")
        ]

        row_y = rect.top + 130
        for lbl, val in metrics:
            pygame.draw.line(surface, (220, 210, 190), (rect.left + 25, row_y - 6), (rect.right - 25, row_y - 6), 1)
            l_surf = font_small.render(lbl, True, (80, 70, 60))
            v_surf = font_body.render(val, True, COLORS["text_dark"])
            surface.blit(l_surf, (rect.left + 30, row_y))
            surface.blit(v_surf, (rect.right - v_surf.get_width() - 30, row_y - 2))
            row_y += 48
