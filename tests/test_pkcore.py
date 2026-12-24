"""Tests for the pkcore.py Python bindings."""

import pytest
from pkcore import (
    Bard,
    Board,
    Card,
    Cards,
    Dealer,
    Deck,
    ForcedBets,
    Game,
    HandRankClass,
    HoleCards,
    IndexCardMap,
    Outs,
    Player,
    PlayerState,
    Pluribus,
    PluribusEvent,
    Rank,
    SeatEquity,
    Seatbit,
    SevenFiveBCM,
    Stack,
    Suit,
    TableAction,
    TableLog,
    Two,
    PotWin,
    Winnings,
    distinct_2_card_hands,
    distinct_5_card_hands,
    unique_2_card_hands,
    unique_5_card_hands,
)


# ============================================================
# Rank
# ============================================================

class TestRank:
    def test_ace_value(self):
        assert Rank.ACE.value() == 14

    def test_king_value(self):
        assert Rank.KING.value() == 13

    def test_deuce_value(self):
        assert Rank.DEUCE.value() == 2

    def test_blank_value(self):
        assert Rank.BLANK.value() == 0

    def test_str(self):
        assert str(Rank.ACE) == "A"
        assert str(Rank.KING) == "K"
        assert str(Rank.DEUCE) == "2"

    def test_equality(self):
        assert Rank.ACE == Rank.ACE
        assert Rank.ACE != Rank.KING

    def test_ordering(self):
        assert Rank.KING < Rank.ACE
        assert Rank.ACE > Rank.DEUCE
        assert Rank.TEN <= Rank.TEN
        assert Rank.TEN >= Rank.NINE


# ============================================================
# Suit
# ============================================================

class TestSuit:
    def test_spades_value(self):
        assert Suit.SPADES.value() == 4

    def test_clubs_value(self):
        assert Suit.CLUBS.value() == 1

    def test_symbol(self):
        assert Suit.SPADES.symbol() == "♠"
        assert Suit.HEARTS.symbol() == "♥"
        assert Suit.DIAMONDS.symbol() == "♦"
        assert Suit.CLUBS.symbol() == "♣"

    def test_letter(self):
        assert Suit.SPADES.letter() == "S"
        assert Suit.HEARTS.letter() == "H"
        assert Suit.DIAMONDS.letter() == "D"
        assert Suit.CLUBS.letter() == "C"

    def test_equality(self):
        assert Suit.SPADES == Suit.SPADES
        assert Suit.SPADES != Suit.HEARTS


# ============================================================
# Card
# ============================================================

class TestCard:
    def test_parse_abbreviation(self):
        card = Card.parse("As")
        assert card.rank() == Rank.ACE
        assert card.suit() == Suit.SPADES

    def test_parse_unicode(self):
        card = Card.parse("K♥")
        assert card.rank() == Rank.KING
        assert card.suit() == Suit.HEARTS

    def test_parse_lowercase_suit(self):
        card = Card.parse("Qd")
        assert card.rank() == Rank.QUEEN
        assert card.suit() == Suit.DIAMONDS

    def test_parse_invalid_raises(self):
        with pytest.raises(ValueError):
            Card.parse("ZZ")

    def test_parse_trailing_text_raises(self):
        # pkcore 0.16: trailing text is an error, not silently dropped.
        with pytest.raises(ValueError):
            Card.parse("AsKd")

    def test_is_dealt(self):
        assert Card.parse("As").is_dealt()

    def test_from_rank_suit(self):
        card = Card.from_rank_suit(Rank.ACE, Suit.SPADES)
        assert card.rank() == Rank.ACE
        assert card.suit() == Suit.SPADES

    def test_str(self):
        card = Card.parse("As")
        assert str(card) == "A♠"

    def test_equality(self):
        assert Card.parse("As") == Card.parse("As")
        assert Card.parse("As") != Card.parse("Kh")

    def test_ordering(self):
        ace_spades = Card.parse("As")
        king_spades = Card.parse("Ks")
        assert king_spades < ace_spades
        assert ace_spades > king_spades


# ============================================================
# Cards
# ============================================================

