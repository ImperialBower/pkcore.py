"""Tests for the analysis types: exports, EV, equity, and the solver's strategy."""

import pytest

import pkcore
from pkcore import (
    BetSize,
    BetSizings,
    Board,
    Cards,
    Combos,
    Dealer,
    EquityRequest,
    Ev,
    ForcedBets,
    Player,
    Pluribus,
    PokerSession,
    PotOdds,
    RangeEquity,
    RiverSolver,
    Solver,
    SolverConfig,
    TableNoCell,
    Two,
    Versus,
    WinLoseDraw,
)


def test_every_native_name_is_exported():
    # A class added in Rust but not in __init__.py cannot be imported.
    native = {n for n in dir(pkcore._pkcore) if not n.startswith("_")}
    assert native - set(pkcore.__all__) == set()
    assert all(hasattr(pkcore, name) for name in pkcore.__all__)


class TestEv:
    def test_wins_and_losses(self):
        ev = Ev(WinLoseDraw(7, 3), PotOdds(200, 100))
        assert ev.is_positive()
        assert ev.as_chips() == 110.0

    def test_a_draw_pays_half(self):
        # pkcore 0.26.1: a draw used to count as zero.
        ev = Ev(WinLoseDraw(0, 0, 1), PotOdds(300, 100))
        assert ev.numerator() == 100
        assert ev.is_positive()


class TestPreflopOdds:
    def test_suit_twins_have_the_same_odds(self):
        # pkcore 0.28.1: the chart said that As 9s loses to Ah 5s.
        versus = Versus(Two.parse("As 9s"), Combos.parse("A5o"))
        rows = [str(row) for row in versus.hups_at_deal()]
        twins = [row for row in rows if "5♠" in row]
        assert len(twins) == 3
        assert all("61.00% (1044491)" in row for row in twins)

    def test_combined_odds(self):
        versus = Versus(Two.parse("As 9s"), Combos.parse("A5o"))
        odds = Versus.combined_odds_at_deal(versus.hups_at_deal())
        assert (odds.wins, odds.losses, odds.draws) == (9462375, 3653985, 2294376)


class TestTurnOdds:
    # pkcore 0.26.1: these used to return flop odds. Six pairs of aces, 44
    # rivers each, and two kings left to save the hero.
    BOARD = "2c 7d 9h Qc"

    def test_versus(self):
        versus = Versus.with_board(
            Two.parse("Ks Kh"), Combos.parse("AA"), Board.parse(self.BOARD)
        )
        odds = versus.combined_odds_at_turn()
        assert (odds.total(), odds.wins) == (6 * 44, 6 * 2)

    def test_range_equity(self):
        odds = RangeEquity(
            Combos.parse("KK"), Combos.parse("AA"), Board.parse(self.BOARD)
        ).combined_odds()
        assert (odds.total(), odds.wins) == (6 * 6 * 44, 6 * 6 * 2)


def test_dealer_leaves_out_a_player_with_no_chips():
    # pkcore 0.26.2: a broke player used to get cards.
    dealer = Dealer(ForcedBets(50, 100), 3)
    for name, chips in (("A", 1000), ("Broke", 0), ("C", 1000)):
        dealer.seat_player(Player(name, chips))
    dealer.start_hand()
    # Seat 1 would be the small blind. Seat 2 posts it, and seat 0 the big one.
    assert [dealer.chips_at(seat) for seat in range(3)] == [900, 0, 950]
    assert all(entry.seat() != 1 for entry in dealer.event_log().entries())


def river(hero="AA,QQ", villain="KK", **settings):
    # The hero has the nuts or nothing; the villain can only beat a bluff.
    return SolverConfig(
        Combos.parse(hero), Combos.parse(villain),
        Board.parse("2h 3d 4c 9s 9h"), 200, 200, **settings,
    )


@pytest.fixture(scope="module")
def result():
    sizings = BetSizings.uniform([BetSize.pot()])
    return Solver(river(bet_sizings=sizings, max_iterations=500)).solve()


