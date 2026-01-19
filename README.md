# Agent Config Generator

Generate agent CLI configuration files from a single source of truth.

## Purpose

Different AI coding agents (Claude Code, Cursor, Windsurf) each have their own config file format. This tool maintains a single `AGENTS.md` with universal conventions and combines it with target-specific content to generate each agent's config file.

## Quick Start

```bash
# Generate all agent configs
python main.py

# Generate specific target
python main.py -t claude

# Preview without writing
python main.py --dry-run

# Show what would change
python main.py --diff

# List available targets
python main.py --list
```

## Structure

```
agent-config-generator/
├── main.py           # Generator script
├── config.yaml       # Output paths (optional)
├── AGENTS.md         # Universal conventions (source of truth)
└── targets/
    ├── claude.md     # Claude Code specific content
    ├── cursor.md     # Cursor specific (optional)
    └── windsurf.md   # Windsurf specific (optional)
```

## How It Works

For each target, the generator:
1. Reads target-specific content from `targets/{target}.md`
2. Reads universal conventions from `AGENTS.md`
3. Combines them: target content first, then conventions
4. Writes to output file (e.g., `CLAUDE.md`)

## Configuration

Output paths are configured in `config.yaml`:

```yaml
# Base directory for outputs (relative to this file)
output_dir: ../..

# Target-specific output filenames
targets:
  claude:
    output: CLAUDE.md
  cursor:
    output: .cursorrules
  windsurf:
    output: .windsurfrules
```

If no `config.yaml` exists, defaults to outputting files two directories up.

## Adding a New Target

1. Create `targets/newtarget.md` with target-specific instructions
2. Add entry to `DEFAULT_TARGETS` in `main.py`:
   ```python
   "newtarget": {"output": ".newtargetrules", "target_file": "newtarget.md"},
   ```
3. Optionally add to `config.yaml` if you need a different output path
4. Run `python main.py -t newtarget`

## Requirements

- Python 3.8+
- PyYAML (optional, for config.yaml support)

## License

MIT