class TestCards:
    def test_parse(self):
        cards = Cards.parse("As Ks")
        assert len(cards) == 2

    def test_deck_has_52_cards(self):
        deck = Cards.deck()
        assert len(deck) == 52

    def test_contains(self):
        cards = Cards.parse("As Ks")
        assert cards.contains(Card.parse("As"))
        assert not cards.contains(Card.parse("Qh"))

    def test_remaining_from_deck(self):
        hand = Cards.parse("As Ks")
        remaining = hand.remaining()
        assert len(remaining) == 50

    def test_remaining_after(self):
        hand = Cards.parse("As Ks")
        board = Cards.parse("Qs Js Ts")
        remaining = hand.remaining_after(board)
        assert len(remaining) == 47

    def test_is_dealt(self):
        assert Cards.parse("As Ks").is_dealt()

    def test_are_unique(self):
        assert Cards.parse("As Ks").are_unique()

    def test_to_list(self):
        cards = Cards.parse("As Ks")
        lst = cards.to_list()
        assert len(lst) == 2
        assert all(isinstance(c, Card) for c in lst)

    def test_iteration(self):
        cards = Cards.parse("As Ks Qh")
        collected = list(cards)
        assert len(collected) == 3
        assert all(isinstance(c, Card) for c in collected)

    def test_str(self):
        cards = Cards.parse("As Ks")
        s = str(cards)
        assert "A♠" in s
        assert "K♠" in s

    def test_parse_duplicate_deduplicates(self):
        # Cards uses an IndexSet, so duplicate cards are silently deduplicated
        cards = Cards.parse("As As")
        assert len(cards) == 1

    def test_parse_invalid_raises(self):
        with pytest.raises(ValueError):
            Cards.parse("ZZ QQ")  # invalid card abbreviations


# ============================================================
# HoleCards
# ============================================================

