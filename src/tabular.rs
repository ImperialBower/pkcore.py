//! Bindings for pkcore's analysis::tabular module: sampling solvers for the toy
//! games, Kuhn and Leduc.

use crate::PyErrors;
use pkcore::analysis::tabular::chance_sampling::ChanceSampling;
use pkcore::analysis::tabular::convergence::{Convergence, ConvergencePoint as PkConvergencePoint};
use pkcore::analysis::tabular::outcome_sampling::OutcomeSampling;
use pkcore::analysis::tabular::public_chance_sampling::PublicChanceSampling;
use pkcore::analysis::tabular::TabularSolver as PkTabularSolver;
use pkcore::games::extensive::{BestResponse, ExtensiveGame, Turn};
use pkcore::games::kuhn::KuhnGame as PkKuhnGame;
use pkcore::games::leduc::{LeducGame as PkLeducGame, LeducRules};
use pkcore::PKError;
use pyo3::prelude::*;
use pyo3::types::PyDict;
use std::collections::BTreeMap;
use std::fmt::Display;
use std::marker::PhantomData;

/// Kuhn poker: three cards, one bet, and a known answer.
#[pyclass(frozen, from_py_object, name = "KuhnGame")]
#[derive(Clone, Copy)]
pub struct KuhnGame;

#[pymethods]
impl KuhnGame {
    #[new]
    fn new() -> Self {
        KuhnGame
    }

    fn __repr__(&self) -> &'static str {
        "KuhnGame()"
    }
}

/// Leduc hold'em: six cards (two each of J, Q and K), two betting rounds and one
/// public card.
///
/// The defaults are the usual rules. Raises ValueError if a bet or
/// `max_bets_per_round` is 0. A raise counts as a bet. The game grows fast with
/// `max_bets_per_round`, so keep it small.
#[pyclass(frozen, from_py_object, name = "LeducGame")]
#[derive(Clone, Copy)]
pub struct LeducGame(PkLeducGame);

#[pymethods]
impl LeducGame {
    #[new]
    #[pyo3(signature = (*, ante=1, small_bet=2, big_bet=4, max_bets_per_round=2))]
    fn new(ante: u32, small_bet: u32, big_bet: u32, max_bets_per_round: u8) -> PyResult<Self> {
        PkLeducGame::new(LeducRules {
            ante,
            small_bet,
            big_bet,
            max_bets_per_round,
        })
        .map(LeducGame)
        .map_err(PyErrors::to_py_err)
    }

    /// Chips each player puts in before the deal.
    #[getter]
    fn ante(&self) -> u32 {
        self.0.rules().ante
    }

    /// The bet size in round one.
    #[getter]
    fn small_bet(&self) -> u32 {
        self.0.rules().small_bet
    }

    /// The bet size in round two.
    #[getter]
    fn big_bet(&self) -> u32 {
        self.0.rules().big_bet
    }

    /// The most bets and raises in one round.
    #[getter]
    fn max_bets_per_round(&self) -> u8 {
        self.0.rules().max_bets_per_round
    }

    fn __repr__(&self) -> String {
        let rules = self.0.rules();
        format!(
            "LeducGame(ante={}, small_bet={}, big_bet={}, max_bets_per_round={})",
            rules.ante, rules.small_bet, rules.big_bet, rules.max_bets_per_round
        )
    }
}

/// A game that a caller can pass to `TabularSolver`.
#[derive(FromPyObject)]
enum ToyGame {
    Kuhn(KuhnGame),
    Leduc(LeducGame),
}

/// For each info set, its actions in order and how often to take each one.
type Rows = BTreeMap<String, Vec<(String, f64)>>;

type Points = Result<Vec<PkConvergencePoint>, PKError>;

/// A pkcore solver with its game type hidden, because a Python class cannot be
/// generic.
trait AnySolver: Send + Sync {
    fn run(&mut self, iterations: u64) -> Result<(), PKError>;
    fn iteration(&self) -> u64;
    fn states_visited(&self) -> u64;
    fn public_states_visited(&self) -> u64;
    fn exploitability(&self) -> Result<f64, PKError>;
    fn rows(&self) -> Result<Rows, PKError>;
    fn at_iterations(&mut self, checkpoints: &[u64]) -> Points;
    fn at_states(&mut self, budgets: &[u64]) -> Points;
    fn at_public_states(&mut self, budgets: &[u64]) -> Points;
}

struct Typed<G, S> {
    solver: S,
    game: PhantomData<G>,
}

