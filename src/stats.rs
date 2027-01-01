//! Bindings for pkcore's analysis::player_stats module.

use pyo3::prelude::*;

/// Registers this file's classes with the Python module.
pub struct StatsBindings;

impl StatsBindings {
    pub(crate) fn register(_m: &Bound<'_, PyModule>) -> PyResult<()> {
        Ok(())
    }
}
