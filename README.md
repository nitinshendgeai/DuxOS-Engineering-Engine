# DuxOS Engineering Engine

A local-first, technology-independent engineering CLI for indexing and understanding multiple DuxOS application repositories. The framework is designed to reduce repeated repository discovery and provide narrowly scoped context to developer tools such as Claude Code.

## Design principles

- **Local-first:** scanning, hashing, stack detection and index maintenance run locally without LLM/API calls.
- **Multi-application:** each application has an independent profile and index.
- **Minimal context:** Phase 1 stores file metadata only, never copies of source files; module relationships are planned for Phase 2.
- **Safe by default:** exclude secrets, credentials, generated output and dependency directories.
- **Incremental:** compare file hashes to identify additions, modifications and deletions.
- **Human-controlled changes:** this framework initially reads application repositories only; it does not edit, commit or deploy them.

## Phase 1: Repository intelligence

Phase 1 delivers:
1. A deterministic repository scanner.
2. Basic technology-stack detection.
3. A local JSON index with file paths, sizes and SHA-256 hashes.
4. hash-based change reporting (added, modified, deleted and unchanged files).
5. A CLI for scanning, status and repository inspection.
6. Tests for scanning, exclusions, indexing and change detection.

The initial implementation uses only the Python standard library. Python 3.11 or newer is required.

## Planned CLI

```bash
duxos scan --app society --root /path/to/AR_SOCIETY_APP
duxos status --app society
duxos inspect --app society
duxos scan --app haul-ledger --root /path/to/haul-ledger
```

Indexes are stored locally under `.duxos-engine/index/` by default and must not be committed. Use `--index-dir` to choose another local location.

## Safety boundaries

- The scanner does not execute code from scanned repositories.
- It does not read or persist file contents in the index.
- Secret-like files and common secret-bearing paths are excluded before hashing.
- Symlinks are not followed.
- Scanned application repositories are read-only.
- Index files may contain local absolute paths; keep them local and out of Git.

## Roadmap

- **Phase 1:** Repository scanner, local index, stack detection and CLI.
- **Phase 2:** Module discovery and dependency mapping.
- **Phase 3:** Task classification and focused context generation.
- **Phase 4:** Claude Code task handoff and execution workflow.
- **Phase 5:** Test selection, diff review and release validation.
- **Phase 6:** Optional engineering dashboard.

See [docs/PHASE_1_PLAN.md](docs/PHASE_1_PLAN.md) for the implementation plan.