impl<G, S> Typed<G, S>
where
    G: ExtensiveGame + Send + Sync + 'static,
    G::Action: Display,
    G::InfoSet: Display,
    S: PkTabularSolver<G> + Send + Sync + 'static,
{
    fn boxed(solver: Result<S, PKError>) -> PyResult<Box<dyn AnySolver>> {
        let solver = solver.map_err(PyErrors::to_py_err)?;
        Ok(Box::new(Typed {
            solver,
            game: PhantomData,
        }))
    }

    /// Every info set below `state`, with the names of its actions. A profile
    /// has only the numbers.
    fn name_actions(
        game: &G,
        state: &G::State,
        names: &mut BTreeMap<G::InfoSet, Vec<String>>,
    ) -> Result<(), PKError> {
        match game.turn(state) {
            Turn::Terminal => {}
            Turn::Chance => {
                for (next, _) in game.chance_outcomes(state) {
                    Self::name_actions(game, &next, names)?;
                }
            }
            Turn::Player(player) => {
                let actions = game.legal_actions(state);
                names
                    .entry(game.info_set(state, player)?)
                    .or_insert_with(|| actions.iter().map(ToString::to_string).collect());
                for action in actions {
                    Self::name_actions(game, &game.apply(state, action)?, names)?;
                }
            }
        }
        Ok(())
    }
}

impl<G, S> AnySolver for Typed<G, S>
where
    G: ExtensiveGame + Send + Sync + 'static,
    G::Action: Display,
    G::InfoSet: Display,
    S: PkTabularSolver<G> + Send + Sync + 'static,
{
    fn run(&mut self, iterations: u64) -> Result<(), PKError> {
        self.solver.run(iterations)
    }

    fn iteration(&self) -> u64 {
        self.solver.iteration()
    }

    fn states_visited(&self) -> u64 {
        self.solver.states_visited()
    }

    fn public_states_visited(&self) -> u64 {
        self.solver.public_states_visited()
    }

    fn exploitability(&self) -> Result<f64, PKError> {
        BestResponse::nash_gap(self.solver.game(), &self.solver.average_profile())
            .map(|gap| gap.exploitability)
    }

    fn rows(&self) -> Result<Rows, PKError> {
        let game = self.solver.game();
        let mut names = BTreeMap::new();
        Self::name_actions(game, &game.root(), &mut names)?;
        let profile = self.solver.average_profile();
        Ok(names
            .into_iter()
            .filter_map(|(info_set, actions)| {
                let probs = profile.get(&info_set)?;
                let row = actions.into_iter().zip(probs.iter().copied()).collect();
                Some((info_set.to_string(), row))
            })
            .collect())
    }

    fn at_iterations(&mut self, checkpoints: &[u64]) -> Points {
        Convergence::table(&mut self.solver, checkpoints)
    }

    fn at_states(&mut self, budgets: &[u64]) -> Points {
        Convergence::at_states(&mut self.solver, budgets)
    }

    fn at_public_states(&mut self, budgets: &[u64]) -> Points {
        Convergence::at_public_states(&mut self.solver, budgets)
    }
}

/// Learns to play a toy game, `KuhnGame` or `LeducGame`, from random samples.
///
/// Make one with `chance_sampling()`, `public_chance_sampling()` or
/// `outcome_sampling()`. They differ in how much of the game one iteration
/// sees. For hold'em, use `Solver` or `RiverSolver`.
///
/// Examples:
///     >>> from pkcore import TabularSolver, KuhnGame
///     >>> solver = TabularSolver.chance_sampling(KuhnGame(), seed=1)
///     >>> solver.run(50_000)
///     >>> solver.exploitability() < 0.02
///     True
///     >>> solver.strategy()["K[Bet]"]["Call"] > 0.99
///     True
#[pyclass(skip_from_py_object, name = "TabularSolver")]
pub struct TabularSolver {
    kind: &'static str,
    solver: Box<dyn AnySolver>,
}

impl TabularSolver {
    fn measure(
        &mut self,
        py: Python<'_>,
        run: impl FnOnce(&mut dyn AnySolver) -> Points + Send,
    ) -> PyResult<Vec<ConvergencePoint>> {
        let solver = self.solver.as_mut();
        let points = py.detach(|| run(solver)).map_err(PyErrors::to_py_err)?;
        Ok(points.into_iter().map(ConvergencePoint).collect())
    }
}

#[pymethods]
impl TabularSolver {
    /// Each iteration deals one hand at random and tries every action.
    #[staticmethod]
    fn chance_sampling(game: ToyGame, seed: u64) -> PyResult<Self> {
        let solver = match game {
            ToyGame::Kuhn(_) => Typed::boxed(ChanceSampling::new(PkKuhnGame, seed)),
            ToyGame::Leduc(game) => Typed::boxed(ChanceSampling::new(game.0, seed)),
        }?;
        Ok(TabularSolver {
            kind: "chance_sampling",
            solver,
        })
    }

    /// Each iteration draws one public card and plays every private hand.
    ///
    /// Kuhn has no public card, so there every iteration sees the whole game.
    #[staticmethod]
    fn public_chance_sampling(game: ToyGame, seed: u64) -> PyResult<Self> {
        let solver = match game {
            ToyGame::Kuhn(_) => Typed::boxed(PublicChanceSampling::new(PkKuhnGame, seed)),
            ToyGame::Leduc(game) => Typed::boxed(PublicChanceSampling::new(game.0, seed)),
        }?;
        Ok(TabularSolver {
            kind: "public_chance_sampling",
            solver,
        })
    }

