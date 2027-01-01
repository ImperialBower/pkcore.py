//! Bindings for pkcore's bot module.

use pyo3::prelude::*;

/// Registers this file's classes with the Python module.
pub struct BotBindings;

impl BotBindings {
    pub(crate) fn register(_m: &Bound<'_, PyModule>) -> PyResult<()> {
        Ok(())
    }
}
