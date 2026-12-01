"""
NONDI: Comprehensive Multi-Step Gameplay & Simulation Test Suite (test_gameplay.py)
Tests full gameplay loop, physics, hop validation, fouls, scoring, and AI turns.
"""

import os
import sys
import pygame

# Set dummy drivers for headless testing
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from config import SCORING, SCREEN_WIDTH, SCREEN_HEIGHT
from grid import NondiGrid
from stone_toss import StoneToss
from movement import PlayerMovement
from hop_validation import HopValidator
from scoring import ScoreManager
from ai_opponent import AIOpponent
from asset_generator import AssetManager
from audio_manager import AudioManager
from screens.game_screen import GameScreen

def test_full_round_simulation():
    print("\n--- TEST 1: HUMAN PLAYER ROUND 1 SIMULATION ---")
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    grid = NondiGrid()
    validator = HopValidator(grid)
    toss = StoneToss(grid)
    mover = PlayerMovement(grid, player_id="Player 1")
    sm = ScoreManager(mode="single_player")

    # Step 1: Toss stone into Box 1 center (Bullseye)
    toss.reset_for_target(1)
    toss.flight_target = grid.get_box(1).center
    res_toss = toss.validate_landing()
    assert res_toss["success"] and res_toss["box_id"] == 1
    sm.add_points(res_toss["points"], "Clean Toss")
    print(f"1. Stone tossed into Box 1: {res_toss['message']} (Score: {sm.player1.total_score})")

    # Step 2: Initialize hop path (avoiding Box 1)
    mover.start_round(stone_box_id=1, validator=validator)
    print(f"2. Forward steps calculated: {mover.forward_steps}")
    # Forward steps: [[2], [3, 4], [5], [6, 7], [8]]

    # Step 3: Hop through forward steps
    while not mover.at_malai:
        assert mover.can_take_next_step()
        hop_res = mover.trigger_hop(validator)
        assert hop_res["success"], f"Forward hop failed: {hop_res}"
        sm.add_points(hop_res["points"], "Hop Step")
        mover.update(1.0) # Complete animation

    print(f"3. Arrived at Malai (Box 8)! (Score: {sm.player1.total_score})")
    assert mover.at_malai

    # Step 4: Turn around at Malai
    turned = mover.turn_around()
    assert turned and mover.facing == "down"
    print("4. Turned around 180 degrees at Malai. Return steps:", mover.return_steps)

    # Step 5: Hop return steps until adjacent to stone
    # Return steps: [[6, 7], [5], [3, 4], [2], [0]]
    # Since stone is in Box 1, player hops until Box 2, then picks up stone
    while not mover.can_pick_stone:
        hop_res = mover.trigger_hop(validator)
        assert hop_res["success"], f"Return hop failed: {hop_res}"
        sm.add_points(hop_res["points"], "Return Hop")
        mover.update(1.0)

    print(f"5. Arrived at Box {mover.current_boxes} adjacent to stone in Box 1! Balance ready.")
    assert mover.can_pick_stone and not mover.has_picked_stone

    # Step 6: Pick up stone on one leg
    pick_res = mover.pick_up_stone()
    assert pick_res["success"] and mover.has_picked_stone
    sm.add_points(pick_res["points"], "Stone Pickup")
    print(f"6. Stone retrieved! {pick_res['message']} (Score: {sm.player1.total_score})")

    # Step 7: Final hop across home line [0]
    final_hop = mover.trigger_hop(validator)
    assert final_hop["success"]
    sm.complete_current_round()
    mover.update(1.0)
    print(f"7. Crossed home line! Round complete. (Score: {sm.player1.total_score}, Round: {sm.player1.current_round})")
    assert sm.player1.current_round == 2
    assert sm.player1.rounds_won == 1
    print("[PASS] Full Round 1 simulation passed with flying colors!")

def test_ai_turn_simulation():
    print("\n--- TEST 2: AI OPPONENT SIMULATION ---")
    grid = NondiGrid()
    am = AssetManager()
    snd = AudioManager()
    game = GameScreen(am, snd, mode="single_player", ai_difficulty="Hard")

    # Force switch turn to AI
    game.score_manager.switch_turn()
    assert game.is_ai_turn
    game.start_player_turn()
    print(f"AI Turn started for {game.score_manager.current_player.name}")

    # Step through simulation frames
    for step in range(300):
        game.update(0.1) # 100ms per frame
        if game.phase == "TURN_FINISHED":
            break

    print(f"AI Turn finished in phase: {game.phase}. Status: {game.turn_status_msg}")
    print(f"AI Total Score: {game.score_manager.player2.total_score}, Fouls: {game.score_manager.player2.total_fouls}")
    print("[PASS] AI turn simulation executed without exceptions!")

def test_foul_cases():
    print("\n--- TEST 3: ALL FOUL SCENARIOS VERIFICATION ---")
    grid = NondiGrid()
    validator = HopValidator(grid)
    toss = StoneToss(grid)

    # 1. Out of Bounds Toss
    toss.flight_target = (-50, -50)
    res_out = toss.validate_landing()
    assert not res_out["success"] and res_out["foul_reason"] == "out_of_bounds"
    print("[PASS] Out of bounds toss foul verified:", res_out["message"])

    # 2. Line Touch Toss (near border)
    box1 = grid.get_box(1)
    toss.flight_target = (box1.rect.left + 2, box1.rect.centery)
    res_line = toss.validate_landing()
    assert not res_line["success"] and res_line["foul_reason"] == "line_touch"
    print("[PASS] Stone line touch foul verified:", res_line["message"])

    # 3. Wrong Box Toss (Aim was 1, landed in 5)
    box5 = grid.get_box(5)
    toss.target_box_id = 1
    toss.flight_target = box5.center
    res_wrong = toss.validate_landing()
    assert not res_wrong["success"] and res_wrong["foul_reason"] == "wrong_box"
    print("[PASS] Wrong box landing foul verified:", res_wrong["message"])

    # 4. Stepping on Stone Box
    val_stone, pts, reason, msg = validator.validate_hop([3], stone_box_id=3, is_single_leg=True, current_leg="left", has_picked_stone=False)
    assert not val_stone and reason == "stepped_on_stone_box"
    print("[PASS] Stepping in stone box foul verified:", msg)

    # 5. Two feet in single box foul
    val_2feet, pts, reason, msg = validator.validate_hop([5], stone_box_id=1, is_single_leg=False, current_leg="left", has_picked_stone=False)
    assert not val_2feet and reason == "two_feet_single_box"
    print("[PASS] Two feet in single box foul verified:", msg)

    pygame.quit()

if __name__ == "__main__":
    test_full_round_simulation()
    test_ai_turn_simulation()
    test_foul_cases()
    print("\n>>> ALL TEST CASES PASSED SUCCESSFULLY! <<<")
