# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- `Resultado` contract with nature (observed/estimated/inferred), uncertainty bounds, denominator and suppression rules.
- Execution manifest linking input/output file hashes, parameters, dependency versions and Git commit.

### Fixed
- CI lint failure (ruff B008) in the CLI; arguments now use `Annotated`.

## [0.1.0] - 2026-12-04

### Added
- Initial project structure and Python package metadata.
- Initial domain contracts for territories, sources, indicators, and executions.
- Command-line entry point and development configuration.
