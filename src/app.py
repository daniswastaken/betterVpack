"""
Main interactive shell — the core loop of Vpack.
"""
import shutil

from src import ui
from src.commands import create, pack, commit, backup, clean


COMMANDS = [
    ("create",  "Create a new Bedrock addon pack (guided wizard)"),
    ("pack",    "Package a project into .mcpack or .mcaddon"),
    ("commit",  "Stage, commit, and push changes with git"),
    ("backup",  "Create a timestamped backup of a project"),
    ("clean",   "Purge all saved backups"),
    ("status",  "Check system requirements"),
    ("clear",   "Clear the terminal screen"),
    ("help",    "Show this help message"),
    ("exit",    "Exit Vpack"),
]


def _show_help():
    """
    Renders the dynamic help table using the TUI grid system.
    Relies on pre-defined COMMANDS tuple to maintain order and consistent formatting
    across the CLI without hardcoding spacing logic.
    """
    ui.header("Available Commands")
    ui.show_command_table(COMMANDS)
    print()


def _show_shortcuts():
    """
    Exposes supported keyboard intercepts.
    Note: Standard Windows CMD/PS buffers cannot easily trap Esc or arrow keys 
    without the keyboard/msvcrt module, so we stick to native signals like SIGINT (Ctrl+C).
    """
    shortcuts = [
        ("?", "Show this shortcuts message"),
        ("Ctrl+C", "Cancel the current command (e.g. during create wizard)")
    ]
    ui.header("Keyboard Shortcuts")
    ui.show_command_table(shortcuts)
    print()


def _check_status():
    """
    Validates the local environment dependencies (Python, Git).
    Crucial for ensuring the commit and pack commands won't fail midway due to missing
    system PATH executables. Fails gracefully if binaries are absent.
    """
    ui.header("System Status")

    # Python
    if shutil.which("python") or shutil.which("python3"):
        ui.success("Python — found")
    else:
        ui.error("Python — not found!")

    # Git
    if shutil.which("git"):
        ui.success("Git    — found")
    else:
        ui.warn("Git    — not found (needed for 'commit' command)")

    print()


def start():
    """
    Main REPL loop. Dispatches commands while maintaining the TUI layout.
    Catches CancelCommand natively to allow graceful aborts (Ctrl+C) during long-running
    wizard workflows without blowing up the shell or losing the terminal scroll region.
    """
    ui.setup_tui()

    while True:
        cmd = ui.prompt_shell().lower()

        if not cmd:
            continue

        try:
            if cmd in ("exit", "quit", "q"):
                ui.info("Goodbye!")
                ui.reset_tui()
                break
            elif cmd == "?":
                _show_shortcuts()
            elif cmd == "help":
                _show_help()
            elif cmd == "create":
                create.run()
            elif cmd == "pack":
                pack.run()
            elif cmd == "commit":
                commit.run()
            elif cmd == "backup":
                backup.run()
            elif cmd == "clean":
                clean.run()
            elif cmd == "status":
                _check_status()
            elif cmd in ("clear", "cls"):
                ui.setup_tui()
            else:
                ui.warn(f"Unknown command: '{cmd}'. Type 'help' for available commands.")
        except (ui.CancelCommand, KeyboardInterrupt):
            print()
            ui.warn("Command cancelled.")
