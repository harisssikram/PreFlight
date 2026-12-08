//! Deterministic provider simulators for local and CI Preflight validation.
//!
//! The crate is intentionally standalone: it behaves like a provider upstream
//! that Preflight can proxy to, but it never calls a real LLM service.

#![forbid(unsafe_code)]

pub mod application;
pub mod config;
pub mod domain;
pub mod presentation;

pub use application::Simulator;
pub use config::{load_config, SimulatorConfig};
pub use domain::{ProviderPath, SimulatedResponse};
pub use presentation::build_app;
