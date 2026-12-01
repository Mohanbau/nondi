"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Score Calculation & Progression Module (scoring.py)
Tracks points, rounds, fouls, streaks, house ownership (Veedu), and stats.
"""

from config import SCORING

class PlayerScore:
    """Stores detailed scoring metrics for a single player."""
    def __init__(self, name="Player 1"):
        self.name = name
        self.total_score = 0
        self.current_round = 1      # 1 to 8
        self.fouls_this_turn = 0
        self.total_fouls = 0
        self.clean_tosses = 0
        self.bullseye_tosses = 0
        self.successful_hops = 0
        self.straddles_completed = 0
        self.stones_retrieved = 0
        self.rounds_won = 0
        self.houses_owned = []      # Box IDs claimed as Veedu (House)
        self.history = []           # Log of point events

    def add_score(self, points, reason=""):
        self.total_score = max(0, self.total_score + points)
        self.history.append({"points": points, "reason": reason, "total": self.total_score})

    def record_foul(self, foul_type):
        self.fouls_this_turn += 1
        self.total_fouls += 1
        points = SCORING.get(f"foul_{foul_type}", -20)
        self.add_score(points, f"Foul: {foul_type}")
        return self.fouls_this_turn >= SCORING["max_fouls_per_turn"]

    def reset_turn_fouls(self):
        self.fouls_this_turn = 0


class ScoreManager:
    """Manages full game score progression, turns, and round tracking."""
    def __init__(self, mode="single_player", ai_difficulty="Medium"):
        self.mode = mode # "single_player" or "two_player"
        self.player1 = PlayerScore("Player 1")
        self.player2 = PlayerScore("AI Opponent" if mode == "single_player" else "Player 2")
        self.current_player_idx = 0 # 0 for P1, 1 for P2/AI
        self.total_rounds = 8
        self.is_game_over = False
        self.winner = None

    @property
    def current_player(self):
        return self.player1 if self.current_player_idx == 0 else self.player2

    @property
    def other_player(self):
        return self.player2 if self.current_player_idx == 0 else self.player1

    def switch_turn(self):
        """Switches turn to the opponent and resets turn fouls."""
        self.current_player.reset_turn_fouls()
        self.current_player_idx = 1 - self.current_player_idx
        self.current_player.reset_turn_fouls()
        return self.current_player

    def add_points(self, points, reason=""):
        self.current_player.add_score(points, reason)

    def record_foul(self, foul_type):
        """Records foul and checks if turn is forfeit (3 fouls)."""
        turn_lost = self.current_player.record_foul(foul_type)
        return turn_lost

    def complete_current_round(self):
        """Marks current round finished for active player and advances round."""
        p = self.current_player
        p.rounds_won += 1
        p.add_score(SCORING["round_completion_bonus"], f"Completed Round {p.current_round} Bonus")
        
        # Advance target box
        if p.current_round < self.total_rounds:
            p.current_round += 1
        else:
            # Reached end of 8 rounds!
            self.check_game_over()

    def claim_house(self, player_id, box_id):
        """Allows claiming a box as private house (Veedu)."""
        p = self.player1 if player_id == "Player 1" else self.player2
        if box_id not in p.houses_owned:
            p.houses_owned.append(box_id)
            p.add_score(SCORING["house_capture_bonus"], f"Claimed Box {box_id} as House (வீடு)")

    def check_game_over(self):
        """Determines if the game has concluded and crowns the winner."""
        # Game ends when both players have completed 8 rounds or one player has won decisively
        if self.mode == "single_player":
            if self.player1.current_round >= self.total_rounds and self.player2.current_round >= self.total_rounds:
                self.is_game_over = True
        else:
            if self.player1.current_round >= self.total_rounds and self.player2.current_round >= self.total_rounds:
                self.is_game_over = True

        if self.is_game_over:
            if self.player1.total_score > self.player2.total_score:
                self.winner = self.player1.name
            elif self.player2.total_score > self.player1.total_score:
                self.winner = self.player2.name
            else:
                self.winner = "Draw (சமம்)"
        return self.is_game_over

    def get_leaderboard_data(self):
        """Returns structured comparison for scoreboard screens."""
        return {
            "p1_name": self.player1.name,
            "p1_score": self.player1.total_score,
            "p1_round": self.player1.current_round,
            "p1_fouls": self.player1.total_fouls,
            "p1_houses": len(self.player1.houses_owned),
            "p2_name": self.player2.name,
            "p2_score": self.player2.total_score,
            "p2_round": self.player2.current_round,
            "p2_fouls": self.player2.total_fouls,
            "p2_houses": len(self.player2.houses_owned),
            "current_turn": self.current_player.name,
            "is_game_over": self.is_game_over,
            "winner": self.winner
        }
