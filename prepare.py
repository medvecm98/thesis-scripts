#!/usr/bin/env python3

import argparse
import shutil
import subprocess
from pathlib import Path
import sys

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------

# Directories to manage (comment in/out as needed)
VENV_DIRS = [
    "venv-native-dsl",
    "venv-native-manual",
    "venv-jvm",
]

current_dir = str(Path.cwd())
# Creation commands per directory (executed in order)
CREATE_COMMANDS = {
    "venv-native-dsl": [
        current_dir + "/graalpy-utils/graalpython/mxbuild/linux-amd64/GRAALPY_NATIVE_STANDALONE/bin/graalpy -m venv venv-native-dsl",
        current_dir + "/venv-native-dsl/bin/pip install pyperf",
    ],
    "venv-native-manual": [
        current_dir + "/graalpy-utils/graalpython-manual/mxbuild/linux-amd64/GRAALPY_NATIVE_STANDALONE/bin/graalpy -m venv venv-native-manual",
        current_dir + "/venv-native-manual/bin/pip install pyperf",
    ],
    "venv-jvm": [
        current_dir + "/graalpy-utils/graalpython-jvm/mxbuild/linux-amd64/GRAALPY_JVM_STANDALONE/bin/graalpy -m venv venv-jvm",
        current_dir + "/venv-jvm/bin/pip install pyperf",
    ],
}

# ------------------------------------------------------------
# LOGIC
# ------------------------------------------------------------

def run_bash(cmd: str):
    print(f"→ {cmd}")
    result = subprocess.run(cmd, shell=True, executable="/bin/bash")
    if result.returncode != 0:
        print(f"✗ Command failed: {cmd}", file=sys.stderr)
        sys.exit(result.returncode)

def run_command_list(commands: list[str]):
    for cmd in commands:
        run_bash(cmd)

def prompt_keep_or_renew(dir_name: str) -> str:
    while True:
        choice = input(
            f"Directory '{dir_name}' exists. "
            "[k]eep / [r]enew? "
        ).strip().lower()

        if choice in ("k", "keep"):
            return "keep"
        if choice in ("r", "renew"):
            return "renew"

        print("Please enter 'k' or 'r'.")

def renew_directory(path: Path, name: str):
    print(f"✗ Removing {name}")
    shutil.rmtree(path)
    create_directory(name)

def create_directory(name: str):
    commands = CREATE_COMMANDS.get(name)
    if not commands:
        print(f"No creation commands defined for {name}", file=sys.stderr)
        sys.exit(1)

    print(f"+ Creating {name}")
    run_command_list(commands)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--renew-all",
        action="store_true",
        help="Automatically renew all existing directories",
    )
    parser.add_argument(
        "--keep-all",
        action="store_true",
        help="Automatically keep all existing directories",
    )

    args = parser.parse_args()

    if args.renew_all and args.keep_all:
        print("Cannot use --renew-all and --keep-all together", file=sys.stderr)
        sys.exit(1)

    for name in VENV_DIRS:
        path = Path(name)

        if path.exists():
            if args.renew_all:
                renew_directory(path, name)
            elif args.keep_all:
                print(f"✓ Keeping {name}")
            else:
                action = prompt_keep_or_renew(name)
                if action == "renew":
                    renew_directory(path, name)
                else:
                    print(f"✓ Keeping {name}")
        else:
            create_directory(name)

    print("\n✓ Done")

if __name__ == "__main__":
    main()