class TestStrategy:
    def test_root_is_the_hero(self, result):
        root = result.root()
        assert (root.player, root.pot) == ("hero", 200)
        assert root.actions == ["Check", "Bet 1× pot"]
        assert len(root.hands()) == 12

    def test_frequencies_match_the_actions(self, result):
        root = result.root()
        for hand in root.hands():
            frequencies = root.strategy(hand)
            assert len(frequencies) == len(root.actions)
            assert sum(frequencies.to_list()) == pytest.approx(1.0)

    def test_villain_calls_a_pot_bet_half_the_time(self, result):
        # The known answer: a pot-size bet must be called half of the time.
        facing = result.root().child(1)
        assert (facing.player, facing.pot) == ("villain", 400)
        assert facing.actions == ["Fold", "Call"]
        calls = [facing.strategy(h).get(1) for h in facing.hands()]
        assert sum(calls) / len(calls) == pytest.approx(0.5, abs=0.05)

    def test_villain_folds_a_hand_that_cannot_win(self):
        # Quad nines beat every queen, so queens never call.
        config = river(hero="99", villain="QQ")
        facing = Solver(config).solve().root().child(1)
        assert all(facing.strategy(h).get(0) > 0.9 for h in facing.hands())

    def test_card_order_does_not_matter(self, result):
        root = result.root()
        one, two = (root.strategy(Two.parse(s)) for s in ("As Ah", "Ah As"))
        assert one.to_list() == two.to_list()

    def test_a_hand_that_is_not_possible_has_no_strategy(self):
        root = Solver(river(hero="99", max_iterations=1)).solve().root()
        assert [str(h) for h in root.hands()] == ["9♦ 9♣"]
        assert root.strategy(Two.parse("9s 9d")) is None  # on the board
        assert root.strategy(Two.parse("As Ah")) is None  # not in the range

    def test_the_hand_ends(self, result):
        facing = result.root().child(1)
        assert facing.child(0) is None
        assert facing.child(1) is None
        with pytest.raises(IndexError):
            facing.child(2)


class TestBetSizings:
    @staticmethod
    def actions(**settings):
        return Solver(river(max_iterations=1, **settings)).solve().root().actions

    def test_default(self):
        assert self.actions() == ["Check", "Bet 1/2 pot", "Bet 1× pot"]

    def test_river_sizes_are_used(self):
        third = [BetSize.third_pot()]
        sizings = BetSizings.new([BetSize.pot()], [BetSize.pot()], third)
        assert self.actions(bet_sizings=sizings) == ["Check", "Bet 1/3 pot"]

    def test_all_in(self):
        sizings = BetSizings.uniform([BetSize.half_pot()], all_in=True)
        assert self.actions(bet_sizings=sizings) == ["Check", "Bet 1/2 pot", "All-in"]


