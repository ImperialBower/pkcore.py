//! Bindings for pkcore's hand_history module.

use pyo3::prelude::*;

/// Registers this file's classes with the Python module.
pub struct HandHistoryBindings;

impl HandHistoryBindings {
    pub(crate) fn register(_m: &Bound<'_, PyModule>) -> PyResult<()> {
        Ok(())
    }
}
