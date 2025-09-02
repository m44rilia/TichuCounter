import random

# Κλάση ομάδας η οποία αναπαριστά μια ομάδα με όνομα, νίκες, ήττες, πόντους και θέση κατάταξης.
class Team:
    def __init__(self, name):
        self.name = name
        self.wins = 0
        self.losses = 0
        self.total_points = 0
        self.rank = None

    # Ενημέρωση στατιστικών ομάδας μετά από έναν αγώνα.
    def record_match(self, won: bool, points: int):
        if won:  # won = True αν κέρδισε.
            self.wins += 1
        else:
            self.losses += 1
        self.total_points += points  # points = πόντοι που πήρε στον αγώνα.

# Κλάση αγώνα ανάμεσα σε δύο ομάδες, κρατάει σκορ και επιστρέφει τον νικητή και τον ηττημένο.
class Match:
    def __init__(self, team1, team2):
        self.team1 = team1
        self.team2 = team2
        self.score1 = None
        self.score2 = None
    
    # Αποθήκευση σκορ για τον αγώνα.
    def set_scores(self, score1, score2):
        self.score1 = score1
        self.score2 = score2

    def get_winner_loser(self):
        if self.score1 > self.score2:
            return self.team1, self.team2, self.score1, self.score2
        else:
            return self.team2, self.team1, self.score2, self.score1

class Tournament:
    def __init__(self, team_names):
        self.teams = [Team(name) for name in team_names]
        self.rounds = []  # Κάθε γύρος είναι λίστα ομάδων που προχωρούν.
        self.matches = []
        self.current_matches = []
        self.next_round_teams = []
        self.finished = False

        # Ξεκινάμε με όλες τις ομάδες στον πρώτο γύρο.
        self.rounds.append(self.teams[:])
        self.generate_matches()

    def generate_matches(self):
        if not self.rounds or len(self.rounds[-1]) == 1:
            # Το τουρνουά τελείωσε και έχουμε νικητή.
            self.finished = True
            self.current_matches = []
            return

        current_round_teams = self.rounds[-1]
        random.shuffle(current_round_teams)
        self.current_matches = []

        for i in range(0, len(current_round_teams), 2):
            match = Match(current_round_teams[i], current_round_teams[i+1])
            self.current_matches.append(match)

        self.next_round_teams = []

    def has_next_match(self):
        return len(self.current_matches) > 0

    def get_next_match(self):
        if self.current_matches:
            return self.current_matches[0]
        return None

    def submit_match_result(self, score1, score2):
        if not self.current_matches:
            return

        match = self.current_matches.pop(0)
        match.set_scores(score1, score2)
        winner, loser, w_score, l_score = match.get_winner_loser()
        winner.record_match(True, w_score)
        loser.record_match(False, l_score)
        self.matches.append(match)

        self.next_round_teams.append(winner)

        if not self.current_matches:
            # Ολοκληρώθηκε ο γύρος και προχωράμε στον επόμενο.
            self.rounds.append(self.next_round_teams)
            self.generate_matches()

    def is_finished(self):
        return self.finished

    def get_leaderboard(self):
        # Κατατάσσουμε τις ομάδες με βάση τις νίκες και το συνολικό σκορ.
        ranked = sorted(self.teams, key=lambda t: (-t.wins, -t.total_points))
        for i, team in enumerate(ranked, start=1):
            team.rank = i
        return ranked