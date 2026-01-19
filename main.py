#!/usr/bin/env python3
"""
Agent Configuration Generator

Combines AGENTS.md (universal conventions) with target-specific content
to generate agent configuration files (CLAUDE.md, .cursorrules, etc.)

Structure:
    AGENTS.md           # Universal conventions (source of truth)
    targets/
        claude.md       # Target-specific content
        cursor.md       # Cursor-specific (optional)
        windsurf.md     # Windsurf-specific (optional)
    config.yaml         # Output paths (optional, has defaults)

Output: targets/claude.md + AGENTS.md → CLAUDE.md
"""

import argparse
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

# Package directory (where this script lives)
PACKAGE_DIR = Path(__file__).parent

# Source files (always relative to package)
AGENTS_MD = PACKAGE_DIR / "AGENTS.md"
TARGETS_DIR = PACKAGE_DIR / "targets"
CONFIG_FILE = PACKAGE_DIR / "config.yaml"

# Default target definitions (output paths resolved later)
DEFAULT_TARGETS = {
    "claude": {"output": "CLAUDE.md", "target_file": "claude.md"},
    "cursor": {"output": ".cursorrules", "target_file": "cursor.md"},
    "windsurf": {"output": ".windsurfrules", "target_file": "windsurf.md"},
}


def load_config() -> dict:
    """Load configuration from config.yaml if it exists."""
    if not CONFIG_FILE.exists():
        return {}

    if not HAS_YAML:
        print(f"Warning: PyYAML not installed, using defaults. Install with: pip install pyyaml")
        return {}

    with open(CONFIG_FILE) as f:
        return yaml.safe_load(f) or {}


def get_output_dir(config: dict) -> Path:
    """Get output directory from config, defaulting to two levels up."""
    output_dir = config.get("output_dir", "../..")

    # Resolve relative to config file location
    if not Path(output_dir).is_absolute():
        output_dir = (PACKAGE_DIR / output_dir).resolve()

    return Path(output_dir)


def get_targets(config: dict) -> dict:
    """Build targets dict with resolved output paths."""
    output_dir = get_output_dir(config)
    config_targets = config.get("targets", {})

    targets = {}
    for name, defaults in DEFAULT_TARGETS.items():
        # Get output filename from config or use default
        if name in config_targets and "output" in config_targets[name]:
            output_file = config_targets[name]["output"]
        else:
            output_file = defaults["output"]

        targets[name] = {
            "output": output_dir / output_file,
            "target_file": defaults["target_file"],
        }

    return targets


def read_file(path: Path) -> str:
    """Read file contents, return empty string if not found."""
    if path.exists():
        return path.read_text()
    return ""


def generate_config(target: str, targets: dict) -> str:
    """Generate configuration for a specific target.

    Combines: target-specific content + AGENTS.md (universal conventions)
    """
    if target not in targets:
        raise ValueError(f"Unknown target: {target}. Available: {list(targets.keys())}")

    # Read universal conventions from AGENTS.md
    agents_content = read_file(AGENTS_MD)
    if not agents_content:
        raise FileNotFoundError(f"AGENTS.md not found at {AGENTS_MD}")

    # Read target-specific content
    target_file = TARGETS_DIR / targets[target]["target_file"]
    target_content = read_file(target_file)

    # Combine: target-specific first, then universal conventions
    combined = ""
    if target_content.strip():
        combined = target_content.strip()
        combined += "\n\n---\n\n"
    combined += agents_content.strip()
    combined += "\n"

    return combined


def write_config(target: str, content: str, targets: dict) -> Path:
    """Write generated config to output file."""
    output_path = targets[target]["output"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content)
    return output_path


def main():
    # Load configuration
    config = load_config()
    targets = get_targets(config)

    parser = argparse.ArgumentParser(
        description="Generate agent configuration files from AGENTS.md + target-specific content"
    )
    parser.add_argument(
        "--target",
        "-t",
        choices=list(targets.keys()),
        help="Generate config for specific target only",
    )
    parser.add_argument(
        "--dry-run",
        "-n",
        action="store_true",
        help="Print output instead of writing files",
    )
    parser.add_argument(
        "--list",
        "-l",
        action="store_true",
        help="List available targets and their status",
    )
    parser.add_argument(
        "--diff",
        "-d",
        action="store_true",
        help="Show what would change (requires diff command)",
    )
    args = parser.parse_args()

    if args.list:
        print("Available targets:")
        for name, info in targets.items():
            target_file = TARGETS_DIR / info["target_file"]
            status = "✓" if target_file.exists() else "✗ (no target file)"
            print(f"  {name}: {info['output']} {status}")
        print(f"\nSource: {AGENTS_MD}")
        print(f"Config: {CONFIG_FILE} {'(loaded)' if config else '(using defaults)'}")
        return

    target_list = [args.target] if args.target else list(targets.keys())

    for target in target_list:
        target_file = TARGETS_DIR / targets[target]["target_file"]
        if not target_file.exists():
            print(f"Skipping {target}: no target file at {target_file}")
            continue

        content = generate_config(target, targets)

        if args.dry_run:
            print(f"=== {target} → {targets[target]['output']} ===")
            print(content)
            print()
        elif args.diff:
            import subprocess
            import tempfile
            output_path = targets[target]["output"]
            if output_path.exists():
                with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
                    f.write(content)
                    temp_path = f.name
                result = subprocess.run(
                    ['diff', '-u', str(output_path), temp_path],
                    capture_output=True, text=True
                )
                if result.stdout:
                    print(f"=== Changes for {target} ===")
                    print(result.stdout)
                else:
                    print(f"{target}: no changes")
                Path(temp_path).unlink()
            else:
                print(f"{target}: would create new file")
        else:
            output_path = write_config(target, content, targets)
            print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()
