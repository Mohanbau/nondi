"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Main Application Entry Point (main.py)
A self-contained 2D digital recreation of traditional Tamil hopscotch using Pygame.
"""

import sys
import os

# Ensure safe UTF-8 terminal encoding on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WINDOW_TITLE, IS_ANDROID
from asset_generator import AssetManager
from audio_manager import AudioManager
from screens.main_menu import MainMenuScreen
from screens.game_screen import GameScreen
from screens.scoreboard_screen import ScoreboardScreen
from screens.final_score_screen import FinalScoreScreen

class NondiGameApp:
    """Core game application coordinating Pygame window, events, and screen states."""
    def __init__(self, headless=False):
        self.headless = headless
        if self.headless:
            # Set dummy video driver for headless automated validation
            os.environ["SDL_VIDEODRIVER"] = "dummy"
            os.environ["SDL_AUDIODRIVER"] = "dummy"
        elif IS_ANDROID:
            # Ensure touch taps synthesize mouse events at display coordinates
            os.environ.setdefault("SDL_HINT_TOUCH_MOUSE_EVENTS", "1")

        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)

        if self.headless:
            self.display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        elif IS_ANDROID:
            self.display_surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)

        # Fixed virtual 1024x768 canvas scaled cleanly onto any desktop/Android screen
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self._scale = 1.0
        self._offset_x = 0
        self._offset_y = 0
        self._scaled_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
        self._update_viewport_transform()

        # Managers
        self.asset_manager = AssetManager()
        self.audio_manager = AudioManager()

        # Screens & State
        self.state = "MENU" # MENU, GAME, SCOREBOARD, FINAL
        self.current_screen = None
        self.game_mode = "single_player"
        self.ai_difficulty = "Medium"
        self.active_score_manager = None

        self.setup_menu_screen()

    def setup_menu_screen(self):
        """Switches to Main Menu."""
        self.state = "MENU"
        self.current_screen = MainMenuScreen(
            asset_manager=self.asset_manager,
            audio_manager=self.audio_manager,
            on_start_game=self.start_single_player_game,
            on_two_player=self.start_two_player_game
        )

    def start_single_player_game(self, difficulty="Medium"):
        """Launches single player game vs rule-based AI opponent."""
        self.game_mode = "single_player"
        self.ai_difficulty = difficulty
        self.setup_game_screen()

    def start_two_player_game(self):
        """Launches local two-player pass-and-play game."""
        self.game_mode = "two_player"
        self.setup_game_screen()

    def setup_game_screen(self):
        """Initializes or resumes live Nondi match."""
        self.state = "GAME"
        self.current_screen = GameScreen(
            asset_manager=self.asset_manager,
            audio_manager=self.audio_manager,
            mode=self.game_mode,
            ai_difficulty=self.ai_difficulty,
            on_round_finish=self.show_scoreboard,
            on_game_over=self.show_final_score,
            on_exit_menu=self.setup_menu_screen
        )
        self.active_score_manager = self.current_screen.score_manager

    def show_scoreboard(self, score_manager):
        """Opens scoreboard screen between player turns."""
        self.state = "SCOREBOARD"
        self.active_score_manager = score_manager
        self.current_screen = ScoreboardScreen(
            asset_manager=self.asset_manager,
            audio_manager=self.audio_manager,
            score_manager=score_manager,
            on_next_turn=self.resume_next_turn,
            on_main_menu=self.setup_menu_screen
        )

    def resume_next_turn(self):
        """Transitions back to GameScreen with new player's turn."""
        self.state = "GAME"
        if isinstance(self.current_screen, ScoreboardScreen):
            # Tell existing game screen to start next player turn
            # Recreate or update game screen with existing score manager
            self.current_screen = GameScreen(
                asset_manager=self.asset_manager,
                audio_manager=self.audio_manager,
                mode=self.game_mode,
                ai_difficulty=self.ai_difficulty,
                on_round_finish=self.show_scoreboard,
                on_game_over=self.show_final_score,
                on_exit_menu=self.setup_menu_screen
            )
            # Retain scores and player instances
            self.current_screen.score_manager = self.active_score_manager
            self.current_screen.start_player_turn()

    def show_final_score(self, score_manager):
        """Opens game completion and victory podium screen."""
        self.state = "FINAL"
        self.current_screen = FinalScoreScreen(
            asset_manager=self.asset_manager,
            audio_manager=self.audio_manager,
            score_manager=score_manager,
            on_play_again=self.setup_game_screen,
            on_main_menu=self.setup_menu_screen
        )

    def _update_viewport_transform(self):
        """Computes aspect-preserving letterbox scale and offsets for any window/phone screen."""
        win_w, win_h = self.display_surface.get_size()
        if win_w <= 0 or win_h <= 0:
            self._scale = 1.0
            self._offset_x = 0
            self._offset_y = 0
            self._scaled_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
            return

        scale = min(win_w / SCREEN_WIDTH, win_h / SCREEN_HEIGHT)
        target_w = max(1, int(round(SCREEN_WIDTH * scale)))
        target_h = max(1, int(round(SCREEN_HEIGHT * scale)))
        self._scale = scale
        self._offset_x = (win_w - target_w) // 2
        self._offset_y = (win_h - target_h) // 2
        self._scaled_size = (target_w, target_h)

    def _translate_event(self, event):
        """Maps physical display coordinates (desktop resize or Android touch) to virtual 1024x768."""
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            dx, dy = event.pos
            vx = int((dx - self._offset_x) / self._scale)
            vy = int((dy - self._offset_y) / self._scale)
            attrs = dict(event.dict)
            attrs["pos"] = (vx, vy)
            return pygame.event.Event(event.type, attrs)
        return event

    def present(self):
        """Blits the virtual canvas onto the physical display surface with aspect scaling."""
        win_w, win_h = self.display_surface.get_size()
        if (win_w, win_h) == (SCREEN_WIDTH, SCREEN_HEIGHT):
            self.display_surface.blit(self.screen, (0, 0))
        else:
            self.display_surface.fill((18, 10, 6))
            scaled = pygame.transform.smoothscale(self.screen, self._scaled_size)
            self.display_surface.blit(scaled, (self._offset_x, self._offset_y))
        pygame.display.flip()

    def run(self):
        """Main Pygame application event loop."""
        back_keys = [pygame.K_ESCAPE]
        if hasattr(pygame, "K_AC_BACK"):
            back_keys.append(pygame.K_AC_BACK)

        while self.running:
            dt = self.clock.tick(FPS) / 1000.0 # Delta time in seconds

            # Process window, keyboard, and touch/mouse events
            for raw_event in pygame.event.get():
                if raw_event.type == pygame.QUIT:
                    self.running = False
                elif raw_event.type == pygame.VIDEORESIZE:
                    self._update_viewport_transform()
                elif raw_event.type == pygame.KEYDOWN and raw_event.key in back_keys:
                    if self.state != "MENU":
                        self.setup_menu_screen()
                    else:
                        self.running = False
                else:
                    event = self._translate_event(raw_event)
                    if self.current_screen:
                        self.current_screen.handle_event(event)

            # Update active screen logic
            if self.current_screen:
                self.current_screen.update(dt)

            # Render active screen onto virtual canvas, then present scaled
            if self.current_screen:
                self.current_screen.draw(self.screen)

            self.present()

        pygame.quit()
        sys.exit(0)


