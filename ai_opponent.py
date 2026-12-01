"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Rule-Based AI Opponent with Difficulty Scaling (ai_opponent.py)
Implements intelligent decision-making, toss physics calculation, and hop sequences.
"""

import math
import random
from config import AI_SETTINGS, SCORING

class AIOpponent:
    """Simulates an authentic human-like Tamil Nondi player with tunable skill levels."""
    def __init__(self, grid, difficulty="Medium"):
        self.grid = grid
        self.difficulty = difficulty
        self.settings = AI_SETTINGS.get(difficulty, AI_SETTINGS["Medium"])
        self.name = self.settings["name"]

        # Action timer and state machine
        self.state = "IDLE" # IDLE, AIMING, THROWING, WAITING_LAND, HOPPING, AT_MALAI, TURNING, RETURNING, PICKING, DONE
        self.timer = 0.0
        self.hop_interval = self.settings["hop_delay"]
        self.target_box_id = 1
        self.is_active = False

    def set_difficulty(self, difficulty):
        """Updates AI skill tuning (Easy, Medium, Hard)."""
        self.difficulty = difficulty
        self.settings = AI_SETTINGS.get(difficulty, AI_SETTINGS["Medium"])
        self.name = self.settings["name"]
        self.hop_interval = self.settings["hop_delay"]

    def start_turn(self, target_box_id):
        """Begins AI turn for the specified round target box."""
        self.target_box_id = target_box_id
        self.state = "PREPARE_TOSS"
        self.timer = 0.8 # Brief thinking pause
        self.is_active = True

    def calculate_ideal_toss(self, stone_toss):
        """
        Calculates aim angle and power to hit target box.
        Applies error offsets inversely proportional to difficulty accuracy.
        """
        target_box = self.grid.get_box(self.target_box_id)
        if not target_box:
            return 0.0, 0.5

        # Ideal center coordinate
        tx, ty = target_box.center
        sx, sy = stone_toss.start_pos

        # Calculate exact ideal aim angle
        dx = tx - sx
        dy = sy - ty
        ideal_aim = math.atan2(dx, dy)

        # Calculate required power fraction
        min_reach = 60
        max_reach = (sy - self.grid.get_box(8).rect.top) + 60
        ideal_reach = math.hypot(dx, dy)
        ideal_power = (ideal_reach - min_reach) / (max_reach - min_reach)
        ideal_power = max(0.1, min(0.95, ideal_power))

        # Add inaccuracy variance based on difficulty
        accuracy = self.settings["toss_accuracy"]
        error_scale = (1.0 - accuracy)

        # Check if AI makes an intentional/random foul
        will_foul = random.random() > accuracy

        if will_foul:
            # Over-deflect aim or overshoot/undershoot power
            aim_error = random.choice([-1, 1]) * random.uniform(0.15, 0.35)
            pwr_error = random.choice([-1, 1]) * random.uniform(0.15, 0.30)
        else:
            # Very tight grouping within box
            aim_error = random.uniform(-0.02, 0.02) * error_scale
            pwr_error = random.uniform(-0.03, 0.03) * error_scale

        final_aim = ideal_aim + aim_error
        final_power = max(0.05, min(1.0, ideal_power + pwr_error))

        return final_aim, final_power

    def update(self, dt, stone_toss, player_movement, validator, score_manager, audio_manager=None):
        """
        Advances the AI state machine.
        Returns event dict with action description when state changes occur.
        """
        if not self.is_active:
            return None

        self.timer -= dt
        if self.timer > 0:
            return None

        # State 1: Prepare Toss
        if self.state == "PREPARE_TOSS":
            self.state = "EXECUTE_TOSS"
            self.timer = 0.5
            return {"action": "ai_aiming", "message": f"{self.name} is lining up the stone toss..."}

        # State 2: Execute Toss
        if self.state == "EXECUTE_TOSS":
            aim, pwr = self.calculate_ideal_toss(stone_toss)
            stone_toss.trigger_throw(manual_aim=aim, manual_power=pwr)
            if audio_manager:
                audio_manager.play("whoosh")
            self.state = "WAITING_LAND"
            return {"action": "ai_tossed", "message": f"{self.name} tossed the stone towards Box {self.target_box_id}!"}

        # State 3: Waiting for stone to land
        if self.state == "WAITING_LAND":
            if not stone_toss.is_flying and stone_toss.is_placed:
                # Stone has landed, check validation
                if stone_toss.is_clean_toss:
                    # Clean toss! Begin hop run
                    player_movement.start_round(stone_toss.landed_box_id, validator)
                    self.state = "HOPPING_FORWARD"
                    self.timer = self.hop_interval
                    return {"action": "toss_success", "message": f"{self.name}'s toss was CLEAN! Starting hops..."}
                else:
                    # Foul on toss! Turn ends
                    self.state = "DONE"
                    self.is_active = False
                    return {"action": "ai_foul", "message": f"{self.name} fouled on the toss!"}

        # State 4: Forward Hops
        if self.state == "HOPPING_FORWARD":
            if player_movement.can_take_next_step():
                res = player_movement.trigger_hop(validator)
                if audio_manager:
                    audio_manager.play("hop")
                self.timer = self.hop_interval

                if res and res.get("foul"):
                    self.state = "DONE"
                    self.is_active = False
                    return {"action": "ai_foul", "message": f"{self.name} committed a foul while hopping!"}

                if player_movement.at_malai:
                    self.state = "AT_MALAI"
                    self.timer = 0.7 # Rest briefly at safe haven
                    return {"action": "ai_at_malai", "message": f"{self.name} reached Malai (Safe Haven)!"}

        # State 5: At Malai -> Turn Around
        if self.state == "AT_MALAI":
            player_movement.turn_around()
            if audio_manager:
                audio_manager.play("bell")
            self.state = "HOPPING_RETURN"
            self.timer = self.hop_interval
            return {"action": "ai_turned", "message": f"{self.name} turned around at Malai to head home!"}

        # State 6: Hopping Return
        if self.state == "HOPPING_RETURN":
            # Check if adjacent to stone to pick up
            if player_movement.can_pick_stone and not player_movement.has_picked_stone:
                self.state = "PICKING_STONE"
                self.timer = 0.6
                return {"action": "ai_picking", "message": f"{self.name} is balancing to pick up the stone..."}

            if player_movement.can_take_next_step():
                res = player_movement.trigger_hop(validator)
                if audio_manager:
                    audio_manager.play("hop")
                self.timer = self.hop_interval

                if res and res.get("foul"):
                    self.state = "DONE"
                    self.is_active = False
                    return {"action": "ai_foul", "message": f"{self.name} fouled on the return run!"}

                if player_movement.is_completed:
                    self.state = "DONE"
                    self.is_active = False
                    return {"action": "ai_round_complete", "message": f"{self.name} successfully finished the round!"}

        # State 7: Picking up stone
        if self.state == "PICKING_STONE":
            res = player_movement.pick_up_stone()
            if audio_manager:
                audio_manager.play("pickup")
            self.state = "HOPPING_RETURN"
            self.timer = self.hop_interval
            return {"action": "ai_stone_picked", "message": f"{self.name} picked up the stone on one leg!"}

        return None
