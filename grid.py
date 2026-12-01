"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Grid Generation Module (grid.py)
Dynamic 2D Nondi board layout with authentic Tamil styling & geometry.
"""

import math
import pygame
from config import COLORS, GRID_CONFIG

# Tamil numerals for authentic cultural presentation
TAMIL_NUMERALS = {
    1: ("1", "௧"),
    2: ("2", "௨"),
    3: ("3", "௩"),
    4: ("4", "௪"),
    5: ("5", "௫"),
    6: ("6", "௬"),
    7: ("7", "௭"),
    8: ("8 (மலை)", "௮ - MALAI"),
}

class NondiBox:
    """Represents a single hopscotch cell on the Nondi board."""
    def __init__(self, box_id, box_type, rect, label, tamil_numeral):
        self.box_id = box_id
        self.box_type = box_type  # 'single', 'double_left', 'double_right', 'safe_haven'
        self.rect = rect
        self.label = label
        self.tamil_numeral = tamil_numeral
        self.center = (rect.centerx, rect.centery)
        self.owner = None          # Player 1 or Player 2 if claimed as Veedu (House)
        self.is_highlighted = False
        self.is_stone_target = False

    def contains_point(self, x, y):
        """Returns True if point (x, y) is inside the box rectangle."""
        if self.box_type == 'safe_haven':
            # Check upper half ellipse
            rx = self.rect.width / 2.0
            ry = self.rect.height
            cx = self.rect.centerx
            cy = self.rect.bottom
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if y <= cy and (dx * dx + dy * dy <= 1.05):
                return True
            return self.rect.collidepoint(x, y)
        return self.rect.collidepoint(x, y)

    def is_near_boundary(self, x, y, margin=8):
        """Checks if a point is dangerously close to the chalk lines (foul zone)."""
        r = self.rect
        if x < r.left + margin or x > r.right - margin:
            return True
        if y < r.top + margin or y > r.bottom - margin:
            return True
        return False


class NondiGrid:
    """Dynamic 2D Nondi board with traditional chalk lines & Tamil motifs."""
    def __init__(self, center_x=None, start_y=None):
        self.center_x = center_x or GRID_CONFIG["board_center_x"]
        self.start_y = start_y or GRID_CONFIG["board_start_y"]
        self.box_w = GRID_CONFIG["box_width"]
        self.box_h = GRID_CONFIG["box_height"]
        self.double_w = GRID_CONFIG["double_box_width"]
        self.boxes = {}
        self.generate_grid()

    def generate_grid(self):
        """Generates dynamic coordinates and bounding boxes for all 8 Nondi regions."""
        self.boxes.clear()
        cx = self.center_x
        sy = self.start_y
        bw = self.box_w
        bh = self.box_h
        dw = self.double_w

        # Box 1: Bottom single box
        r1 = pygame.Rect(cx - bw // 2, sy - bh, bw, bh)
        self.boxes[1] = NondiBox(1, 'single', r1, "1", TAMIL_NUMERALS[1][1])

        # Box 2: Single box directly above Box 1
        r2 = pygame.Rect(cx - bw // 2, r1.top - bh, bw, bh)
        self.boxes[2] = NondiBox(2, 'single', r2, "2", TAMIL_NUMERALS[2][1])

        # Boxes 3 & 4: Double boxes side by side above Box 2
        # Left: 3, Right: 4
        y_34 = r2.top - bh
        r3 = pygame.Rect(cx - dw, y_34, dw, bh)
        r4 = pygame.Rect(cx, y_34, dw, bh)
        self.boxes[3] = NondiBox(3, 'double_left', r3, "3", TAMIL_NUMERALS[3][1])
        self.boxes[4] = NondiBox(4, 'double_right', r4, "4", TAMIL_NUMERALS[4][1])

        # Box 5: Single box above double pair 3 & 4
        y_5 = y_34 - bh
        r5 = pygame.Rect(cx - bw // 2, y_5, bw, bh)
        self.boxes[5] = NondiBox(5, 'single', r5, "5", TAMIL_NUMERALS[5][1])

        # Boxes 6 & 7: Double boxes side by side above Box 5
        y_67 = y_5 - bh
        r6 = pygame.Rect(cx - dw, y_67, dw, bh)
        r7 = pygame.Rect(cx, y_67, dw, bh)
        self.boxes[6] = NondiBox(6, 'double_left', r6, "6", TAMIL_NUMERALS[6][1])
        self.boxes[7] = NondiBox(7, 'double_right', r7, "7", TAMIL_NUMERALS[7][1])

        # Box 8: Safe Haven ("Malai" / Mountain Peak / Heaven)
        # Semicircular arched box capping the top
        haven_h = int(bh * 1.15)
        haven_w = int(dw * 2)
        r8 = pygame.Rect(cx - haven_w // 2, y_67 - haven_h, haven_w, haven_h)
        self.boxes[8] = NondiBox(8, 'safe_haven', r8, "8 (MALAI)", TAMIL_NUMERALS[8][1])

        # Precalculate home baseline (where player stands before round starts)
        self.home_stand_pos = (cx, sy + 35)

    def get_box(self, box_id):
        """Returns the NondiBox with given ID (1 to 8)."""
        return self.boxes.get(box_id)

    def get_box_at(self, x, y):
        """Finds which box contains coordinate (x, y). Returns box or None."""
        for box_id in (8, 7, 6, 5, 4, 3, 2, 1):
            box = self.boxes[box_id]
            if box.contains_point(x, y):
                return box
        return None

    def check_line_touch(self, x, y, margin=6):
        """
        Determines if point (x, y) touches an inner chalk line (Foul condition).
        Returns True if close to borders between boxes or outside perimeter.
        """
        box = self.get_box_at(x, y)
        if not box:
            return True  # Completely outside board is out/foul
        return box.is_near_boundary(x, y, margin=margin)

    def draw(self, surface, font_large=None, font_small=None, target_box_id=None, stone_box_id=None):
        """Renders the traditional Tamil chalk-drawn Nondi board on the surface."""
        # 1. Subtle earthen ground tint behind the grid
        ground_rect = pygame.Rect(self.center_x - self.double_w - 20, 
                                  self.boxes[8].rect.top - 20, 
                                  self.double_w * 2 + 40, 
                                  self.start_y - self.boxes[8].rect.top + 60)
        
        # Ground shading with warm terracotta courtyard glow
        court_surf = pygame.Surface((ground_rect.width, ground_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(court_surf, (210, 105, 30, 35), court_surf.get_rect(), border_radius=12)
        surface.blit(court_surf, ground_rect)

        # 2. Draw each box
        for box_id, box in self.boxes.items():
            r = box.rect

            # Box background fill
            if box.owner == "Player 1":
                box_bg = (59, 130, 246, 60) # P1 House (Peacock blue tint)
            elif box.owner == "Player 2" or box.owner == "AI":
                box_bg = (239, 68, 68, 60)  # P2 / AI House (Crimson red tint)
            elif box_id == stone_box_id:
                box_bg = (234, 179, 8, 75)   # Target box containing stone (Amber gold highlight)
            elif box_id == target_box_id:
                box_bg = (250, 204, 21, 45)  # Current target aiming highlight
            elif box.box_type == 'safe_haven':
                box_bg = (34, 197, 94, 40)   # Malai safe haven (Cool green tint)
            else:
                box_bg = (255, 255, 255, 18)

            fill_surf = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            if box.box_type == 'safe_haven':
                pygame.draw.ellipse(fill_surf, box_bg, fill_surf.get_rect())
            else:
                pygame.draw.rect(fill_surf, box_bg, fill_surf.get_rect(), border_radius=4)
            surface.blit(fill_surf, r.topleft)

            # Draw Authentic Double Chalk Kolam Borders
            chalk_color = COLORS["kolam_white"]
            shadow_color = (80, 50, 30, 160)

            if box.box_type == 'safe_haven':
                # Safe haven curved arch
                pygame.draw.arc(surface, shadow_color, r.inflate(2, 2), 0, math.pi, 5)
                pygame.draw.arc(surface, chalk_color, r, 0, math.pi, 4)
                # Bottom flat baseline
                pygame.draw.line(surface, chalk_color, (r.left, r.bottom), (r.right, r.bottom), 4)
            else:
                # Rectangular boxes
                pygame.draw.rect(surface, (100, 60, 30), r.inflate(2, 2), 2, border_radius=4)
                pygame.draw.rect(surface, chalk_color, r, 3, border_radius=4)

            # Draw traditional corner Kolam dots (Pulli)
            dot_color = (255, 248, 220)
            if box.box_type != 'safe_haven':
                for corner in [(r.left + 8, r.top + 8), (r.right - 8, r.top + 8),
                               (r.left + 8, r.bottom - 8), (r.right - 8, r.bottom - 8)]:
                    pygame.draw.circle(surface, dot_color, corner, 2)

            # Box Label & Tamil Numeral
            if font_large:
                # English digit & Tamil digit
                txt_eng = font_large.render(box.label, True, COLORS["text_light"])
                txt_shadow = font_large.render(box.label, True, (40, 20, 10))
                txt_rect = txt_eng.get_rect(center=(box.center[0], box.center[1] - 8))
                surface.blit(txt_shadow, txt_rect.move(1, 1))
                surface.blit(txt_eng, txt_rect)

                if font_small:
                    # Tamil numeral subscript
                    tamil_label = box.tamil_numeral
                    if box.owner:
                        tamil_label += f" ({box.owner} VEEDU)"
                    txt_tam = font_small.render(tamil_label, True, COLORS["sun_yellow"])
                    tam_rect = txt_tam.get_rect(center=(box.center[0], box.center[1] + 16))
                    surface.blit(txt_tam, tam_rect)

        # Draw "START / HOME" stand line at the bottom
        home_rect = pygame.Rect(self.center_x - self.double_w, self.start_y + 12, self.double_w * 2, 45)
        pygame.draw.rect(surface, (255, 255, 255, 25), home_rect, border_radius=8)
        pygame.draw.rect(surface, COLORS["kolam_white"], home_rect, 2, border_radius=8)
        if font_small:
            home_txt = font_small.render("START / HOME LINE (தொடக்கக் கோடு)", True, COLORS["sand_stone"])
            surface.blit(home_txt, home_txt.get_rect(center=home_rect.center))
