# List available commands
default:
    @just --list --unsorted

# Install project dependencies
sync:
    uv sync --locked

# Launch the application
run:
    uv run eyegitness

# Check for linting issues
lint-check:
    uv run ruff check .

# Automatically fix linting issues
lint:
    uv run ruff check --fix .

# Verify formatting
format-check:
    uv run ruff format --check .

# Format source code
format:
    uv run ruff format .

# Check Python types
typecheck:
    uv run mypy src

# Run automated tests
test:
    uv run pytest

# Run all quality checks
check: lint-check format-check typecheck test

# Build the Python package
build:
    uv build
