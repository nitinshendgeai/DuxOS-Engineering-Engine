# Phase 1 — Repository Intelligence

## Goal

Create a safe, local-first foundation that can scan multiple DuxOS application repositories, detect technology hints, persist a compact metadata index, and report changes between scans. No LLM or external API is required.

## Confirmed application landscape

| Application | Known stack / evidence | Inspection status |
|---|---|---|
| DuxOS Society | Python 3.12, FastAPI, PostgreSQL, SQLAlchemy/Alembic, Flutter/Dart | Initial source and CI files inspected |
| Haul Ledger | Node.js, Express, PostgreSQL, Prisma; single-page frontend | README, package manifest and schema inspected |
| Dukaan Saathi | Planned TypeScript/React PWA, PostgreSQL direction | README inspected; implementation stack not yet verified |
| Tipper Management | Repository identified as `nitinshendgeai/tipper-management-system`, default branch `staging-release` | Source retrieval needs follow-up verification |

These are starting hints, not hardcoded assumptions. Detection must be derived from each local repository.

## Deliverables

1. Standard Python package and `duxos` console command.
2. Safe scanner that walks a repository without executing its code.
3. Exclusion rules for VCS directories, build outputs, dependencies, secrets and symlinks.
4. SHA-256 file metadata index; source file contents are never copied into the index.
5. Stack hints based on filenames and extensions.
6. Added/modified/deleted/unchanged comparison using hashes.
7. CLI commands: `scan`, `status`, and `inspect`.
8. Unit tests for scanner exclusions, stack hints and index change detection.

## Safety and privacy

- Do not read files matching secret-like names (including `.env*`, key stores, private keys and credential/token/secret names).
- Do not follow symlinks.
- Skip files larger than 10 MiB by default.
- Do not execute scripts, package managers, migrations, builds or tests in scanned repositories.
- Store indexes locally; they can contain absolute filesystem paths and must not be committed.
- Do not modify scanned application repositories.
- Treat detected stack names as hints, not proof of runtime configuration.

## Acceptance criteria

- [ ] Installable on Python 3.11+ with no runtime third-party dependencies.
- [ ] Scan Society and Haul Ledger from local checkouts.
- [ ] Detect Python, Flutter/Dart, Node.js, TypeScript, SQL/database, Docker and .NET hints where evidence exists.
- [ ] Persist deterministic file records (relative path, byte size, mtime, SHA-256 and suffix).
- [ ] Identify added, modified and deleted files after subsequent scans.
- [ ] Exclude secret-like files and common generated/dependency directories.
- [ ] Never follow symlinks or execute scanned code.
- [ ] Pass automated unit tests.
- [ ] Document CLI usage and local index location.

## Implementation sequence

1. Establish package metadata, CLI entry point and ignore rules.
2. Implement scanner and stack-hint detector.
3. Implement index persistence and hash-based comparison.
4. Implement CLI output and error handling.
5. Add tests and run them in a clean Python environment.
6. Review security exclusions, documentation and Git diff before merge.

## Explicitly deferred

Module-level semantic understanding, API/database relationship mapping, task classification, focused context generation, Claude Code integration, automatic test selection, commit automation and dashboard UI belong to later phases. Phase 1 should remain small, deterministic and easy to audit.