class TestRaises:
    @staticmethod
    def facing_a_bet(solver=Solver, stack=10_000, **settings):
        config = SolverConfig(
            Combos.parse("AA,QQ"), Combos.parse("KK"),
            Board.parse("2h 3d 4c 9s 9h"), stack, 200, max_iterations=1,
            bet_sizings=BetSizings.uniform([BetSize.pot()], **settings),
        )
        return solver(config).solve().root().child(1)

    @pytest.mark.parametrize("settings", [{}, {"max_raises": 1}, {"max_raises": 0}])
    def test_no_raises(self, settings):
        assert self.facing_a_bet(**settings).actions == ["Fold", "Call"]

    @pytest.mark.parametrize("solver", [Solver, RiverSolver])
    def test_one_raise(self, solver):
        facing = self.facing_a_bet(solver, max_raises=2)
        assert facing.actions == ["Fold", "Call", "Raise 1× pot"]
        # The villain calls 200 and raises by the pot after that, 600.
        raised = facing.child(2)
        assert (raised.player, raised.pot) == ("hero", 200 + 200 + 800)
        assert raised.actions == ["Fold", "Call"]

    def test_two_raises(self):
        raised = self.facing_a_bet(max_raises=3).child(2)
        assert raised.actions == ["Fold", "Call", "Raise 1× pot"]

    def test_no_raise_without_chips(self):
        assert self.facing_a_bet(stack=200, max_raises=3).actions == ["Fold", "Call"]

    def test_all_in_raise(self):
        facing = self.facing_a_bet(max_raises=2, all_in=True)
        assert facing.actions == ["Fold", "Call", "Raise 1× pot", "All-in"]

    def test_new_takes_max_raises(self):
        pot = [BetSize.pot()]
        config = SolverConfig(
            Combos.parse("AA"), Combos.parse("KK"),
            Board.parse("2h 3d 4c 9s 9h"), 10_000, 200, max_iterations=1,
            bet_sizings=BetSizings.new(pot, pot, pot, max_raises=2),
        )
        facing = Solver(config).solve().root().child(1)
        assert facing.actions[-1] == "Raise 1× pot"


class TestRiverSolver:
    def test_known_answer(self):
        # The same answer as Solver: call a pot-size bet half of the time.
        sizings = BetSizings.uniform([BetSize.pot()])
        config = river(bet_sizings=sizings, target_exploitability=0.01)
        result = RiverSolver(config).solve()
        assert result.exploitability <= 0.01
        facing = result.root().child(1)
        calls = [facing.strategy(h).get(1) for h in facing.hands()]
        assert sum(calls) / len(calls) == pytest.approx(0.5, abs=0.05)

    def test_same_tree_and_hands_as_solver(self):
        config = river(
            hero="99+,AKs", villain="TT+,AQ", max_iterations=2,
            bet_sizings=BetSizings.uniform([BetSize.half_pot()], max_raises=3),
        )

        def walk(node):
            hands = [str(hand) for hand in node.hands()]
            assert all(len(node.strategy(h)) == len(node.actions) for h in node.hands())
            children = [node.child(i) for i in range(len(node.actions))]
            below = [walk(child) for child in children if child]
            return node.player, node.pot, node.actions, hands, below

        fast, slow = (s(config).solve().root() for s in (RiverSolver, Solver))
        assert walk(fast) == walk(slow)

    def test_iterate(self):
        solver = RiverSolver(river())
        before = solver.exploitability()
        for _ in range(50):
            solver.iterate()
        assert solver.iteration() == 50
        assert solver.exploitability() < before
        assert repr(solver) == "RiverSolver(iteration=50)"

    def test_zero_target_runs_to_max_iterations(self):
        config = river(max_iterations=60, target_exploitability=0.0)
        assert RiverSolver(config).solve().iterations == 60

    @pytest.mark.parametrize("hero, villain, board", [
        ("AA", "KK", "2h 3d 4c 9s"),        # no river
        ("99", "99", "2h 3d 4c 9s 9h"),     # both need the last two nines
    ])
    def test_a_spot_that_cannot_be_played_raises(self, hero, villain, board):
        config = SolverConfig(
            Combos.parse(hero), Combos.parse(villain), Board.parse(board), 200, 200
        )
        with pytest.raises(ValueError, match="bad range"):
            RiverSolver(config)


