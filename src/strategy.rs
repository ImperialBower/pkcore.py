//! The strategy a solve returns, as a walk through the game tree.

use crate::{ActionFrequencies, Two};
use pkcore::analysis::gto::game_tree::{ActionNode, GameTree, Node, NodeId, Player};
use pkcore::analysis::gto::solver_config::SolverConfig as PkSolverConfig;
use pkcore::analysis::gto::strategy_profile::StrategyProfile;
use pkcore::arrays::two::Two as PkTwo;
use pkcore::card::Card as PkCard;
use pkcore::Pile;
use pyo3::prelude::*;
use std::sync::Arc;

/// The game tree of a solve, with the strategy for it.
struct SolvedTree {
    tree: GameTree,
    strategy: StrategyProfile,
    board: Vec<PkCard>,
}

/// One decision in a solved river spot: who acts, what they can do, and how
/// often they do it with each hand.
///
/// Start at `SolverResult.root()`, where the hero acts first, and follow
/// `child(index)` from action to action.
///
/// Examples:
///     >>> from pkcore import Solver, SolverConfig, Combos, Board, Two
///     >>> config = SolverConfig(Combos.parse("KK+"), Combos.parse("QQ"), Board.parse("2h 3d 4c 5s 6h"), 1000, 200)
///     >>> root = Solver(config).solve().root()
///     >>> root.player
///     'hero'
///     >>> root.actions
///     ['Check', 'Bet 1/2 pot', 'Bet 1× pot']
///     >>> frequencies = root.strategy(Two.parse("As Ah"))
#[pyclass(frozen, skip_from_py_object, name = "StrategyNode")]
pub struct StrategyNode {
    solved: Arc<SolvedTree>,
    id: NodeId,
    node: ActionNode,
}

impl StrategyNode {
    /// The first decision of the tree for `config`, with `strategy` attached.
    ///
    /// pkcore keeps a solver's own tree private, so this builds it again from
    /// the same config. The build is deterministic, so the node ids agree.
    pub(crate) fn root(config: &PkSolverConfig, strategy: StrategyProfile) -> Option<Self> {
        let solved = Arc::new(SolvedTree {
            tree: GameTree::build_river(config),
            strategy,
            board: config.board.cards().to_vec(),
        });
        let id = solved.tree.root_id();
        Self::at(solved, id)
    }

    fn at(solved: Arc<SolvedTree>, id: NodeId) -> Option<Self> {
        let node = match solved.tree.get(id) {
            Some(Node::Action(node)) => node.clone(),
            _ => return None,
        };
        Some(StrategyNode { solved, id, node })
    }

    fn touches_board(&self, hand: &PkTwo) -> bool {
        self.solved.board.contains(&hand.first()) || self.solved.board.contains(&hand.second())
    }

    pub(crate) fn share(&self) -> Self {
        StrategyNode {
            solved: Arc::clone(&self.solved),
            id: self.id,
            node: self.node.clone(),
        }
    }
}

#[pymethods]
impl StrategyNode {
    /// Who acts here: "hero" (first to act) or "villain".
    #[getter]
    fn player(&self) -> &'static str {
        match self.node.player {
            Player::Oop => "hero",
            Player::Ip => "villain",
        }
    }

    /// Chips in the pot when this player acts.
    #[getter]
    fn pot(&self) -> u64 {
        self.node.pot
    }

    /// The actions on offer, in the order `strategy()` gives their frequencies.
    /// A bet shows its size against the pot, such as "Bet 1/2 pot". A raise
    /// shows its size against the pot after the call.
    #[getter]
    fn actions(&self) -> Vec<String> {
        self.node.actions.iter().map(ToString::to_string).collect()
    }

    /// The hands of the player who acts, strongest cards first. Hands that use
    /// a board card are left out.
    fn hands(&self) -> Vec<Two> {
        let mut hands: Vec<PkTwo> = self
            .solved
            .strategy
            .get_map(self.id)
            .map(|map| map.keys().copied().collect())
            .unwrap_or_default();
        hands.retain(|hand| !self.touches_board(hand));
        hands.sort_unstable_by(|a, b| b.cmp(a));
        hands.into_iter().map(Two).collect()
    }

    /// How often the player takes each action with this hand, or None if the
    /// hand is not in their range or uses a board card.
    ///
    /// A hand that never gets here has the same frequency for every action.
    fn strategy(&self, hand: &Two) -> Option<ActionFrequencies> {
        // The order of the two cards must not matter.
        let hand = PkTwo::new(hand.0.first(), hand.0.second()).ok()?;
        if self.touches_board(&hand) {
            return None;
        }
        self.solved
            .strategy
            .get(self.id, &hand)
            .cloned()
            .map(ActionFrequencies)
    }

    /// The next decision after the action at `index`, or None if that action
    /// ends the hand. Raises IndexError if there is no such action.
    fn child(&self, index: usize) -> PyResult<Option<Self>> {
        let id = *self.node.children.get(index).ok_or_else(|| {
            pyo3::exceptions::PyIndexError::new_err(format!(
                "no action {index}: there are {}",
                self.node.children.len()
            ))
        })?;
        Ok(Self::at(Arc::clone(&self.solved), id))
    }

    fn __repr__(&self) -> String {
        format!(
            "StrategyNode(player='{}', pot={}, actions={:?})",
            self.player(),
            self.node.pot,
            self.actions()
        )
    }
}

/// Registers this file's classes with the Python module.
pub struct StrategyBindings;

impl StrategyBindings {
    pub(crate) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add_class::<StrategyNode>()?;
        Ok(())
    }
}