    /// Each iteration plays one hand for each player, from the deal to the end.
    ///
    /// `exploration` is how often the learner picks an action at random. Raises
    /// ValueError if it is not above 0.0 and at most 1.0.
    #[staticmethod]
    #[pyo3(signature = (game, seed, *, exploration=OutcomeSampling::<PkKuhnGame>::EXPLORATION))]
    fn outcome_sampling(game: ToyGame, seed: u64, exploration: f64) -> PyResult<Self> {
        let solver = match game {
            ToyGame::Kuhn(_) => Typed::boxed(OutcomeSampling::new(PkKuhnGame, seed, exploration)),
            ToyGame::Leduc(game) => Typed::boxed(OutcomeSampling::new(game.0, seed, exploration)),
        }?;
        Ok(TabularSolver {
            kind: "outcome_sampling",
            solver,
        })
    }

    /// Run more iterations. Other Python threads can run while it does.
    fn run(&mut self, py: Python<'_>, iterations: u64) -> PyResult<()> {
        let solver = self.solver.as_mut();
        py.detach(|| solver.run(iterations))
            .map_err(PyErrors::to_py_err)
    }

    /// The number of iterations so far.
    #[getter]
    fn iteration(&self) -> u64 {
        self.solver.iteration()
    }

    /// The work so far: how many game states the solver has entered.
    #[getter]
    fn states_visited(&self) -> u64 {
        self.solver.states_visited()
    }

    /// The work so far, when states that look the same to both players count
    /// as one.
    #[getter]
    fn public_states_visited(&self) -> u64 {
        self.solver.public_states_visited()
    }

    /// How many chips per hand a perfect opponent wins, on average over both
    /// seats. 0.0 is perfect play.
    fn exploitability(&self, py: Python<'_>) -> PyResult<f64> {
        let solver = self.solver.as_ref();
        py.detach(|| solver.exploitability())
            .map_err(PyErrors::to_py_err)
    }

    /// The average strategy: for each info set, how often to take each action.
    ///
    /// A key is the player's card, then the actions so far. In Kuhn it is the
    /// text of a `KuhnInfoSet`, such as "K[Bet]". Leduc has a space, and goes on
    /// after the public card, such as "K [Check, Check] Q []".
    fn strategy<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let solver = self.solver.as_ref();
        let rows = py.detach(|| solver.rows()).map_err(PyErrors::to_py_err)?;
        let strategy = PyDict::new(py);
        for (info_set, row) in rows {
            let actions = PyDict::new(py);
            for (action, prob) in row {
                actions.set_item(action, prob)?;
            }
            strategy.set_item(info_set, actions)?;
        }
        Ok(strategy)
    }

    /// Run to each iteration count in turn, and measure there.
    ///
    /// The counts are totals. Raises ValueError if one is already past.
    fn at_iterations(
        &mut self,
        py: Python<'_>,
        checkpoints: Vec<u64>,
    ) -> PyResult<Vec<ConvergencePoint>> {
        self.measure(py, move |solver| solver.at_iterations(&checkpoints))
    }

    /// Run until `states_visited` reaches each budget, and measure there. Use it
    /// to compare solvers at equal work.
    fn at_states(&mut self, py: Python<'_>, budgets: Vec<u64>) -> PyResult<Vec<ConvergencePoint>> {
        self.measure(py, move |solver| solver.at_states(&budgets))
    }

    /// Like `at_states()`, but by `public_states_visited`.
    fn at_public_states(
        &mut self,
        py: Python<'_>,
        budgets: Vec<u64>,
    ) -> PyResult<Vec<ConvergencePoint>> {
        self.measure(py, move |solver| solver.at_public_states(&budgets))
    }

    fn __repr__(&self) -> String {
        format!(
            "TabularSolver.{}(iteration={})",
            self.kind,
            self.solver.iteration()
        )
    }
}

/// How good a `TabularSolver` was at one point, and what it cost to get there.
#[pyclass(frozen, skip_from_py_object, name = "ConvergencePoint")]
pub struct ConvergencePoint(PkConvergencePoint);

#[pymethods]
impl ConvergencePoint {
    #[getter]
    fn iterations(&self) -> u64 {
        self.0.iterations
    }

    #[getter]
    fn states_visited(&self) -> u64 {
        self.0.states_visited
    }

    #[getter]
    fn public_states_visited(&self) -> u64 {
        self.0.public_states_visited
    }

    /// Chips per hand lost to a perfect opponent. 0.0 is perfect play.
    #[getter]
    fn exploitability(&self) -> f64 {
        self.0.gap.exploitability
    }

    fn __repr__(&self) -> String {
        format!(
            "ConvergencePoint(iterations={}, states_visited={}, exploitability={:.6})",
            self.0.iterations, self.0.states_visited, self.0.gap.exploitability
        )
    }
}

/// Registers this file's classes with the Python module.
pub struct TabularBindings;

impl TabularBindings {
    pub(crate) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add_class::<KuhnGame>()?;
        m.add_class::<LeducGame>()?;
        m.add_class::<TabularSolver>()?;
        m.add_class::<ConvergencePoint>()?;
        Ok(())
    }
}