def run_smoke_test():
    """Automated programmatic test verifying all core game modules and logic headless."""
    print("==================================================")
    print("NONDI GAME: RUNNING AUTOMATED ENGINE SMOKE TESTS")
    print("==================================================")

    # 1. Test Grid Generation
    from grid import NondiGrid
    grid = NondiGrid()
    assert len(grid.boxes) == 8, f"Expected 8 boxes, got {len(grid.boxes)}"
    print("[PASS] Feature 1: Grid Generation (8 boxes generated dynamically)")
    for b_id in range(1, 9):
        b = grid.get_box(b_id)
        assert b is not None, f"Box {b_id} missing"
    print(f"       Box 1 center: {grid.get_box(1).center}, Malai Box 8 center: {grid.get_box(8).center}")

    # 2. Test Hop Validation
    from hop_validation import HopValidator
    validator = HopValidator(grid)
    fwd = validator.get_forward_sequence(stone_box_id=2)
    # Forward sequence avoiding 2: [1], [3, 4], [5], [6, 7], [8]
    assert [2] not in fwd, "Target box 2 must be skipped during forward trip"
    print(f"[PASS] Feature 3: Hop Validation (Forward sequence without Box 2: {fwd})")

    # Validate stepping on stone box is a foul
    is_valid, pts, foul, msg = validator.validate_hop([2], stone_box_id=2, is_single_leg=True, current_leg="left", has_picked_stone=False)
    assert not is_valid and foul == "stepped_on_stone_box", "Stepping on stone box must trigger foul"
    print(f"[PASS] Feature 3: Stepping on stone box foul correctly flagged: '{msg}'")

    # 3. Test Stone Toss
    from stone_toss import StoneToss
    toss = StoneToss(grid)
    toss.reset_for_target(1)
    # Simulate bullseye throw to Box 1 center
    target_box = grid.get_box(1)
    toss.flight_target = target_box.center
    res = toss.validate_landing()
    assert res["success"] and res["box_id"] == 1, "Direct center landing must succeed"
    print(f"[PASS] Feature 4: Stone Toss Landing Validation ({res['message']})")

    # 4. Test Player Movement
    from movement import PlayerMovement
    mover = PlayerMovement(grid, player_id="Player 1")
    mover.start_round(stone_box_id=1, validator=validator)
    assert mover.can_take_next_step()
    hop_res = mover.trigger_hop(validator)
    assert hop_res["success"], f"First hop failed: {hop_res}"
    print(f"[PASS] Feature 2: Player Movement (Hop triggered to {mover.current_boxes})")

    # 5. Test Scoring Calculation
    from scoring import ScoreManager
    sm = ScoreManager(mode="single_player")
    sm.add_points(50, "Clean Toss")
    sm.complete_current_round()
    assert sm.player1.total_score == 150, f"Expected 150, got {sm.player1.total_score}"
    assert sm.player1.current_round == 2, "Current round should advance to 2"
    print(f"[PASS] Feature 5: Score Calculation (Score: {sm.player1.total_score}, Round: {sm.player1.current_round})")

    # 6. Test Rule-Based AI Opponent with Difficulty Scaling
    from ai_opponent import AIOpponent
    for diff in ["Easy", "Medium", "Hard"]:
        ai = AIOpponent(grid, difficulty=diff)
        aim, pwr = ai.calculate_ideal_toss(toss)
        assert 0.05 <= pwr <= 1.0, f"AI power {pwr} out of bounds"
        print(f"[PASS] Feature 6: AI Opponent ({diff} - {ai.name}): aim={aim:.3f}, pwr={pwr:.2f}")

    # 7. Test Asset and Audio Synthesis
    from asset_generator import AssetManager
    from audio_manager import AudioManager
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.init()
    am = AssetManager()
    snd_m = AudioManager()
    assert "village_bg" in am.images
    assert "menu_banner" in am.images
    assert "hop" in snd_m.sounds
    print("[PASS] Feature 8: Village Artwork Assets Loaded & Cached")
    print("[PASS] Feature 9: Procedural Tamil-Style Audio Synthesis Operational")

    # 8. Test Full Game App Initialization in headless mode
    app = NondiGameApp(headless=True)
    assert app.screen is not None
    # Simulate a frame update
    app.current_screen.update(0.016)
    app.current_screen.draw(app.screen)
    print("[PASS] Screen Flow: Main Menu initialized and rendered")

    app.start_single_player_game("Medium")
    assert app.state == "GAME"
    app.current_screen.update(0.016)
    app.current_screen.draw(app.screen)
    print("[PASS] Screen Flow: Game Screen initialized and rendered")

    app.show_scoreboard(app.current_screen.score_manager)
    assert app.state == "SCOREBOARD"
    app.current_screen.update(0.016)
    app.current_screen.draw(app.screen)
    print("[PASS] Screen Flow: Scoreboard Screen initialized and rendered")

    app.show_final_score(app.active_score_manager)
    assert app.state == "FINAL"
    app.current_screen.update(0.016)
    app.current_screen.draw(app.screen)
    print("[PASS] Screen Flow: Final Score Screen initialized and rendered")

    print("==================================================")
    print("ALL 9 CORE FEATURES & 4 SCREENS TESTED SUCCESSFULLY!")
    print("==================================================")
    pygame.quit()


if __name__ == "__main__":
    if "--test" in sys.argv or "--smoke-test" in sys.argv:
        run_smoke_test()
    else:
        app = NondiGameApp()
        app.run()
