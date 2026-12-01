"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Player Movement & Animation Module (movement.py)
Handles single-leg hop physics, bounce arcs, straddle poses, and stone pickup.
"""

import math
import pygame
from config import COLORS, HOP_RULES, SCORING

class PlayerMovement:
    """Manages player avatar state, hops, foot placements, and animations."""
    def __init__(self, grid, player_id="Player 1", color=COLORS["peacock_blue"]):
        self.grid = grid
        self.player_id = player_id
        self.color = color

        # Standing and target position
        self.home_pos = (grid.center_x, grid.start_y + 35)
        self.x, self.y = self.home_pos
        self.target_x, self.target_y = self.home_pos
        self.start_hop_pos = self.home_pos

        # Hopping mechanics
        self.hop_leg = "left"        # Leg currently hopped on
        self.is_hopping = False
        self.hop_progress = 0.0
        self.hop_duration = 0.35     # Seconds per hop
        self.hop_timer = 0.0
        self.hop_apex_height = 36    # Pixels of vertical hop bounce

        # State along the round journey
        self.facing = "up"           # "up" (heading to Malai) or "down" (heading Home)
        self.at_malai = False
        self.has_turned = False
        self.has_picked_stone = False
        self.can_pick_stone = False
        self.is_completed = False
        self.is_foul = False

        # Sequence of steps for this round
        self.forward_steps = []
        self.return_steps = []
        self.current_step_list = []
        self.current_step_idx = -1
        self.current_boxes = []      # List of boxes currently occupied (e.g. [1] or [3, 4])
        self.stone_box_id = None

        # Balance meter (0 to 100)
        self.balance = 100.0

    def start_round(self, stone_box_id, validator):
        """Initializes the round path sequence avoiding the stone box."""
        self.stone_box_id = stone_box_id
        self.forward_steps = validator.get_forward_sequence(stone_box_id)
        self.return_steps = validator.get_return_sequence(stone_box_id)

        self.current_step_list = self.forward_steps
        self.current_step_idx = -1
        self.current_boxes = []
        self.facing = "up"
        self.at_malai = False
        self.has_turned = False
        self.has_picked_stone = False
        self.can_pick_stone = False
        self.is_completed = False
        self.is_foul = False
        self.balance = 100.0
        self.hop_leg = "left"

        self.x, self.y = self.home_pos
        self.target_x, self.target_y = self.home_pos
        self.start_hop_pos = self.home_pos
        self.is_hopping = False

    def get_step_target_coords(self, boxes):
        """Calculates visual center coordinate for landing on given box or double boxes."""
        if boxes == [0]:
            return self.home_pos
        if len(boxes) == 1:
            box = self.grid.get_box(boxes[0])
            return box.center
        elif len(boxes) == 2:
            # Midpoint between double boxes
            b1 = self.grid.get_box(boxes[0])
            b2 = self.grid.get_box(boxes[1])
            return ((b1.center[0] + b2.center[0]) // 2, (b1.center[1] + b2.center[1]) // 2)
        return self.home_pos

    def can_take_next_step(self):
        """Returns True if player is idle and ready to take next hop."""
        if self.is_hopping or self.is_completed or self.is_foul:
            return False
        if self.at_malai and not self.has_turned:
            return False # Must turn around first!
        if self.can_pick_stone and not self.has_picked_stone:
            return False # Must retrieve stone first before crossing stone zone!
        return True

    def trigger_hop(self, validator):
        """
        Executes the next hop in sequence.
        Returns validation result dict.
        """
        if not self.can_take_next_step():
            return None

        next_idx = self.current_step_idx + 1

        # Check if transitioning from forward to Malai turn
        if self.facing == "up" and next_idx >= len(self.forward_steps):
            # Already at Malai
            return None

        # Check if reached end of return steps
        if self.facing == "down" and next_idx >= len(self.return_steps):
            self.is_completed = True
            return {
                "success": True,
                "completed": True,
                "points": SCORING["round_completion_bonus"],
                "message": "ROUND VICTORY! Successfully completed the Nondi run! (+100 Pts)"
            }

        target_boxes = self.current_step_list[next_idx]
        is_single_leg = (len(target_boxes) == 1 and target_boxes != [8] and target_boxes != [0])

        # Validate according to hop rules
        valid, points, foul_reason, msg = validator.validate_hop(
            target_step_boxes=target_boxes,
            stone_box_id=self.stone_box_id,
            is_single_leg=is_single_leg,
            current_leg=self.hop_leg,
            has_picked_stone=self.has_picked_stone
        )

        # Set up hop animation
        self.start_hop_pos = (self.x, self.y)
        self.target_x, self.target_y = self.get_step_target_coords(target_boxes)
        self.is_hopping = True
        self.hop_progress = 0.0
        self.hop_timer = 0.0
        self.current_step_idx = next_idx
        self.current_boxes = target_boxes

        if not valid:
            self.is_foul = True
            return {
                "success": False,
                "foul": True,
                "foul_reason": foul_reason,
                "points": points,
                "message": msg
            }

        # Check if landed at Box 8 (Malai)
        if target_boxes == [8]:
            self.at_malai = True

        # Check if adjacent to stone on return journey to pick it up
        if self.facing == "down" and not self.has_picked_stone:
            # Check if stone box is next in sequence
            if self.is_adjacent_to_stone(target_boxes):
                self.can_pick_stone = True

        return {
            "success": True,
            "foul": False,
            "points": points,
            "message": msg,
            "at_malai": self.at_malai,
            "can_pick_stone": self.can_pick_stone
        }

    def is_adjacent_to_stone(self, current_boxes):
        """Detects if player is standing in the box immediately preceding the stone on return."""
        sb = self.stone_box_id
        # In Nondi return flow: 8 -> 6&7 -> 5 -> 3&4 -> 2 -> 1 -> Home
        if sb in [6, 7] and 8 in current_boxes:
            return True
        if sb == 5 and any(b in [6, 7] for b in current_boxes):
            return True
        if sb in [3, 4] and 5 in current_boxes:
            return True
        if sb == 2 and any(b in [3, 4] for b in current_boxes):
            return True
        if sb == 1 and 2 in current_boxes:
            return True
        return False

    def turn_around(self):
        """Turns 180 degrees at Box 8 (Malai) to start return journey."""
        if self.at_malai and not self.has_turned:
            self.has_turned = True
            self.facing = "down"
            self.current_step_list = self.return_steps
            self.current_step_idx = -1 # Start return sequence
            return True
        return False

    def pick_up_stone(self):
        """Retrieves the stone while balancing on one leg."""
        if self.can_pick_stone and not self.has_picked_stone:
            self.has_picked_stone = True
            self.can_pick_stone = False
            return {
                "success": True,
                "points": SCORING["pickup_success"],
                "message": "Perfect Balance! Picked up the stone cleanly! (+40 Pts)"
            }
        return None

    def update(self, dt):
        """Updates hop animation arc and coordinates."""
        if self.is_hopping:
            self.hop_timer += dt
            self.hop_progress = min(1.0, self.hop_timer / self.hop_duration)

            sx, sy = self.start_hop_pos
            tx, ty = self.target_x, self.target_y
            t = self.hop_progress

            self.x = sx + (tx - sx) * t
            self.y = sy + (ty - sy) * t

            if self.hop_progress >= 1.0:
                self.is_hopping = False
                self.x = self.target_x
                self.y = self.target_y

    def draw(self, surface, font=None):
        """Renders the player character avatar with traditional attire & hopping pose."""
        # Calculate vertical bounce elevation during hop
        bounce_y = 0
        if self.is_hopping:
            t = self.hop_progress
            bounce_y = 4 * self.hop_apex_height * t * (1 - t)

        draw_x = int(self.x)
        draw_y = int(self.y - bounce_y)

        # 1. Ground contact shadow
        shadow_scale = 1.0 - (bounce_y / (self.hop_apex_height * 1.5))
        shadow_w = max(8, int(26 * shadow_scale))
        shadow_h = max(4, int(12 * shadow_scale))
        shadow_surf = pygame.Surface((shadow_w * 2, shadow_h * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (20, 15, 10, 110), shadow_surf.get_rect())
        surface.blit(shadow_surf, (draw_x - shadow_w, int(self.y) - shadow_h // 2))

        # 2. Player Body Elements
        is_straddle = len(self.current_boxes) == 2 and not self.is_hopping
        is_at_malai_rest = self.at_malai and not self.is_hopping

        # Head with traditional turban/kondai
        head_radius = 11
        head_y = draw_y - 36
        pygame.draw.circle(surface, (217, 160, 120), (draw_x, head_y), head_radius) # Skin tone
        # Hair knot / hair
        pygame.draw.circle(surface, (40, 25, 15), (draw_x, head_y - 5), 8)
        # Vibhuti / Tilak mark (traditional forehead mark)
        pygame.draw.line(surface, (255, 255, 255), (draw_x - 4, head_y - 2), (draw_x + 4, head_y - 2), 2)
        pygame.draw.circle(surface, COLORS["temple_red"], (draw_x, head_y - 2), 2)

        # Torso (Cotton Kurta / Angavastram)
        torso_rect = pygame.Rect(draw_x - 10, head_y + 9, 20, 22)
        pygame.draw.rect(surface, self.color, torso_rect, border_radius=4)
        # Gold zari border on kurta
        pygame.draw.line(surface, COLORS["temple_gold"], (torso_rect.left, torso_rect.top + 4), 
                         (torso_rect.right, torso_rect.top + 4), 2)

        # Legs & Feet (Single-Leg Nondi vs Straddle Pose)
        legs_top_y = torso_rect.bottom
        if is_straddle or is_at_malai_rest:
            # Both feet planted wide (Double landing straddle)
            left_foot_x = draw_x - 14
            right_foot_x = draw_x + 14
            foot_y = draw_y
            pygame.draw.line(surface, (217, 160, 120), (draw_x - 6, legs_top_y), (left_foot_x, foot_y), 4)
            pygame.draw.line(surface, (217, 160, 120), (draw_x + 6, legs_top_y), (right_foot_x, foot_y), 4)
            # Feet sandals
            pygame.draw.circle(surface, (140, 90, 50), (left_foot_x, foot_y), 4)
            pygame.draw.circle(surface, (140, 90, 50), (right_foot_x, foot_y), 4)
        else:
            # Single-Leg Nondi Hopping Pose!
            # Standing/hopping leg (straight down)
            hop_x = draw_x - 3 if self.hop_leg == "left" else draw_x + 3
            pygame.draw.line(surface, (217, 160, 120), (hop_x, legs_top_y), (hop_x, draw_y), 5)
            pygame.draw.circle(surface, (140, 90, 50), (hop_x, draw_y), 4) # Foot plant

            # Lifted bent leg (tucked backward in classic Nondi pose)
            lift_hip_x = draw_x + 6 if self.hop_leg == "left" else draw_x - 6
            knee_x = lift_hip_x + 12
            knee_y = legs_top_y + 8
            bent_foot_x = lift_hip_x + 6
            bent_foot_y = legs_top_y + 2
            pygame.draw.line(surface, (217, 160, 120), (lift_hip_x, legs_top_y), (knee_x, knee_y), 4)
            pygame.draw.line(surface, (217, 160, 120), (knee_x, knee_y), (bent_foot_x, bent_foot_y), 4)

        # Arms spread for balancing
        arm_y = torso_rect.top + 6
        pygame.draw.line(surface, (217, 160, 120), (draw_x - 10, arm_y), (draw_x - 22, arm_y - 4), 4)
        pygame.draw.line(surface, (217, 160, 120), (draw_x + 10, arm_y), (draw_x + 22, arm_y - 4), 4)

        # Stone in hand if picked up
        if self.has_picked_stone:
            pygame.draw.circle(surface, (90, 90, 100), (draw_x - 22, arm_y - 4), 6)

        # Small player badge above head
        if font:
            badge_txt = font.render(self.player_id, True, COLORS["text_light"])
            bg_rect = badge_txt.get_rect(center=(draw_x, head_y - 18))
            pad_rect = bg_rect.inflate(8, 4)
            pygame.draw.rect(surface, (20, 20, 20, 200), pad_rect, border_radius=4)
            surface.blit(badge_txt, bg_rect)
