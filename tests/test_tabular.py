"""Tests for the sampling solvers of the toy games, Kuhn and Leduc."""

import pytest

from pkcore import KuhnCard, KuhnGame, KuhnHistory, KuhnInfoSet, LeducGame, TabularSolver

MAKERS = [
    TabularSolver.chance_sampling,
    TabularSolver.public_chance_sampling,
    TabularSolver.outcome_sampling,
]


@pytest.mark.parametrize("make", MAKERS)
class TestEverySolver:
    def test_gets_close_to_the_known_answer(self, make):
        solver = make(KuhnGame(), seed=7)
        before = solver.exploitability()
        solver.run(50_000)
        assert solver.iteration == 50_000
        assert solver.exploitability() < 0.02 < before

    def test_gets_better_at_leduc(self, make):
        solver = make(LeducGame(), seed=7)
        before = solver.exploitability()
        # About equal work: outcome sampling sees far less of the game each time.
        point = solver.at_states([300_000])[0]
        assert point.exploitability < before / 2

    def test_the_seed_gives_the_same_answer(self, make):
        def solve(seed):
            # Not Kuhn: with no public card, one solver has nothing to draw.
            solver = make(LeducGame(), seed=seed)
            solver.run(20)
            return solver.strategy()

        assert solve(1) == solve(1) != solve(2)

    def test_two_runs_equal_one_long_run(self, make):
        one, two = make(LeducGame(), seed=3), make(LeducGame(), seed=3)
        one.run(30)
        two.run(10)
        two.run(20)
        assert one.strategy() == two.strategy()


class TestStrategy:
    def test_kuhn_rows(self):
        rows = TabularSolver.chance_sampling(KuhnGame(), seed=1).strategy()
        assert len(rows) == 12
        assert sorted(rows["J[]"]) == ["Bet", "Check"]

    def test_kuhn_keys_match_the_info_set_class(self):
        rows = TabularSolver.chance_sampling(KuhnGame(), seed=1).strategy()
        assert str(KuhnInfoSet(KuhnCard.JACK, KuhnHistory())) in rows

    def test_leduc_rows(self):
        solver = TabularSolver.public_chance_sampling(LeducGame(), seed=1)
        solver.run(20)
        rows = solver.strategy()
        assert len(rows) == 288
        assert list(rows["K [Check, Bet]"]) == ["Fold", "Call", "Raise"]
        assert all(sum(row.values()) == pytest.approx(1.0) for row in rows.values())

    def test_a_king_never_folds_to_a_bet(self):
        solver = TabularSolver.public_chance_sampling(KuhnGame(), seed=1)
        solver.run(20_000)
        assert solver.strategy()["K[Bet]"]["Call"] > 0.99


class TestCost:
    def test_by_iterations(self):
        solver = TabularSolver.chance_sampling(KuhnGame(), seed=1)
        points = solver.at_iterations([10, 100])
        assert [point.iterations for point in points] == [10, 100]
        assert points[1].exploitability == solver.exploitability()
        assert points[1].states_visited == solver.states_visited

    def test_by_states(self):
        points = TabularSolver.outcome_sampling(LeducGame(), 1).at_states([1000, 5000])
        assert points[0].states_visited >= 1000
        assert points[1].states_visited >= 5000

    def test_public_chance_sampling_sees_many_hands_at_once(self):
        solver = TabularSolver.public_chance_sampling(LeducGame(), seed=1)
        point = solver.at_public_states([1000])[0]
        assert point.states_visited > point.public_states_visited >= 1000

    def test_a_checkpoint_in_the_past_raises(self):
        solver = TabularSolver.chance_sampling(KuhnGame(), seed=1)
        solver.run(10)
        with pytest.raises(ValueError):
            solver.at_iterations([5])


class TestArguments:
    @pytest.mark.parametrize("exploration", [0.0, -0.1, 1.1, float("nan")])
    def test_bad_exploration_raises(self, exploration):
        with pytest.raises(ValueError):
            TabularSolver.outcome_sampling(KuhnGame(), 1, exploration=exploration)

    def test_a_game_of_the_wrong_type_raises(self):
        with pytest.raises(TypeError):
            TabularSolver.chance_sampling("kuhn", 1)

    def test_leduc_rules(self):
        game = LeducGame(small_bet=1, big_bet=2)
        assert (game.ante, game.small_bet, game.big_bet) == (1, 1, 2)
        assert game.max_bets_per_round == 2
        with pytest.raises(ValueError):
            LeducGame(small_bet=0)
