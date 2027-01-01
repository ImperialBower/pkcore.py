//! Bindings for pkcore's analysis::equity module: equity for 2 to 10 players.

use crate::{Board, Cards, Combos, PyErrors, Two};
use pkcore::analysis::equity::{
    EquityOptions, EquityReport as PkEquityReport, EquityRequest as PkEquityRequest, Method,
    PlayerEquity as PkPlayerEquity, PlayerSpec,
};
use pkcore::arrays::two::Two as PkTwo;
use pyo3::prelude::*;

/// What a caller can pass for a player whose cards are not unknown.
#[derive(FromPyObject)]
enum Holding {
    Hand(Two),
    Range(Combos),
}

/// An equity question for 2 to 10 players.
///
/// Each player is a `Two` (known cards), a `Combos` (a range) or `None`
/// (unknown cards).
///
/// Examples:
///     >>> from pkcore import EquityRequest, Two, Combos, Board
///     >>> players = [Two.parse("As Ah"), Combos.parse("QQ+"), None]
///     >>> report = EquityRequest(players, board=Board.parse("2c 7d 9h"), seed=1).compute()
///     >>> len(report.players)
///     3
#[pyclass(frozen, skip_from_py_object, name = "EquityRequest")]
pub struct EquityRequest(PkEquityRequest);

#[pymethods]
impl EquityRequest {
    /// Create a request.
    ///
    /// `board` has 0, 3, 4 or 5 cards. `dead` holds cards that are out of play,
    /// such as folded or burnt cards.
    ///
    /// The answer is exact if every hand is known and there are at most
    /// `exact_threshold` runouts (default 100000). If not, it is an estimate
    /// from `max_samples` random deals (default 25000, good to about one
    /// percentage point). Give a `seed` to get the same estimate every time.
    #[new]
    #[pyo3(signature = (players, *, board=None, dead=None, exact_threshold=None, max_samples=None, seed=None))]
    fn new(
        players: Vec<Option<Holding>>,
        board: Option<&Board>,
        dead: Option<&Cards>,
        exact_threshold: Option<u64>,
        max_samples: Option<u64>,
        seed: Option<u64>,
    ) -> PyResult<Self> {
        let players = players
            .into_iter()
            .map(|player| match player {
                Some(Holding::Hand(two)) => PkTwo::new(two.0.first(), two.0.second())
                    .map(PlayerSpec::Exact)
                    .map_err(PyErrors::to_py_err),
                Some(Holding::Range(combos)) => Ok(PlayerSpec::Range(combos.0)),
                None => Ok(PlayerSpec::Random),
            })
            .collect::<PyResult<Vec<_>>>()?;
        let defaults = EquityOptions::default();
        let mut request = PkEquityRequest::new(players);
        request.opts = EquityOptions {
            exact_threshold: exact_threshold.unwrap_or(defaults.exact_threshold),
            max_samples: max_samples.unwrap_or(defaults.max_samples),
            seed,
        };
        if let Some(board) = board {
            request.board = board.0;
        }
        if let Some(dead) = dead {
            request = request.with_dead(dead.0.clone());
        }
        Ok(EquityRequest(request))
    }

    /// Work out the equity. Other Python threads can run while it does.
    ///
    /// Raises ValueError if the request cannot be dealt: fewer than 2 or more
    /// than 10 players, a card used twice, a board with 1 or 2 cards, or a range
    /// with no hand left.
    fn compute(&self, py: Python<'_>) -> PyResult<EquityReport> {
        py.detach(|| self.0.compute())
            .map(EquityReport)
            .map_err(PyErrors::to_py_err)
    }

    fn __repr__(&self) -> String {
        format!("EquityRequest(players={})", self.0.players.len())
    }
}

/// The answer to an `EquityRequest`.
#[pyclass(frozen, skip_from_py_object, name = "EquityReport")]
pub struct EquityReport(PkEquityReport);

#[pymethods]
impl EquityReport {
    /// One `PlayerEquity` per player, in the order of the request.
    #[getter]
    fn players(&self) -> Vec<PlayerEquity> {
        self.0.players.iter().copied().map(PlayerEquity).collect()
    }

    /// "Exact" if every runout was counted, "MonteCarlo" if it is an estimate.
    #[getter]
    fn method(&self) -> &'static str {
        match self.0.method {
            Method::Exact => "Exact",
            Method::MonteCarlo => "MonteCarlo",
            Method::Hup => "Hup",
        }
    }

    /// The number of runouts counted or deals sampled.
    #[getter]
    fn samples(&self) -> u64 {
        self.0.samples
    }

    fn __repr__(&self) -> String {
        format!(
            "EquityReport(players={}, method='{}', samples={})",
            self.0.players.len(),
            self.method(),
            self.0.samples
        )
    }
}

/// The equity of one player. All fractions go from 0.0 to 1.0.
#[pyclass(frozen, skip_from_py_object, name = "PlayerEquity")]
pub struct PlayerEquity(PkPlayerEquity);

#[pymethods]
impl PlayerEquity {
    /// The chance to win the whole pot.
    #[getter]
    fn win(&self) -> f64 {
        self.0.win
    }

    /// The chance to split the pot.
    #[getter]
    fn tie(&self) -> f64 {
        self.0.tie
    }

    /// The player's average share of the pot, split pots included.
    #[getter]
    fn equity(&self) -> f64 {
        self.0.equity
    }

    /// The number of deals won alone.
    #[getter]
    fn wins(&self) -> u64 {
        self.0.wins
    }

    /// The number of deals tied.
    #[getter]
    fn ties(&self) -> u64 {
        self.0.ties
    }

    fn __repr__(&self) -> String {
        format!(
            "PlayerEquity(equity={:.4}, win={:.4}, tie={:.4})",
            self.0.equity, self.0.win, self.0.tie
        )
    }
}

/// Registers this file's classes with the Python module.
pub struct EquityBindings;

impl EquityBindings {
    pub(crate) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add_class::<EquityRequest>()?;
        m.add_class::<EquityReport>()?;
        m.add_class::<PlayerEquity>()?;
        Ok(())
    }
}
