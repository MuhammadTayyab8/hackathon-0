# AI Employee - Bronze Tier

Personal AI FTE (Full-Time Equivalent) System - Bronze Tier implementation.

## Setup

```bash
# Install dependencies
uv sync

# Activate virtual environment
source .venv/Scripts/activate  # Windows
source .venv/bin/activate      # Unix
```

## Usage

```bash
# Start file watcher
python src/file_watcher.py --vault ./vault --interval 30

# Start orchestrator
python src/orchestrator.py --vault ./vault --interval 60
```

## Documentation

- [What's in Bronze Tier](docs/bronze/whatsintier.md)
- [Testing Guide](docs/bronze/test.md)