class TestHoleCards:
    def test_parse_two_players(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        assert len(hc) == 2

    def test_parse_one_player(self):
        hc = HoleCards.parse("As Kh")
        assert len(hc) == 1

    def test_str(self):
        hc = HoleCards.parse("As Kh")
        assert isinstance(str(hc), str)

    def test_parse_invalid_raises(self):
        with pytest.raises(ValueError):
            HoleCards.parse("ZZ ZZ")


# ============================================================
# Board
# ============================================================

class TestBoard:
    def test_parse_five_cards(self):
        board = Board.parse("Ac 8h 7h 9s 5s")
        assert isinstance(str(board), str)

    def test_parse_four_cards(self):
        board = Board.parse("Ac 8h 7h 9s")
        assert isinstance(str(board), str)

    def test_parse_three_cards(self):
        board = Board.parse("Ac 8h 7h")
        assert isinstance(str(board), str)

    def test_turn_cards(self):
        board = Board.parse("Ac 8h 7h 9s")
        tc = board.turn_cards()
        assert len(tc) == 4

    def test_str_format(self):
        board = Board.parse("Ac 8h 7h 9s 5s")
        s = str(board)
        assert "FLOP" in s
        assert "TURN" in s
        assert "RIVER" in s


# ============================================================
# Game and analysis
# ============================================================

class TestGame:
    def _make_game(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        board = Board.parse("Ac 8h 7h 9s")
        return Game(hc, board)

    def test_turn_case_evals_length(self):
        game = self._make_game()
        case_evals = game.turn_case_evals()
        # 52 - 4 hole cards - 4 board cards = 44 remaining cards
        assert len(case_evals) == 44

    def test_outs_from_game(self):
        game = self._make_game()
        case_evals = game.turn_case_evals()
        outs = Outs.from_case_evals(case_evals)
        assert isinstance(outs.len_for_player(1), int)
        assert isinstance(outs.len_for_player(2), int)

    def test_outs_longest_player(self):
        game = self._make_game()
        outs = Outs.from_case_evals(game.turn_case_evals())
        player = outs.longest_player()
        assert player in (1, 2)

    def test_outs_get_returns_cards(self):
        game = self._make_game()
        outs = Outs.from_case_evals(game.turn_case_evals())
        longest = outs.longest_player()
        cards = outs.get(longest)
        assert cards is not None
        assert len(cards) > 0

    def test_outs_is_longest(self):
        game = self._make_game()
        outs = Outs.from_case_evals(game.turn_case_evals())
        longest = outs.longest_player()
        assert outs.is_longest(longest)


# ============================================================
# HandRankClass
# ============================================================

class TestHandRankClass:
    def test_royal_flush_str(self):
        assert str(HandRankClass.ROYAL_FLUSH) == "RoyalFlush"

    def test_royal_flush_is_straight_flush(self):
        assert HandRankClass.ROYAL_FLUSH.is_straight_flush()


# ============================================================
# Constants
# ============================================================

class TestConstants:
    def test_unique_5_card_hands(self):
        assert unique_5_card_hands() == 2_598_960

    def test_distinct_5_card_hands(self):
        assert distinct_5_card_hands() == 7_462

    def test_unique_2_card_hands(self):
        assert unique_2_card_hands() == 1_326

    def test_distinct_2_card_hands(self):
        assert distinct_2_card_hands() == 169


# ============================================================
# Rank (new methods)
# ============================================================

class TestRankNewMethods:
    def test_prime_ace(self):
        assert Rank.ACE.prime() == 41

    def test_prime_deuce(self):
        assert Rank.DEUCE.prime() == 2

    def test_bits_nonzero(self):
        assert Rank.ACE.bits() > 0
        assert Rank.DEUCE.bits() > 0

    def test_number_ace(self):
        assert Rank.ACE.number() == 12

    def test_number_deuce(self):
        assert Rank.DEUCE.number() == 0

    def test_number_ordering(self):
        assert Rank.DEUCE.number() < Rank.TREY.number() < Rank.ACE.number()


# ============================================================
# Card (new methods)
# ============================================================

class TestCardNewMethods:
    def test_bit_string_is_string(self):
        s = Card.parse("As").bit_string()
        assert isinstance(s, str)
        assert len(s) > 0

    def test_get_rank_prime(self):
        assert Card.parse("As").get_rank_prime() == 41
        assert Card.parse("2c").get_rank_prime() == 2

    def test_get_letter_index(self):
        assert Card.parse("As").get_letter_index() == "AS"
        assert Card.parse("K♥").get_letter_index() == "KH"


# ============================================================
# Deck
# ============================================================

class TestDeck:
    def test_len(self):
        assert Deck.len() == 52

    def test_poker_cards_length(self):
        assert len(Deck.poker_cards()) == 52

    def test_poker_cards_shuffled_length(self):
        assert len(Deck.poker_cards_shuffled()) == 52

    def test_poker_cards_is_dealt(self):
        assert Deck.poker_cards().is_dealt()

    def test_get_first_card(self):
        card = Deck.get(0)
        assert isinstance(card, Card)
        assert card.is_dealt()

    def test_get_all_indices(self):
        cards = [Deck.get(i) for i in range(52)]
        assert len(set(str(c) for c in cards)) == 52

    def test_get_out_of_range_is_none(self):
        # pkcore 0.7.0: Deck::get returns Option<Card> instead of panicking.
        assert Deck.get(52) is None
        assert Deck.get(999) is None
        assert Deck.get(51) is not None

    def test_shuffled_contains_same_cards(self):
        ordered = Deck.poker_cards()
        shuffled = Deck.poker_cards_shuffled()
        assert len(shuffled) == len(ordered)
        for card in ordered.to_list():
            assert shuffled.contains(card)


# ============================================================
# Cards (new methods)
# ============================================================

class TestCardsNewMethods:
    def test_is_empty_false(self):
        assert not Cards.parse("As Ks").is_empty()

    def test_is_empty_true(self):
        cards = Cards.parse("As")
        cards.draw_all()
        assert cards.is_empty()

    def test_insert(self):
        cards = Cards.parse("As")
        inserted = cards.insert(Card.parse("Ks"))
        assert inserted
        assert len(cards) == 2

    def test_insert_duplicate_returns_false(self):
        cards = Cards.parse("As")
        assert not cards.insert(Card.parse("As"))
        assert len(cards) == 1

    def test_remove(self):
        cards = Cards.parse("As Ks")
        removed = cards.remove(Card.parse("As"))
        assert removed
        assert len(cards) == 1
        assert not cards.contains(Card.parse("As"))

    def test_remove_absent_returns_false(self):
        cards = Cards.parse("As")
        assert not cards.remove(Card.parse("Ks"))

    def test_get_index(self):
        cards = Cards.parse("As Ks")
        assert cards.get_index(0) == Card.parse("As")
        assert cards.get_index(1) == Card.parse("Ks")
        assert cards.get_index(99) is None

    def test_append(self):
        a = Cards.parse("As Ks")
        b = Cards.parse("Qh Jh")
        a.append(b)
        assert len(a) == 4

    def test_draw_one(self):
        cards = Cards.parse("As Ks Qh")
        card = cards.draw_one()
        assert isinstance(card, Card)
        assert len(cards) == 2

    def test_draw_one_empty_raises(self):
        cards = Cards.parse("As")
        cards.draw_one()
        with pytest.raises(ValueError):
            cards.draw_one()

    def test_draw(self):
        cards = Cards.parse("As Ks Qh Jd")
        drawn = cards.draw(2)
        assert len(drawn) == 2
        assert len(cards) == 2

    def test_draw_too_many_raises(self):
        cards = Cards.parse("As Ks")
        with pytest.raises(ValueError):
            cards.draw(5)

    def test_draw_all(self):
        cards = Cards.parse("As Ks Qh")
        rest = cards.draw_all()
        assert len(rest) == 3
        assert len(cards) == 0

    def test_shuffle_returns_same_cards(self):
        cards = Cards.parse("As Ks Qh Jd Tc")
        shuffled = cards.shuffle()
        assert len(shuffled) == len(cards)
        for card in cards.to_list():
            assert shuffled.contains(card)

    def test_shuffle_in_place(self):
        cards = Cards.parse("As Ks Qh Jd Tc")
        original = set(str(c) for c in cards.to_list())
        cards.shuffle_in_place()
        shuffled = set(str(c) for c in cards.to_list())
        assert original == shuffled

    def test_sort(self):
        cards = Cards.parse("2c As Kh")
        sorted_cards = cards.sort()
        lst = sorted_cards.to_list()
        assert lst[0].rank() == Rank.ACE

    def test_filter_by_suit(self):
        cards = Cards.parse("As Kh Qh Jd")
        hearts = cards.filter_by_suit(Suit.HEARTS)
        assert len(hearts) == 2
        for card in hearts.to_list():
            assert card.suit() == Suit.HEARTS

    def test_minus(self):
        a = Cards.parse("As Ks Qh Jd")
        b = Cards.parse("As Qh")
        result = a.minus(b)
        assert len(result) == 2
        assert not result.contains(Card.parse("As"))
        assert not result.contains(Card.parse("Qh"))

    def test_combinations(self):
        cards = Cards.parse("As Ks Qh")
        combos = cards.combinations(2)
        assert len(combos) == 3
        assert all(len(c) == 2 for c in combos)

    def test_deck_minus(self):
        hand = Cards.parse("As Ks")
        rest = hand.deck_minus()
        assert len(rest) == 50
        assert not rest.contains(Card.parse("As"))
        assert not rest.contains(Card.parse("Ks"))

    def test_deck_primed(self):
        hand = Cards.parse("As Ks")
        primed = hand.deck_primed()
        assert len(primed) == 52
        assert primed.get_index(0) == Card.parse("As")
        assert primed.get_index(1) == Card.parse("Ks")


# ============================================================
# HoleCards (new methods)
# ============================================================

class TestHoleCardsNewMethods:
    def test_is_empty_false(self):
        hc = HoleCards.parse("As Kh")
        assert not hc.is_empty()

    def test_get(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        first = hc.get(0)
        assert first is not None
        assert isinstance(first, Two)

    def test_get_out_of_bounds(self):
        hc = HoleCards.parse("As Kh")
        assert hc.get(5) is None

    def test_to_list(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        lst = hc.to_list()
        assert len(lst) == 2
        assert all(isinstance(t, Two) for t in lst)

    def test_push(self):
        hc = HoleCards.parse("As Kh")
        hc.push(Two.parse("Qd Jc"))
        assert len(hc) == 2


# ============================================================
# Game (new methods)
# ============================================================

class TestGameNewMethods:
    def _make_turn_game(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        board = Board.parse("Ac 8h 7h 9s")
        return Game(hc, board)

    def _make_flop_game(self):
        hc = HoleCards.parse("As Kh 8d Kc")
        board = Board.parse("Ac 8h 7h")
        return Game(hc, board)

    def test_has_dealt_turn_true(self):
        assert self._make_turn_game().has_dealt_turn()

    def test_has_dealt_turn_false(self):
        assert not self._make_flop_game().has_dealt_turn()

    def test_turn_eval_for_player(self):
        game = self._make_turn_game()
        eval_ = game.turn_eval_for_player(0)
        assert eval_ is not None

    def test_turn_remaining_board(self):
        game = self._make_turn_game()
        remaining = game.turn_remaining_board()
        assert isinstance(remaining, Cards)
        # excludes the 4 board cards only (not hole cards)
        assert len(remaining) == 48

    def test_flop_and_turn(self):
        game = self._make_turn_game()
        four = game.flop_and_turn()
        assert isinstance(four, Cards)
        assert len(four) == 4


# ============================================================
# Pluribus
# ============================================================

LOG = "STATE:27:r200ffcfc/cr850cf/cr1825r3775c/r10000c:Qc4h|Tc9c|8sAs|Qh7c|JcQd|5h5d/3h7s5c/Qs/6c:-50|-200|-10000|0|0|10250:Eddie|Bill|Pluribus|MrWhite|Gogo|Budd"
PREFLOP_LOG = "STATE:0:ffr225fff:3c9s|6d5s|9dTs|2sQs|AdKd|7cTc:-50|-100|0|0|150|0:MrWhite|Gogo|Budd|Eddie|Bill|Pluribus"


class TestPluribusEvent:
    def test_fold(self):
        hand = Pluribus.parse(PREFLOP_LOG)
        folds = [e for e in hand.actions() if e.is_fold()]
        assert len(folds) > 0
        assert folds[0].is_fold()
        assert not folds[0].is_call()
        assert not folds[0].is_raise()
        assert folds[0].raise_amount() is None

    def test_raise(self):
        hand = Pluribus.parse(PREFLOP_LOG)
        raises = [e for e in hand.actions() if e.is_raise()]
        assert len(raises) == 1
        assert raises[0].raise_amount() == 225

    def test_str_fold(self):
        hand = Pluribus.parse(PREFLOP_LOG)
        fold = next(e for e in hand.actions() if e.is_fold())
        assert str(fold) == "Fold"

    def test_str_raise(self):
        hand = Pluribus.parse(PREFLOP_LOG)
        raise_ = next(e for e in hand.actions() if e.is_raise())
        assert "225" in str(raise_)


class TestPluribus:
    def test_parse_index(self):
        hand = Pluribus.parse(LOG)
        assert hand.index == 27

    def test_parse_players(self):
        hand = Pluribus.parse(LOG)
        assert hand.players == ["Eddie", "Bill", "Pluribus", "MrWhite", "Gogo", "Budd"]

    def test_parse_winnings(self):
        hand = Pluribus.parse(LOG)
        assert hand.winnings == [-50, -200, -10000, 0, 0, 10250]
        assert sum(hand.winnings) == 0

    def test_parse_hole_cards(self):
        hand = Pluribus.parse(LOG)
        assert len(hand.hole_cards) == 6

    def test_parse_board(self):
        hand = Pluribus.parse(LOG)
        assert isinstance(hand.board, Board)

    def test_parse_raw(self):
        hand = Pluribus.parse(LOG)
        assert hand.raw == LOG

    def test_rounds(self):
        hand = Pluribus.parse(LOG)
        rounds = hand.rounds()
        assert len(rounds) == 4
        assert rounds[0] == "r200ffcfc"

    def test_actions_flat(self):
        hand = Pluribus.parse(LOG)
        actions = hand.actions()
        assert len(actions) > 0
        assert all(isinstance(e, PluribusEvent) for e in actions)

    def test_actions_for_round(self):
        hand = Pluribus.parse(LOG)
        round0 = hand.actions_for_round(0)
        assert len(round0) > 0
        assert round0[0].is_raise()
        assert round0[0].raise_amount() == 200

    def test_actions_for_invalid_round(self):
        hand = Pluribus.parse(LOG)
        assert hand.actions_for_round(99) == []

    def test_display_results(self):
        hand = Pluribus.parse(LOG)
        result = hand.display_results()
        assert isinstance(result, str)
        assert len(result) > 0

    def test_parse_preflop_only(self):
        hand = Pluribus.parse(PREFLOP_LOG)
        assert hand.index == 0
        assert len(hand.players) == 6

    def test_parse_invalid_raises(self):
        with pytest.raises(ValueError):
            Pluribus.parse("not a valid log line")

    def test_str(self):
        hand = Pluribus.parse(LOG)
        assert isinstance(str(hand), str)


# ============================================================
# Bard
# ============================================================

ROYAL_FLUSH_BARD_U64 = 4_362_862_139_015_168  # A♠ K♠ Q♠ J♠ T♠


class TestBard:
    def test_from_u64_roundtrip(self):
        b = Bard.from_u64(ROYAL_FLUSH_BARD_U64)
        assert b.as_u64() == ROYAL_FLUSH_BARD_U64

    def test_from_card(self):
        b = Bard.from_card(Card.parse("As"))
        assert b.as_u64() > 0

    def test_from_cards(self):
        b = Bard.from_cards(Cards.parse("As Ks"))
        assert b.as_u64() > 0

    def test_blank_is_zero(self):
        assert Bard.BLANK.as_u64() == 0

    def test_all_has_52_bits(self):
        b = Bard.ALL
        assert bin(b.as_u64()).count("1") == 52

    def test_fold_in(self):
        b = Bard.BLANK
        b2 = b.fold_in(Card.parse("As"))
        assert b2.as_u64() > 0
        assert b.as_u64() == 0  # original unchanged

    def test_to_cards_roundtrip(self):
        original = Cards.parse("As Ks Qh")
        b = Bard.from_cards(original)
        recovered = b.to_cards()
        assert len(recovered) == 3
        for card in original.to_list():
            assert recovered.contains(card)

    def test_single_card_roundtrip(self):
        card = Card.parse("As")
        b = Bard.from_card(card)
        recovered = b.to_cards()
        assert len(recovered) == 1
        assert recovered.contains(card)

    def test_equality(self):
        b1 = Bard.from_cards(Cards.parse("As Ks"))
        b2 = Bard.from_cards(Cards.parse("As Ks"))
        assert b1 == b2

    def test_inequality(self):
        b1 = Bard.from_cards(Cards.parse("As Ks"))
        b2 = Bard.from_cards(Cards.parse("As Qh"))
        assert b1 != b2

    def test_as_guided_string(self):
        b = Bard.from_card(Card.parse("As"))
        s = b.as_guided_string()
        assert isinstance(s, str)
        assert len(s) > 0

    def test_repr(self):
        b = Bard.from_u64(42)
        assert "42" in repr(b)

    def test_hash(self):
        b1 = Bard.from_u64(100)
        b2 = Bard.from_u64(100)
        assert hash(b1) == hash(b2)


# ============================================================
# SevenFiveBCM
# ============================================================

ROYAL_FLUSH_5 = Cards.parse("As Ks Qs Js Ts")
ROYAL_FLUSH_7 = Cards.parse("As Ks Qs Js Ts 9s 8s")


class TestSevenFiveBCM:
    def test_five_card_rank(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        assert bcm.rank == 1

    def test_seven_card_rank(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_7)
        assert bcm.rank == 1

    def test_five_card_bc_equals_best(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        assert bcm.bc == bcm.best

    def test_seven_card_bc_differs_from_best(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_7)
        assert bcm.bc != bcm.best

    def test_seven_best_is_five_cards(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_7)
        best_cards = bcm.best.to_cards()
        assert len(best_cards) == 5

    def test_bc_is_bard(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        assert isinstance(bcm.bc, Bard)
        assert isinstance(bcm.best, Bard)

    def test_invalid_card_count_raises(self):
        # pkcore 0.6.0 made this an error instead of Ok(default)
        with pytest.raises(ValueError):
            SevenFiveBCM.from_cards(Cards.parse("As Ks Qs"))

    def test_equality(self):
        bcm1 = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        bcm2 = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        assert bcm1 == bcm2

    def test_default_csv_path(self):
        assert isinstance(SevenFiveBCM.default_csv_path, str)
        assert SevenFiveBCM.default_csv_path.endswith(".csv")

    def test_repr(self):
        bcm = SevenFiveBCM.from_cards(ROYAL_FLUSH_5)
        r = repr(bcm)
        assert "rank=1" in r


# ============================================================
# IndexCardMap
# ============================================================

class TestIndexCardMap:
    def test_five_card_rank(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        assert icm.rank == 1

    def test_seven_card_rank(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_7)
        assert icm.rank == 1

    def test_five_card_cards_equals_best(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        assert icm.cards == icm.best

    def test_seven_card_cards_differs_from_best(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_7)
        assert icm.cards != icm.best

    def test_best_contains_five_cards(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_7)
        best_cards = Cards.parse(icm.best)
        assert len(best_cards) == 5

    def test_cards_are_strings(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        assert isinstance(icm.cards, str)
        assert isinstance(icm.best, str)

    def test_invalid_card_count_raises(self):
        # pkcore 0.6.0 made this an error instead of Ok(default)
        with pytest.raises(ValueError):
            IndexCardMap.from_cards(Cards.parse("As Ks Qs"))

    def test_equality(self):
        icm1 = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        icm2 = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        assert icm1 == icm2

    def test_repr(self):
        icm = IndexCardMap.from_cards(ROYAL_FLUSH_5)
        r = repr(icm)
        assert "rank=1" in r


# ============================================================
# Casino: ForcedBets
# ============================================================

class TestForcedBets:
    def test_basic(self):
        fb = ForcedBets(50, 100)
        assert fb.small_blind == 50
        assert fb.big_blind == 100
        assert fb.ante == 0

    def test_with_ante(self):
        fb = ForcedBets(50, 100, ante=25)
        assert fb.ante == 25

    def test_equality(self):
        assert ForcedBets(50, 100) == ForcedBets(50, 100)
        assert ForcedBets(50, 100) != ForcedBets(25, 50)

    def test_str(self):
        s = str(ForcedBets(50, 100))
        assert "50" in s and "100" in s

    def test_repr(self):
        r = repr(ForcedBets(50, 100, ante=10))
        assert "ante=10" in r


# ============================================================
# Casino: Stack
# ============================================================

class TestStack:
    def test_count(self):
        s = Stack(500)
        assert s.count() == 500

    def test_is_empty_false(self):
        assert not Stack(100).is_empty()

    def test_is_empty_true(self):
        assert Stack(0).is_empty()

    def test_repr(self):
        assert "500" in repr(Stack(500))


# ============================================================
# Casino: PlayerState
# ============================================================

class TestPlayerState:
    def test_kind_via_player(self):
        # States come from Player objects in practice
        p = Player("Test", 1000)
        state = p.state()
        assert isinstance(state, PlayerState)
        assert isinstance(state.kind(), str)

    def test_amount_default_zero(self):
        p = Player("Test", 1000)
        assert p.state().amount() == 0

    def test_repr(self):
        p = Player("Test", 1000)
        assert isinstance(repr(p.state()), str)


# ============================================================
# Casino: Player
# ============================================================

class TestPlayer:
    def test_handle(self):
        p = Player("Alice", 1000)
        assert p.handle == "Alice"

    def test_chips(self):
        p = Player("Alice", 1000)
        assert p.chips() == 1000

    def test_total_chips(self):
        p = Player("Alice", 1000)
        assert p.total_chips() == 1000

    def test_is_tapped_out_false(self):
        assert not Player("Alice", 1000).is_tapped_out()

    def test_is_tapped_out_true(self):
        assert Player("Alice", 0).is_tapped_out()

    def test_repr(self):
        r = repr(Player("Alice", 500))
        assert "Alice" in r and "500" in r


# ============================================================
# Casino: Seatbit / SeatEquity
# ============================================================

class TestSeatbit:
    def test_as_u16(self):
        # Seatbit comes from SeatEquity.seats in practice
        pass  # tested via SeatEquity below


class TestSeatEquity:
    def test_via_win(self):
        # SeatEquity comes from Win.equity; tested end-to-end via Dealer
        pass


# ============================================================
# Casino: Dealer — full hand lifecycle
# ============================================================

def make_dealer():
    """Two-player table, 50/100 blinds, 1000 chips each."""
    fb = ForcedBets(50, 100)
    dealer = Dealer(fb, 6)
    alice = Player("Alice", 1000)
    bob = Player("Bob", 1000)
    dealer.seat_player(alice)
    dealer.seat_player(bob)
    return dealer


class TestDealer:
    def test_creation(self):
        d = make_dealer()
        assert isinstance(d.table_id(), str)
        assert not d.is_hand_in_progress()

    def test_seat_player_returns_seat_number(self):
        fb = ForcedBets(50, 100)
        d = Dealer(fb, 6)
        seat = d.seat_player(Player("Alice", 1000))
        assert seat == 0

    def test_second_player_gets_next_seat(self):
        fb = ForcedBets(50, 100)
        d = Dealer(fb, 6)
        d.seat_player(Player("Alice", 1000))
        seat = d.seat_player(Player("Bob", 1000))
        assert seat == 1

    def test_chips_at_seated_player(self):
        d = make_dealer()
        assert d.chips_at(0) == 1000
        assert d.chips_at(1) == 1000

    def test_chips_at_empty_seat_is_zero(self):
        # Empty seats report 0 chips
        d = make_dealer()
        assert d.chips_at(5) == 0

    def test_start_hand(self):
        d = make_dealer()
        d.start_hand()
        assert d.is_hand_in_progress()

    def test_pot_after_fold_end_hand(self):
        # Blinds are in players' bets until consolidated; pot appears after end_hand
        d = make_dealer()
        d.start_hand()
        d.fold(d.next_to_act())
        winnings = d.end_hand()
        assert winnings.first().equity.chips == 150

    def test_next_to_act_is_valid_seat(self):
        d = make_dealer()
        d.start_hand()
        seat = d.next_to_act()
        assert seat in (0, 1)

    def test_event_log_not_empty_after_start(self):
        d = make_dealer()
        d.start_hand()
        log = d.event_log()
        assert isinstance(log, TableLog)
        assert len(log) > 0

    def test_event_log_entries_are_table_actions(self):
        d = make_dealer()
        d.start_hand()
        entries = d.event_log().entries()
        assert all(isinstance(e, TableAction) for e in entries)

    def test_table_action_kind_is_string(self):
        d = make_dealer()
        d.start_hand()
        last = d.event_log().last()
        assert isinstance(last.kind(), str)

    def test_fold_win_logs_named_kinds(self):
        # pkcore 0.25: every logged case has a kind() name, so a fold-win
        # reads as AllFoldedTo, never as "Other".
        d = make_dealer()
        d.start_hand()
        d.fold(d.next_to_act())
        d.end_hand()
        kinds = [e.kind() for e in d.event_log().entries()]
        assert "AllFoldedTo" in kinds
        assert "Other" not in kinds

    def test_out_of_turn_fold_raises_and_logs_nothing(self):
        # pkcore 0.25 (DEFECT_053): a refused action writes nothing.
        d = make_dealer()
        d.start_hand()
        other = 1 - d.next_to_act()
        before = len(d.event_log())
        with pytest.raises(ValueError):
            d.fold(other)
        assert len(d.event_log()) == before

    def test_full_hand_fold(self):
        """Player folds preflop — hand ends, other player wins."""
        d = make_dealer()
        d.start_hand()
        seat = d.next_to_act()
        d.fold(seat)
        winnings = d.end_hand()
        assert isinstance(winnings, Winnings)
        assert not winnings.is_empty()

    def test_winnings_first_is_win(self):
        d = make_dealer()
        d.start_hand()
        d.fold(d.next_to_act())
        winnings = d.end_hand()
        w = winnings.first()
        assert isinstance(w, PotWin)

    def test_win_equity_chips_positive(self):
        d = make_dealer()
        d.start_hand()
        d.fold(d.next_to_act())
        win = d.end_hand().first()
        assert win.equity.chips > 0

    def test_win_seat_in_valid_range(self):
        d = make_dealer()
        d.start_hand()
        d.fold(d.next_to_act())
        win = d.end_hand().first()
        eq = win.equity
        assert isinstance(eq, SeatEquity)
        assert eq.seats.count() >= 1

    def test_repr(self):
        d = make_dealer()
        r = repr(d)
        assert "Dealer" in r

    def test_remove_player(self):
        fb = ForcedBets(50, 100)
        d = Dealer(fb, 6)
        d.seat_player(Player("Alice", 1000))
        p = d.remove_player(0)
        assert isinstance(p, Player)
        assert p.handle == "Alice"


class TestSolverRepeatable:
    # pkcore 0.20.9: the solver walks hands in a fixed order, so the same
    # config gives the same numbers on every run.
    def test_same_config_gives_same_exploitability(self):
        from pkcore import Board, Combos, Solver, SolverConfig

        def run():
            config = SolverConfig(
                Combos.parse("KK+"), Combos.parse("AKs"),
                Board.parse("2h 3d 4c 5s 6h"), 1000, 200,
            )
            solver = Solver(config)
            return [solver.iterate() for _ in range(3)]

        assert run() == run()


class TestSolverStop:
    # pkcore 0.26.0: solve() stops at a target. Before, it ran to the cap.
    @staticmethod
    def config(**settings):
        from pkcore import Board, Combos, SolverConfig

        return SolverConfig(
            Combos.parse("KK+"), Combos.parse("AKs"),
            Board.parse("2h 3d 4c 5s 6h"), 1000, 200, **settings,
        )

    def test_defaults(self):
        config = self.config()
        assert config.max_iterations == 10_000
        assert config.target_exploitability == 0.1

    def test_default_solve_stops_at_the_target(self):
        from pkcore import Solver, SolverResult

        result = Solver(self.config()).solve()
        assert isinstance(result, SolverResult)
        assert result.iterations < 10_000
        assert result.exploitability <= 0.1

    def test_a_smaller_target_runs_longer(self):
        from pkcore import Solver

        loose = Solver(self.config()).solve()
        tight = Solver(self.config(target_exploitability=0.0001)).solve()
        assert tight.exploitability <= 0.0001
        assert tight.iterations > loose.iterations

    def test_zero_target_runs_to_max_iterations(self):
        from pkcore import Solver

        config = self.config(max_iterations=60, target_exploitability=0.0)
        assert Solver(config).solve().iterations == 60

    @pytest.mark.parametrize("target", [-0.1, float("nan"), float("inf")])
    def test_a_target_that_makes_no_sense_raises(self, target):
        with pytest.raises(ValueError):
            self.config(target_exploitability=target)

    def test_repr_shows_the_stop_settings(self):
        config = self.config(max_iterations=60, target_exploitability=0.5)
        assert repr(config) == "SolverConfig(max_iterations=60, target_exploitability=0.5)"


class TestRepeatedCard:
    # pkcore 0.25.4 refuses a card that is in a hand and on the board.
    def test_repeated_card_gives_no_evaluation(self):
        game = Game(HoleCards.parse("As Kh 8d Kc"), Board.parse("As 8h 7h 9s 2c"))
        assert game.flop_eval() is None
        assert game.turn_eval() is None
        assert game.turn_nuts_display() == ""
        assert game.river_display() == ""
