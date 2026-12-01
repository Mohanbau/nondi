"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Stone Toss Mechanism & Physics Module (stone_toss.py)
Implements aiming meter, power charging, parabolic trajectory, and rule validation.
"""

import math
import random
import pygame
from config import COLORS, STONE_CONFIG, SCORING

class StoneToss:
    """Handles aiming, charging, flight trajectory, and landing validation for the stone."""
    def __init__(self, grid):
        self.grid = grid
        self.radius = STONE_CONFIG["radius"]
        self.start_pos = (grid.center_x, grid.start_y + 35)

        # Aiming state (-max_angle to +max_angle)
        self.aim_angle = 0.0
        self.aim_dir = 1
        self.aim_speed = STONE_CONFIG["aim_speed"]
        self.max_aim_angle = STONE_CONFIG["aim_max_angle"]

        # Power charging state (0.0 to 1.0)
        self.power = 0.0
        self.power_dir = 1
        self.power_speed = STONE_CONFIG["power_charge_speed"]
        self.is_charging = False

        # Flight animation state
        self.is_flying = False
        self.flight_progress = 0.0 # 0.0 to 1.0
        self.flight_duration = 0.75 # seconds
        self.flight_timer = 0.0

        # Current physical coordinates & resting state
        self.current_x = self.start_pos[0]
        self.current_y = self.start_pos[1]
        self.flight_start = self.start_pos
        self.flight_target = self.start_pos
        self.target_box_id = 1
        self.landed_box_id = None
        self.is_clean_toss = False
        self.is_placed = False

    def reset_for_target(self, target_box_id):
        """Prepares a new toss attempt towards target_box_id."""
        self.target_box_id = target_box_id
        self.aim_angle = 0.0
        self.aim_dir = 1
        self.power = 0.0
        self.power_dir = 1
        self.is_charging = False
        self.is_flying = False
        self.flight_progress = 0.0
        self.is_placed = False
        self.landed_box_id = None
        self.current_x, self.current_y = self.start_pos

    def update_aim(self, dt):
        """Oscillates the aiming indicator smoothly back and forth."""
        if not self.is_flying and not self.is_placed:
            self.aim_angle += self.aim_dir * self.aim_speed * dt
            if self.aim_angle > self.max_aim_angle:
                self.aim_angle = self.max_aim_angle
                self.aim_dir = -1
            elif self.aim_angle < -self.max_aim_angle:
                self.aim_angle = -self.max_aim_angle
                self.aim_dir = 1

    def update_power(self, dt):
        """Oscillates the power charging meter when charging."""
        if self.is_charging and not self.is_flying:
            self.power += self.power_dir * self.power_speed * dt
            if self.power >= 1.0:
                self.power = 1.0
                self.power_dir = -1
            elif self.power <= 0.05:
                self.power = 0.05
                self.power_dir = 1

    def trigger_throw(self, manual_aim=None, manual_power=None):
        """
        Launches the stone using the current aim & power (or provided overrides for AI).
        Calculates landing coordinates and starts the flight arc.
        """
        if self.is_flying or self.is_placed:
            return

        aim = self.aim_angle if manual_aim is None else manual_aim
        pwr = self.power if manual_power is None else manual_power

        # Target box center point gives ideal trajectory
        target_box = self.grid.get_box(self.target_box_id)
        if not target_box:
            return

        # Distance from baseline to target box center
        ideal_distance = math.hypot(target_box.center[0] - self.start_pos[0],
                                    self.start_pos[1] - target_box.center[1])

        # Power maps from 0.0 -> near box 1, 1.0 -> overshoot box 8
        # Ideal power for target box
        min_reach = 60
        max_reach = (self.start_pos[1] - self.grid.get_box(8).rect.top) + 60
        actual_reach = min_reach + pwr * (max_reach - min_reach)

        # Landing x, y based on aim angle deflection and power reach
        land_x = self.start_pos[0] + math.sin(aim) * actual_reach
        land_y = self.start_pos[1] - math.cos(aim) * actual_reach

        self.flight_start = (self.current_x, self.current_y)
        self.flight_target = (land_x, land_y)
        self.is_flying = True
        self.flight_progress = 0.0
        self.flight_timer = 0.0
        self.is_charging = False

    def update_flight(self, dt):
        """Advances stone parabolic arc animation and detects landing on completion."""
        if not self.is_flying:
            return None

        self.flight_timer += dt
        self.flight_progress = min(1.0, self.flight_timer / self.flight_duration)

        # Linear interpolation in X and Y
        sx, sy = self.flight_start
        tx, ty = self.flight_target
        t = self.flight_progress
        self.current_x = sx + (tx - sx) * t
        self.current_y = sy + (ty - sy) * t

        if self.flight_progress >= 1.0:
            self.is_flying = False
            self.is_placed = True
            return self.validate_landing()

        return None

    def validate_landing(self):
        """
        Validates the stone's final position according to authentic Tamil Nondi rules.
        Returns a dict with:
          - 'success': bool
          - 'box_id': int or None
          - 'is_bullseye': bool
          - 'points': int
          - 'message': str
          - 'foul_reason': str or None
        """
        lx, ly = self.flight_target
        box = self.grid.get_box_at(lx, ly)

        # Rule 1: Outside any box
        if not box:
            self.landed_box_id = None
            self.is_clean_toss = False
            return {
                "success": False,
                "box_id": None,
                "is_bullseye": False,
                "points": SCORING["foul_wrong_toss"],
                "message": "FOUL! Stone landed completely outside the grid! (வெளியே போயிற்று)",
                "foul_reason": "out_of_bounds"
            }

        self.landed_box_id = box.box_id

        # Rule 2: Line touch foul (கல் கோட்டில் விழுந்தது)
        if box.is_near_boundary(lx, ly, margin=7):
            self.is_clean_toss = False
            return {
                "success": False,
                "box_id": box.box_id,
                "is_bullseye": False,
                "points": SCORING["foul_line_touch"],
                "message": f"FOUL! Stone touched the chalk border of Box {box.box_id}! (கோட்டு மிதி)",
                "foul_reason": "line_touch"
            }

        # Rule 3: Landed in the wrong box
        if box.box_id != self.target_box_id:
            self.is_clean_toss = False
            return {
                "success": False,
                "box_id": box.box_id,
                "is_bullseye": False,
                "points": SCORING["foul_wrong_toss"],
                "message": f"FOUL! Landed in Box {box.box_id} instead of Target Box {self.target_box_id}!",
                "foul_reason": "wrong_box"
            }

        # Clean toss! Check if bullseye (close to box center)
        dist_to_center = math.hypot(lx - box.center[0], ly - box.center[1])
        is_bullseye = dist_to_center < 18
        points = SCORING["clean_toss"] + (SCORING["bullseye_toss_bonus"] if is_bullseye else 0)
        self.is_clean_toss = True

        msg = f"CLEAN TOSS in Box {box.box_id}!"
        if is_bullseye:
            msg += " Bullseye Center Bonus! (+75 Pts)"
        else:
            msg += f" (+{points} Pts)"

        return {
            "success": True,
            "box_id": box.box_id,
            "is_bullseye": is_bullseye,
            "points": points,
            "message": msg,
            "foul_reason": None
        }

    def draw(self, surface, font=None):
        """Draws the stone (and arc altitude shadow) and aiming gauges."""
        # 1. Draw flight parabolic height offset
        z_offset = 0
        if self.is_flying:
            # Parabolic apex height up to 60px
            t = self.flight_progress
            z_offset = 4 * 70 * t * (1 - t)

        # Draw ground shadow first
        shadow_rect = pygame.Rect(0, 0, int(self.radius * 2.2), int(self.radius * 1.3))
        shadow_rect.center = (int(self.current_x), int(self.current_y))
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (20, 15, 10, 100), shadow_surf.get_rect())
        surface.blit(shadow_surf, shadow_rect.topleft)

        # Draw the flat river pebble / Kattakoi
        stone_y = int(self.current_y - z_offset)
        stone_x = int(self.current_x)

        # Outer pebble stone
        pygame.draw.circle(surface, STONE_CONFIG["stone_color"], (stone_x, stone_y), self.radius)
        # Highlight rim
        pygame.draw.circle(surface, STONE_CONFIG["stone_highlight"], (stone_x - 3, stone_y - 3), self.radius // 2)
        # Stone border outline
        pygame.draw.circle(surface, (30, 30, 35), (stone_x, stone_y), self.radius, 2)

        # 2. Draw Aiming Guide Line and Indicator if ready to toss
        if not self.is_flying and not self.is_placed:
            aim_len = 110
            end_x = self.start_pos[0] + math.sin(self.aim_angle) * aim_len
            end_y = self.start_pos[1] - math.cos(self.aim_angle) * aim_len

            # Dotted or glow trajectory indicator
            pygame.draw.line(surface, (255, 215, 0, 180), self.start_pos, (int(end_x), int(end_y)), 3)
            pygame.draw.circle(surface, COLORS["sun_yellow"], (int(end_x), int(end_y)), 6)
