"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Game Screen Module (screens/game_screen.py)
Houses the live Nondi grid, stone toss, single-leg hops, HUD, and turn progression.
"""

import math
import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, SCORING
from grid import NondiGrid
from stone_toss import StoneToss
from movement import PlayerMovement
from hop_validation import HopValidator
from scoring import ScoreManager
from ai_opponent import AIOpponent
from ui import Button, HUDCard, PowerMeter, ToastBanner

class GameScreen:
    """Manages the full gameplay loop for a round of Nondi."""
    def __init__(self, asset_manager, audio_manager, mode="single_player", ai_difficulty="Medium", on_round_finish=None, on_game_over=None, on_exit_menu=None):
        self.asset_manager = asset_manager
        self.audio_manager = audio_manager
        self.mode = mode
        self.on_round_finish = on_round_finish
        self.on_game_over = on_game_over
        self.on_exit_menu = on_exit_menu

        # Core Game Modules
        self.grid = NondiGrid()
        self.validator = HopValidator(self.grid)
        self.stone_toss = StoneToss(self.grid)
        self.score_manager = ScoreManager(mode=mode, ai_difficulty=ai_difficulty)

        # Player avatars: P1 (Peacock Blue) and P2/AI (Terracotta Crimson)
        self.player_movement_p1 = PlayerMovement(self.grid, player_id="Player 1", color=COLORS["peacock_blue"])
        p2_name = "AI Opponent" if mode == "single_player" else "Player 2"
        self.player_movement_p2 = PlayerMovement(self.grid, player_id=p2_name, color=COLORS["temple_red"])

        # AI Opponent
        self.ai = AIOpponent(self.grid, difficulty=ai_difficulty)

        # UI & HUD
        self.toast = ToastBanner()
        self.power_meter = PowerMeter((730, 310, 250, 24))
        self.init_ui_buttons()

        # Turn & Phase State Machine
        # PHASES: "TOSS_AIM", "STONE_FLY", "HOP_RUN", "AT_MALAI", "RETURN_RUN", "PICK_STONE", "TURN_FINISHED"
        self.phase = "TOSS_AIM"
        self.turn_status_msg = "Turn: Player 1 - Aim & Throw Stone!"
        self.turn_end_timer = 0.0

        # Start initial round
        self.start_player_turn()

    @property
    def active_movement(self):
        return self.player_movement_p1 if self.score_manager.current_player_idx == 0 else self.player_movement_p2

    @property
    def is_ai_turn(self):
        return self.mode == "single_player" and self.score_manager.current_player_idx == 1

    def init_ui_buttons(self):
        """Initializes HUD control buttons on the right sidebar."""
        panel_x = 730
        btn_w, btn_h = 250, 48

        # 1. Throw Stone Button
        self.btn_throw = Button(
            (panel_x, 350, btn_w, btn_h),
            "THROW STONE (சில்லு எறி)",
            subtext="Space / Click to Charge & Release",
            bg_color=COLORS["sun_yellow"],
            text_color=COLORS["text_dark"],
            callback=self.handle_throw_button
        )

        # 2. Hop Next Button
        self.btn_hop = Button(
            (panel_x, 410, btn_w, btn_h),
            "HOP NEXT (துள்ளு)",
            subtext="Single-leg hop into next box",
            bg_color=COLORS["peacock_blue"],
            callback=self.handle_hop_button,
            enabled=False
        )

        # 3. Turn Around at Malai Button
        self.btn_turn = Button(
            (panel_x, 470, btn_w, btn_h),
            "TURN AROUND (திரும்பு)",
            subtext="180° turn at Malai (Safe Haven)",
            bg_color=COLORS["forest_green"],
            callback=self.handle_turn_button,
            enabled=False
        )

        # 4. Pick Up Stone Button
        self.btn_pickup = Button(
            (panel_x, 530, btn_w, btn_h),
            "PICK UP STONE (எடு)",
            subtext="Balance on one leg to retrieve stone",
            bg_color=COLORS["temple_gold"],
            callback=self.handle_pickup_button,
            enabled=False
        )

        # 5. Scoreboard / Next Turn Button (shown when turn finishes)
        self.btn_next_turn = Button(
            (panel_x, 595, btn_w, btn_h),
            "NEXT TURN / SCORES >>",
            subtext="Proceed to scoreboard",
            bg_color=COLORS["temple_red"],
            callback=self.handle_next_turn_button,
            enabled=False
        )

        # 6. Top menu button
        self.btn_menu = Button(
            (880, 20, 100, 36),
            "MENU",
            bg_color=(60, 40, 30),
            callback=self.handle_menu_button
        )

    def start_player_turn(self):
        """Prepares board and indicators for the current player's turn."""
        current_p = self.score_manager.current_player
        target_box = current_p.current_round

        self.stone_toss.reset_for_target(target_box)
        self.active_movement.start_round(target_box, self.validator)

        self.phase = "TOSS_AIM"
        self.turn_status_msg = f"Turn: {current_p.name} - Toss stone into Box {target_box}!"

        self.btn_throw.enabled = not self.is_ai_turn
        self.btn_hop.enabled = False
        self.btn_turn.enabled = False
        self.btn_pickup.enabled = False
        self.btn_next_turn.enabled = False

        if self.is_ai_turn:
            self.ai.start_turn(target_box)

    def handle_throw_button(self):
        """User toggles charge and releases stone toss."""
        if self.is_ai_turn or self.phase != "TOSS_AIM":
            return

        if not self.stone_toss.is_charging:
            # Start charging
            self.stone_toss.is_charging = True
            self.btn_throw.text = "RELEASE THROW!"
            self.btn_throw.bg_color = COLORS["foul_red"]
        else:
            # Release throw!
            self.stone_toss.trigger_throw()
            self.audio_manager.play("whoosh")
            self.phase = "STONE_FLY"
            self.btn_throw.enabled = False
            self.btn_throw.text = "THROW STONE (சில்லு எறி)"
            self.btn_throw.bg_color = COLORS["sun_yellow"]

    def handle_hop_button(self):
        """Player triggers a single-leg hop."""
        if self.is_ai_turn or self.phase not in ["HOP_RUN", "RETURN_RUN"]:
            return

        res = self.active_movement.trigger_hop(self.validator)
        if res:
            self.audio_manager.play("hop")
            if res.get("foul"):
                # Foul committed!
                self.audio_manager.play("foul")
                self.toast.show(res["message"], is_foul=True)
                turn_lost = self.score_manager.record_foul(res.get("foul_reason", "hop_foul"))
                self.end_turn(turn_lost=True)
                return

            # Successful hop
            self.score_manager.add_points(res.get("points", 10), "Hop Success")
            self.toast.show(res["message"])

            # Check if reached Malai
            if self.active_movement.at_malai and not self.active_movement.has_turned:
                self.phase = "AT_MALAI"
                self.audio_manager.play("bell")
                self.btn_hop.enabled = False
                self.btn_turn.enabled = True
                self.turn_status_msg = "Safe at Malai (மலை)! Turn around to head home."

            # Check if adjacent to stone to pick it up
            elif self.active_movement.can_pick_stone and not self.active_movement.has_picked_stone:
                self.phase = "PICK_STONE"
                self.btn_hop.enabled = False
                self.btn_pickup.enabled = True
                self.turn_status_msg = "Balance on one leg and retrieve your stone!"

            # Check if reached Home (Round Complete)
            elif self.active_movement.is_completed:
                self.audio_manager.play("victory")
                self.score_manager.complete_current_round()
                self.toast.show("ROUND COMPLETED! +100 Points!")
                self.end_turn(turn_lost=False)

    def handle_turn_button(self):
        """Player turns around at Malai (Box 8)."""
        if self.is_ai_turn or self.phase != "AT_MALAI":
            return

        if self.active_movement.turn_around():
            self.audio_manager.play("bell")
            self.phase = "RETURN_RUN"
            self.btn_turn.enabled = False
            self.btn_hop.enabled = True
            self.turn_status_msg = "Heading Home! Hop backward avoiding the stone box."

    def handle_pickup_button(self):
        """Player retrieves stone on return trip."""
        if self.is_ai_turn or self.phase != "PICK_STONE":
            return

        res = self.active_movement.pick_up_stone()
        if res:
            self.audio_manager.play("pickup")
            self.score_manager.add_points(res["points"], "Stone Retrieval")
            self.toast.show(res["message"])
            self.phase = "RETURN_RUN"
            self.btn_pickup.enabled = False
            self.btn_hop.enabled = True
            self.turn_status_msg = "Stone in hand! Hop cleanly across the home line!"

    def handle_next_turn_button(self):
        """Transits to scoreboard screen."""
        if self.score_manager.check_game_over():
            if self.on_game_over:
                self.on_game_over(self.score_manager)
        else:
            if self.on_round_finish:
                self.on_round_finish(self.score_manager)

    def handle_menu_button(self):
        if self.on_exit_menu:
            self.on_exit_menu()

    def end_turn(self, turn_lost=False):
        """Wraps up the active turn."""
        self.phase = "TURN_FINISHED"
        self.btn_throw.enabled = False
        self.btn_hop.enabled = False
        self.btn_turn.enabled = False
        self.btn_pickup.enabled = False
        self.btn_next_turn.enabled = True
        self.turn_status_msg = "Turn Finished! Click Next Turn / Scores to continue."

    def handle_event(self, event):
        """Handles mouse clicks and keyboard controls."""
        self.btn_menu.handle_event(event, self.audio_manager)

        if self.phase == "TURN_FINISHED":
            self.btn_next_turn.handle_event(event, self.audio_manager)
            if event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                self.handle_next_turn_button()
            return

        if not self.is_ai_turn:
            # Button interactions
            self.btn_throw.handle_event(event, self.audio_manager)
            self.btn_hop.handle_event(event, self.audio_manager)
            self.btn_turn.handle_event(event, self.audio_manager)
            self.btn_pickup.handle_event(event, self.audio_manager)

            # Keyboard Hotkeys (Space to Throw/Hop, T to Turn, P to Pickup)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.phase == "TOSS_AIM":
                        self.handle_throw_button()
                    elif self.phase in ["HOP_RUN", "RETURN_RUN"]:
                        self.handle_hop_button()
                    elif self.phase == "AT_MALAI":
                        self.handle_turn_button()
                    elif self.phase == "PICK_STONE":
                        self.handle_pickup_button()
                elif event.key == pygame.K_t and self.phase == "AT_MALAI":
                    self.handle_turn_button()
                elif event.key == pygame.K_p and self.phase == "PICK_STONE":
                    self.handle_pickup_button()

    def update(self, dt):
        """Updates physics, AI decisions, animations, and meters."""
        self.toast.update(dt)

        # AI Turn Handling
        if self.is_ai_turn and self.phase != "TURN_FINISHED":
            ai_event = self.ai.update(
                dt=dt,
                stone_toss=self.stone_toss,
                player_movement=self.active_movement,
                validator=self.validator,
                score_manager=self.score_manager,
                audio_manager=self.audio_manager
            )
            if ai_event:
                msg = ai_event.get("message", "")
                self.turn_status_msg = msg
                if ai_event["action"] == "ai_foul":
                    self.audio_manager.play("foul")
                    self.toast.show(msg, is_foul=True)
                    self.score_manager.record_foul("ai_foul")
                    self.end_turn(turn_lost=True)
                elif ai_event["action"] == "ai_round_complete":
                    self.audio_manager.play("victory")
                    self.score_manager.complete_current_round()
                    self.toast.show(msg)
                    self.end_turn(turn_lost=False)
                elif ai_event["action"] in ["toss_success", "ai_stone_picked"]:
                    self.toast.show(msg)

        # Human Turn Updates
        else:
            # Update Aim & Power meter during aim phase
            if self.phase == "TOSS_AIM":
                self.stone_toss.update_aim(dt)
                self.stone_toss.update_power(dt)

        # Update Flight physics
        landing_result = self.stone_toss.update_flight(dt)
        if landing_result:
            self.audio_manager.play("stone_land")
            if landing_result["success"]:
                # Clean toss!
                self.score_manager.add_points(landing_result["points"], "Clean Toss")
                self.toast.show(landing_result["message"])
                if not self.is_ai_turn:
                    self.phase = "HOP_RUN"
                    self.active_movement.start_round(landing_result["box_id"], self.validator)
                    self.btn_hop.enabled = True
                    self.turn_status_msg = f"Clean Toss in Box {landing_result['box_id']}! Begin single-leg hops (துள்ளு)!"
            else:
                # Foul on toss!
                self.audio_manager.play("foul")
                self.toast.show(landing_result["message"], is_foul=True)
                turn_lost = self.score_manager.record_foul(landing_result.get("foul_reason", "wrong_toss"))
                self.end_turn(turn_lost=True)

        # Update Player Hop Animation
        self.active_movement.update(dt)

    def draw(self, surface):
        """Renders the game screen: courtyard art, grid, stone, player, and HUD."""
        # 1. Environment Background (Tamil village courtyard)
        bg = self.asset_manager.get_image("village_bg")
        if bg:
            surface.blit(bg, (0, 0))
        else:
            surface.fill(COLORS["earth_clay"])

        # Fonts
        font_head = self.asset_manager.get_font("heading")
        font_body = self.asset_manager.get_font("body")
        font_small = self.asset_manager.get_font("small")
        font_badge = self.asset_manager.get_font("badge")

        # 2. Draw Nondi Board Grid (with Kolam chalk borders and markings)
        target_box = self.score_manager.current_player.current_round
        self.grid.draw(surface, font_large=font_body, font_small=font_badge,
                       target_box_id=target_box, stone_box_id=self.stone_toss.landed_box_id)

        # 3. Draw Stone (Kattakoi pebble & aim arrow)
        self.stone_toss.draw(surface, font=font_small)

        # 4. Draw Player Character Avatar
        self.active_movement.draw(surface, font=font_small)

        # 5. Draw Top Status & HUD Bar
        self.draw_top_hud(surface, font_head, font_body, font_small)

        # 6. Draw Right Control Panel & Meters
        self.draw_control_panel(surface, font_head, font_body, font_small)

        # 7. Menu Button
        self.btn_menu.draw(surface, font_small)

        # 8. Toast Announcement Banner
        self.toast.draw(surface, font_body)

    def draw_top_hud(self, surface, font_head, font_body, font_small):
        """Draws top information banner with turn, round, score, and foul markers."""
        hud_w = 700
        hud_rect = pygame.Rect(16, 12, hud_w, 70)
        hud_surf = pygame.Surface((hud_rect.width, hud_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(hud_surf, (20, 15, 10, 210), hud_surf.get_rect(), border_radius=10)
        pygame.draw.rect(hud_surf, COLORS["border_gold"], hud_surf.get_rect(), 2, border_radius=10)
        surface.blit(hud_surf, hud_rect.topleft)

        # Turn & Player badge
        cur_p = self.score_manager.current_player
        turn_txt = font_body.render(f"TURN: {cur_p.name.upper()}", True, COLORS["sun_yellow"])
        surface.blit(turn_txt, (hud_rect.left + 16, hud_rect.top + 10))

        # Turn action status description
        status_txt = font_small.render(self.turn_status_msg, True, COLORS["text_light"])
        surface.blit(status_txt, (hud_rect.left + 16, hud_rect.top + 38))

        # Round indicator
        round_txt = font_body.render(f"ROUND: {cur_p.current_round} / 8", True, COLORS["sand_stone"])
        surface.blit(round_txt, (hud_rect.left + 330, hud_rect.top + 10))

        # Target box
        tgt_txt = font_small.render(f"Target: Box {cur_p.current_round} (௧-௮)", True, (240, 200, 100))
        surface.blit(tgt_txt, (hud_rect.left + 330, hud_rect.top + 38))

        # Score & Fouls
        p1 = self.score_manager.player1
        p2 = self.score_manager.player2
        score_txt = font_body.render(f"{p1.name}: {p1.total_score} | {p2.name}: {p2.total_score}", True, COLORS["kolam_white"])
        surface.blit(score_txt, (hud_rect.right - score_txt.get_width() - 20, hud_rect.top + 10))

        # Fouls strike dots (Max 3)
        fouls_txt = font_small.render("FOULS:", True, (220, 200, 180))
        surface.blit(fouls_txt, (hud_rect.right - 130, hud_rect.top + 40))
        for i in range(3):
            dot_color = COLORS["foul_red"] if i < cur_p.fouls_this_turn else (80, 70, 60)
            pygame.draw.circle(surface, dot_color, (hud_rect.right - 60 + i * 16, hud_rect.top + 46), 5)

    def draw_control_panel(self, surface, font_head, font_body, font_small):
        """Draws right sidebar with meters and action buttons."""
        panel_rect = pygame.Rect(715, 95, 290, 655)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (254, 250, 240, 235), panel_surf.get_rect(), border_radius=12)
        pygame.draw.rect(panel_surf, COLORS["border_gold"], panel_surf.get_rect(), 3, border_radius=12)
        surface.blit(panel_surf, panel_rect.topleft)

        # Header card
        head_rect = pygame.Rect(panel_rect.left, panel_rect.top, panel_rect.width, 36)
        pygame.draw.rect(surface, COLORS["temple_red"], head_rect, border_top_left_radius=12, border_top_right_radius=12)
        title_txt = font_body.render("CONTROLS & ACTION (கட்டுப்பாடு)", True, COLORS["text_light"])
        surface.blit(title_txt, title_txt.get_rect(center=head_rect.center))

        # Hopping Leg Status Indicator
        leg_info = f"HOPPING LEG: {self.active_movement.hop_leg.upper()} LEG (நொண்டி)"
        leg_surf = font_small.render(leg_info, True, COLORS["earth_clay"])
        surface.blit(leg_surf, (panel_rect.left + 16, panel_rect.top + 48))

        # Phase description
        phase_map = {
            "TOSS_AIM": "Aim with oscillating line, charge power & toss!",
            "STONE_FLY": "Stone is soaring toward target box...",
            "HOP_RUN": "Hop on ONE leg! Never step in stone box!",
            "AT_MALAI": "Rest at Malai! Turn around 180°.",
            "RETURN_RUN": "Return home and retrieve stone on balance!",
            "PICK_STONE": "Retrieve stone on one leg without stepping in box!",
            "TURN_FINISHED": "Turn complete. View scorecard."
        }
        info_txt = font_small.render(phase_map.get(self.phase, ""), True, COLORS["text_dark"])
        surface.blit(info_txt, (panel_rect.left + 16, panel_rect.top + 70))

        # Stone Toss Aim / Power Gauge
        if self.phase == "TOSS_AIM" and not self.is_ai_turn:
            target_b = self.grid.get_box(self.score_manager.current_player.current_round)
            ideal_pwr = 0.5
            if target_b:
                sy = self.stone_toss.start_pos[1]
                min_reach = 60
                max_reach = (sy - self.grid.get_box(8).rect.top) + 60
                ideal_pwr = (math.hypot(target_b.center[0] - self.stone_toss.start_pos[0],
                                       sy - target_b.center[1]) - min_reach) / (max_reach - min_reach)

            self.power_meter.draw(surface, self.stone_toss.power, sweet_spot_center=ideal_pwr, font=font_small)

        # Draw Control Action Buttons
        self.btn_throw.draw(surface, font_body, font_small)
        self.btn_hop.draw(surface, font_body, font_small)
        self.btn_turn.draw(surface, font_body, font_small)
        self.btn_pickup.draw(surface, font_body, font_small)

        if self.phase == "TURN_FINISHED":
            self.btn_next_turn.draw(surface, font_body, font_small)

        # Keyboard hotkey hints at bottom
        hint1 = font_small.render("Keyboard: [SPACE] Toss / Hop", True, (120, 80, 50))
        hint2 = font_small.render("[T] Turn  [P] Pick Stone", True, (120, 80, 50))
        surface.blit(hint1, (panel_rect.left + 16, panel_rect.bottom - 46))
        surface.blit(hint2, (panel_rect.left + 16, panel_rect.bottom - 26))
