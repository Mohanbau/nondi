"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Single-Leg Hop Validation Module (hop_validation.py)
Validates all traditional Tamil Nondi footwork, balance, and boundary rules.
"""

from config import SCORING, HOP_RULES

class HopValidator:
    """Enforces traditional single-leg hopping, straddle split, and foul logic."""
    def __init__(self, grid):
        self.grid = grid

    def get_forward_sequence(self, stone_box_id):
        """
        Returns the expected sequence of cell visits going up to Box 8 (Malai).
        Each entry is a list of box IDs to land on:
        e.g., [ [1], [2], [3, 4], [5], [6, 7], [8] ]
        If a box contains the stone, that box is avoided or skipped.
        """
        seq = []
        # Box 1
        if stone_box_id != 1:
            seq.append([1])

        # Box 2
        if stone_box_id != 2:
            seq.append([2])

        # Double 3 & 4
        if stone_box_id == 3:
            seq.append([4])    # Must hop on one leg into 4 only
        elif stone_box_id == 4:
            seq.append([3])    # Must hop on one leg into 3 only
        else:
            seq.append([3, 4]) # Straddle landing on both

        # Box 5
        if stone_box_id != 5:
            seq.append([5])

        # Double 6 & 7
        if stone_box_id == 6:
            seq.append([7])
        elif stone_box_id == 7:
            seq.append([6])
        else:
            seq.append([6, 7])

        # Box 8: Safe haven / Malai
        seq.append([8])
        return seq

    def get_return_sequence(self, stone_box_id):
        """
        Returns the sequence of steps returning from Box 8 down to Home (0).
        """
        forward = self.get_forward_sequence(stone_box_id)
        # Reverse excluding the peak [8], then append [0] for Home
        rev = forward[:-1][::-1]
        rev.append([0]) # 0 represents Home line
        return rev

    def validate_hop(self, target_step_boxes, stone_box_id, is_single_leg, current_leg, has_picked_stone):
        """
        Validates whether landing on `target_step_boxes` adheres to single-leg rules.
        target_step_boxes: list of box IDs being landed on (e.g. [1], [3, 4], or [8]).
        Returns (is_valid: bool, points: int, foul_reason: str or None, message: str)
        """
        # Case 1: Landed on stone box
        if stone_box_id in target_step_boxes and not has_picked_stone:
            return (
                False,
                SCORING["foul_stone_box_step"],
                "stepped_on_stone_box",
                f"FOUL! You stepped directly into Box {stone_box_id} containing the stone!"
            )

        # Case 2: Landing in Box 8 (Malai - Safe Haven)
        if target_step_boxes == [8]:
            return (
                True,
                SCORING["hop_success"] + 10,
                None,
                "Landed safely at Malai (மலை - Safe Haven)! Both feet allowed to rest."
            )

        # Case 3: Double straddle boxes [3, 4] or [6, 7]
        if len(target_step_boxes) == 2:
            # Must be an authentic double pair
            if sorted(target_step_boxes) in [[3, 4], [6, 7]]:
                if is_single_leg:
                    # Player tried to hop on single leg across double pair without reason
                    pass
                return (
                    True,
                    SCORING["straddle_success"],
                    None,
                    f"Clean two-footed straddle landing on Boxes {target_step_boxes[0]} & {target_step_boxes[1]}!"
                )

        # Case 4: Single box [1], [2], [5], or single side of double pair [3], [4], [6], [7]
        if len(target_step_boxes) == 1:
            box_id = target_step_boxes[0]
            if box_id == 0:
                # Reached home line
                return (
                    True,
                    SCORING["round_completion_bonus"],
                    None,
                    "Round completed! Crossed home line successfully!"
                )

            if not is_single_leg:
                # Two feet in a single box is a major foul
                return (
                    False,
                    SCORING["foul_balance_loss"],
                    "two_feet_single_box",
                    f"FOUL! Landed two feet inside single Box {box_id}! Single-leg required (நொண்டி)."
                )

            return (
                True,
                SCORING["hop_success"],
                None,
                f"Successful single-leg hop on {current_leg.upper()} leg into Box {box_id}!"
            )

        return (False, -10, "unknown_step", "Invalid hop configuration.")
