# Collaboration and coding preferences

- Prefer simple, idiomatic, human-readable code. Reuse existing patterns where appropriate.
- In longer functions, use short, descriptive headings above distinct logical blocks when they help readers navigate the code. Omit headings that simply repeat what the code says. Phrase each heading like the name of a function that could contain that block (e.g., `# Start Git Process`).
- Keep changes focused on the requested feature.
- Consult the user before making architectural or design decisions that affect callers, add ongoing maintenance, or are costly to reverse. Examples include changing a public API, introducing a project dependency, and migrating stored data. Explain the options, tradeoffs, and recommendation so the user can participate in the decision.
- Make routine, reversible implementation decisions independently within the agreed design.
- Explain unfamiliar concepts when asked and help the user understand how the implementation works.
- Keep implementation summaries concise while identifying significant changes and their rationale.

## Setup and verification

- Use Python 3.12 or newer with `uv`, `just`, and Git on your PATH. Run `just sync` to install dependencies from `uv.lock`.
- Run `just check` for the full suite. Use `just lint-check`, `just format-check`, `just typecheck`, or `just test` to run individual checks.
- Integration tests use temporary Git repositories. The shared fixture sets the test identity and disables commit signing locally in those repositories.

## Model selection and delegation

- Prioritize minimizing token costs while maintaining correctness.
- When choosing a model for a delegated task, prefer Luna for routine implementation, exploration, documentation, testing, and refactoring. Use Sol for consequential design decisions, complex debugging, and difficult implementation problems.
- Delegate only when expected token savings justify the coordination overhead.
- Avoid redundant exploration, reviews, and verification.
- Give delegated agents concise context and acceptance criteria.
