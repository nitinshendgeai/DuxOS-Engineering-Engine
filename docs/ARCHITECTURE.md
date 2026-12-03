# Architecture

## Phase 1 data flow

```text
Local application repository
        |
        v
Safe scanner (read-only; no code execution)
        |
        +--> file metadata + SHA-256
        |
        +--> filename/extension stack hints
        |
        v
Local JSON index (.duxos-engine/index/<app>.json)
        |
        v
Hash comparison: added / modified / deleted / unchanged
        |
        v
CLI JSON summary
```

## Package boundaries

- `scanner.py`: filesystem traversal, exclusions, hashing and stack hints.
- `models.py`: serializable scan records.
- `indexer.py`: local index persistence and change comparison.
- `cli.py`: argument parsing and user-facing commands.

## Index contract

Each index contains a schema version, app identifier, absolute root path, UTC scan timestamp, stack hints, exclusion counts and file records. Each file record contains only a relative path, byte size, modification timestamp, SHA-256 digest and suffix.

The index intentionally does not contain source code, environment values or file contents. It is local operational metadata and should remain outside application repositories and source control.

## Future extension points

- Module discovery and dependency graph.
- Language-specific parsers behind adapters.
- Task-to-module classification.
- Context selection with explicit token budgets.
- Claude Code handoff.
- Test impact analysis and review gates.