class TestEquity:
    def test_known_hands_are_exact(self):
        players = [Two.parse(s) for s in ("As Ah", "Ks Kh", "Qs Qh")]
        report = EquityRequest(players, board=Board.parse("2c 7d 9h")).compute()
        assert report.method == "Exact"
        assert report.samples == 43 * 42 // 2
        assert sum(p.equity for p in report.players) == pytest.approx(1.0)
        assert report.players[0].equity > 0.8

    def test_dead_cards_leave_the_deck(self):
        players = [Two.parse("As Ah"), Two.parse("Ks Kh")]
        board = Board.parse("2c 7d 9h 3s")
        live = EquityRequest(players, board=board).compute()
        dead = EquityRequest(players, board=board, dead=Cards.parse("Kd Kc")).compute()
        assert (live.samples, live.players[1].wins) == (44, 2)
        assert (dead.samples, dead.players[1].wins) == (42, 0)

    def test_a_seed_repeats_the_estimate(self):
        def run():
            players = [Two.parse("As Ah"), Combos.parse("QQ+"), None]
            report = EquityRequest(players, max_samples=500, seed=7).compute()
            assert report.method == "MonteCarlo"
            return [p.equity for p in report.players]

        first = run()
        assert first == run()
        assert sum(first) == pytest.approx(1.0)

    @pytest.mark.parametrize(
        "hands", [["As Ah"], ["As Ah", "As Kh"]], ids=["one player", "card used twice"]
    )
    def test_a_deal_that_cannot_happen_raises(self, hands):
        with pytest.raises(ValueError):
            EquityRequest([Two.parse(h) for h in hands]).compute()

    def test_a_player_of_the_wrong_type_raises(self):
        with pytest.raises(TypeError):
            EquityRequest([Two.parse("As Ah"), "KK"])


class TestRanges:
    # pkcore 0.28.4: most of these used to parse, but gave no hands.
    @pytest.mark.parametrize("text, same_as", [
        ("42", "42s, 42o"),
        ("43+", "43, 54, 65, 76, 87, 98, T9, JT, QJ, KQ, AK"),
        ("K2s+", "K2s, K3s, K4s, K5s, K6s, K7s, K8s, K9s, KTs, KJs, KQs"),
        ("QJ+", "QJ, KQ, AK"),
        ("K9s-K6s", "K9s, K8s, K7s, K6s"),
        ("97s-64s", "97s, 86s, 75s, 64s"),
    ])
    def test_gives_the_right_hands(self, text, same_as):
        def hands(s):
            return {str(two) for two in Combos.parse(s).explode().to_list()}

        assert hands(text) == hands(same_as) != set()

    def test_ends_that_do_not_match_raise(self):
        with pytest.raises(ValueError):
            Combos.parse("AKs-QJo")


def test_sampled_odds_with_two_ranges():
    # pkcore 0.28.4: the tie used to be 0.48. Of the 42 deals with no card used
    # twice, 6 are aces against aces, and nearly all of those tie.
    players = [Combos.parse("AA,QQ"), Combos.parse("AA")]
    report = EquityRequest(players, seed=1).compute()
    assert report.method == "MonteCarlo"
    assert report.players[0].tie == pytest.approx(6 / 42, abs=0.02)


def test_ready_during_a_hand_raises():
    # pkcore 0.28.4: a folded player could come back into the hand.
    dealer = Dealer(ForcedBets(50, 100), 3)
    for name in "ABC":
        dealer.seat_player(Player(name, 1000))
    dealer.start_hand()
    folded = dealer.next_to_act()
    dealer.fold(folded)
    with pytest.raises(ValueError):
        dealer.ready(folded)


def test_ante_takes_the_last_chip_of_a_blind():
    # pkcore 0.28.4: start_hand() used to raise "Insufficient chips".
    table = TableNoCell.heads_up(ForcedBets(50, 100, 25), (25, 1000), ("A", "B"))
    session = PokerSession(table)
    session.start_hand()
    assert session.is_hand_in_progress()


def test_damaged_pluribus_line_raises():
    # pkcore 0.28.4: this used to give an event with blank cards.
    with pytest.raises(ValueError):
        Pluribus.parse("STATE:0:junk:xx|yy:1|2:a|b")


def test_next_occupied_seat_after_zero_steps():
    # pkcore 0.28.4: this used to panic.
    table = TableNoCell.heads_up(ForcedBets(50, 100), (1000, 1000), ("A", "B"))
    assert table.next_occupied_seat_after(0, 0) == 0
