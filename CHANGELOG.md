# Changelog

All notable changes to ModelSEED Templates will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- Fourteen reactions restricted from reversible to forward in the Archaea, GramNeg and GramPos templates of v5.0, v6.0 and
  v7.0: nine hydrolases (rxn00007, rxn00131, rxn00232, rxn00362, rxn00697, rxn00797, rxn00940, rxn01375, rxn02154), four
  redox reactions (rxn00749, rxn08166, rxn13647, rxn13648) and the glucose-6-phosphate:phosphate antiporter (rxn05563).
  Run backwards, 13 of them closed ATP-generating loops in gapfilled models; rxn00131 is the same chemistry as rxn00362.
  `validation/apply_gapfill_loop_directions.py`; `validation/gapfill_loop_directions/`.
- Twelve more reactions restricted from reversible to forward in the same templates: the fructose-6-phosphate, glucose-1-phosphate and
  mannose-6-phosphate:phosphate antiporters (rxn05554, rxn05562, rxn08879), L-aspartate oxidase with other electron acceptors
  (rxn05227, rxn08167, rxn08168, rxn13760, rxn13761), and the oxidation of D-lactate, L-lactate, thiosulfate and tetrathionate with
  cytochrome c (rxn00146, rxn00145, rxn48583, rxn48586). Run backwards, each can close an ATP-generating loop, and gapfilled models
  used the last four as free electron sinks. `validation/gapfill_loop_directions/FOLLOW_UP.md`.

## [6.0.0] - 2025-06-18

### Added
- New versioned repository structure for better release management
- Enhanced Archaea template (V6) with improved metabolic coverage
- Updated Core metabolism template (V5.2) with refined reaction set
- Updated Gram-negative template (V6) with enhanced pathway representation
- Updated Gram-positive template (V6) with improved organism-specific reactions
- Organized biomass formulations by template version
- Comprehensive documentation for repository structure

### Changed
- Repository restructured with version-specific directories (`v6.0/`, `v5.0/`, `legacy/`)
- Legacy templates moved to dedicated `legacy/` directory
- Biomass formulations organized by version for better compatibility tracking
- Updated README with new repository structure and v6.0 release information

### Fixed
- Improved template organization for easier version management
- Better separation of current vs legacy content

### Notes
- This release coincides with ModelSEED v2 manuscript submission for publication
- All v6.0 templates maintain backward compatibility with v5.0 where applicable

## [5.0.0] - 2023-09-01

### Added
- Templates used in "ModelSEED v2: High-throughput genome-scale metabolic model reconstruction with enhanced energy biosynthesis pathway prediction" pre-print
- Introduction of Archaea template (V5)
- Updated core metabolism model template
- Updated gram-negative template
- Updated gram-positive template
- Biomass objective function updated to represent DNA, RNA, and Protein compounds instead of individual metabolites
- Corresponding DNA, RNA, and Protein synthesis reactions added to templates
- Reaction drains now represented in templates

### Changed
- Enhanced biomass formulations with compound-level representations
- Improved reaction coverage across all template types

### Reference
- Pre-print: https://www.biorxiv.org/content/10.1101/2023.10.04.556561v1.abstract

## [4.0.0] - 2021-02-01

### Added
- Introduction of core metabolism template
- Updated RAST functional role mappings to reactions to match RAST's latest release

### Deprecated
- Legacy templates retired (moved to legacy directory in v6.0.0)

### Changed
- Significant updates to reaction mappings and functional roles
- Enhanced template accuracy and coverage

---

## Version Compatibility Guide

- **v6.0**: Latest release with enhanced templates and improved organization
- **v5.0**: Stable release used in ModelSEED v2 publication
- **Legacy**: Historical templates (pre-v5.0) maintained for archival purposes

For detailed version-specific changes, see individual changelog files in the `ChangeLogs/` directory.