# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- `Resultado` contract with nature (observed/estimated/inferred), uncertainty bounds, denominator and suppression rules.
- Execution manifest linking input/output file hashes, parameters, dependency versions and Git commit.
- Mosaico-SUS 0.10.2 adapter for life expectancy at birth, with Poisson uncertainty interval.
- Integration regression test against EXPVIDA published values for São Paulo, 2022–2024, by sex.
- Aggregated public reference fixtures and documentation of validation scope and limitations.

### Fixed
- CI lint failure (ruff B008) in the CLI; arguments now use `Annotated`.

## [0.1.0] - 2026-12-04

### Added
- Initial project structure and Python package metadata.
- Initial domain contracts for territories, sources, indicators, and executions.
- Command-line entry point and development configuration.
