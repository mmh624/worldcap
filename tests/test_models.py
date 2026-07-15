import unittest

from models.champion import get_champion_prediction, run_monte_carlo
from models.group_stage import get_group_qualifiers, simulate_all_groups
from models.knockout import build_bracket_r32, simulate_full_knockout
from models.team_rating import compute_overall_scores, get_match_factor_contributions
from utils.data_loader import load_teams


class WorldCupModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.teams = load_teams()
        cls.scored = compute_overall_scores(cls.teams)
        cls.groups = simulate_all_groups(cls.scored)
        cls.top2, cls.thirds = get_group_qualifiers(cls.groups)
        cls.bracket = build_bracket_r32(cls.top2, cls.thirds, cls.scored)

    def test_official_team_snapshot_is_complete(self):
        self.assertEqual(len(self.teams), 48)
        self.assertTrue((self.teams.groupby("group").size() == 4).all())
        ids = set(self.teams["id"])
        self.assertTrue({"CZE", "BIH", "SWE", "COD"}.issubset(ids))
        self.assertTrue({"DEN", "ITA", "UKR", "JAM"}.isdisjoint(ids))
        self.assertFalse(self.teams["fifa_points"].isna().any())

    def test_round_of_32_uses_every_qualifier_once(self):
        participants = [team for match in self.bracket for team in match]
        self.assertEqual(len(self.bracket), 16)
        self.assertEqual(len({team["id"] for team in participants}), 32)
        self.assertEqual(sum(team["pos"] == 3 for team in participants), 8)
        self.assertFalse(any(a["pos"] == b["pos"] == 3 for a, b in self.bracket))

    def test_third_place_slots_follow_fifa_group_constraints(self):
        allowed = {
            "A": set("CEFHI"), "B": set("EFGIJ"),
            "D": set("BEFIJ"), "E": set("ABCDF"),
            "G": set("AEHIJ"), "I": set("CDFGH"),
            "K": set("DEIJL"), "L": set("EHIJK"),
        }
        for team_a, team_b in self.bracket:
            if team_b["pos"] == 3:
                self.assertEqual(team_a["pos"], 1)
                self.assertIn(team_b["group"], allowed[team_a["group"]])

    def test_knockout_round_sizes_are_complete(self):
        knockout = simulate_full_knockout(self.bracket, self.scored)
        self.assertEqual(
            [len(knockout[key]) for key in ("r32", "r16", "qf", "sf", "final")],
            [16, 8, 4, 2, 1],
        )
        self.assertIn("id", knockout["champion"])

    def test_monte_carlo_is_reproducible(self):
        first = run_monte_carlo(self.scored, n_sims=50, seed=7)
        second = run_monte_carlo(self.scored, n_sims=50, seed=7)
        self.assertEqual(first["champion_counts"], second["champion_counts"])
        self.assertAlmostEqual(first["probs_df"]["champion_prob"].sum(), 100.0, places=6)

    def test_champion_identity_matches_probability_leader(self):
        results = run_monte_carlo(self.scored, n_sims=50, seed=11)
        prediction = get_champion_prediction(self.scored, results)
        leader = results["probs_df"].iloc[0]
        self.assertEqual(prediction["champion_id"], leader["id"])
        self.assertEqual(prediction["champion_name"], leader["name"])
        self.assertEqual(prediction["n_sims"], 50)

    def test_factor_contributions_reconcile_to_score_difference(self):
        team_a = self.scored.iloc[0].to_dict()
        team_b = self.scored.iloc[1].to_dict()
        contributions = get_match_factor_contributions(team_a, team_b)
        contribution_sum = sum(item["weighted_advantage"] for item in contributions)
        score_difference = team_a["overall_score"] - team_b["overall_score"]
        self.assertAlmostEqual(contribution_sum, score_difference, places=1)


if __name__ == "__main__":
    unittest.main()
