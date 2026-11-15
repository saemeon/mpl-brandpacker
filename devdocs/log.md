# Log

Append-only. Format: `## [YYYY-MM-DD] decision|done|finding|revisit | title`.

## [2026-11-15] decision | Migrated to the toolkit conventions
Done with `/project-setup migrate` (toolkit spec §7, §8, §12). Labels: `hub: toolkit`, `kind: library`, `stage: alpha`, `naming reference: matplotlib`. New: CLAUDE.md, ROADMAP.md, `devdocs/log.md`, `devdocs/memory.md`, `.claude/settings.json` with `autoMemoryEnabled: false`.
Python: `requires-python >=3.10` stays (public library); `.python-version` 3.13 for development (owner decision 2026-11-15: the 3.13 pin is for projects only).
New `MANIFEST.in` keeps CLAUDE.md, ROADMAP.md, `.python-version`, `devdocs/` and `.claude/` out of the sdist (setuptools-scm adds every tracked file otherwise). Public repo: these files are committed (owner decision 2026-11-15).
Kept: CONTRIBUTING.md and CHANGELOG.md (pytemplate), `docs/` (published). Dropped: nothing. No auto-memory folder existed.
Not part of this migration: tooling to spec §9 (one toolkit item for all repos).
