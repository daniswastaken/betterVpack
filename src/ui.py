"""
Terminal UI helpers -- colors, banners, prompts, formatting.
Pure stdlib, no external dependencies.
"""
import io
import os
import sys
import shutil

# Force UTF-8 on Windows so box-drawing / emoji don't crash
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding="utf-8", errors="replace"
    )
    sys.stderr = io.TextIOWrapper(
        sys.stderr.buffer, encoding="utf-8", errors="replace"
    )

# ── ANSI Color Codes ──────────────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
ITALIC  = "\033[3m"

RED     = "\033[31m"
GREEN   = "\033[32m"
YELLOW  = "\033[33m"
BLUE    = "\033[34m"
MAGENTA = "\033[35m"
CYAN    = "\033[36m"
WHITE   = "\033[37m"

BG_RED     = "\033[41m"
BG_GREEN   = "\033[42m"
BG_BLUE    = "\033[44m"
BG_MAGENTA = "\033[45m"
BG_CYAN    = "\033[46m"

# -- Icons (ASCII-safe for Windows cp1252 compat) -----------------
ICON_SUCCESS = f"{GREEN}+{RESET}"
ICON_ERROR   = f"{RED}x{RESET}"
ICON_WARN    = f"{YELLOW}!{RESET}"
ICON_INFO    = f"{CYAN}>{RESET}"
ICON_ARROW   = f"{MAGENTA}>{RESET}"
ICON_PACK    = f"{CYAN}[pack]{RESET}"
ICON_FOLDER  = f"{YELLOW}[dir]{RESET}"
ICON_GIT     = f"{RED}[git]{RESET}"


def get_terminal_width():
    """
    Dynamically computes terminal width to ensure UI elements (like the chatbox
    and headers) don't wrap unexpectedly, causing layout breaks on resize.
    Falls back to 80 cols safely.
    """
    return shutil.get_terminal_size((80, 24)).columns


def clear_screen():
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def _apply_gradient(text):
    """Apply a pink-to-cyan horizontal gradient to the ASCII art."""
    lines = text.splitlines()
    if not lines:
        return text
    
    max_len = max(len(line) for line in lines)
    if max_len == 0:
        return text
        
    # Pink (255, 105, 180) to Cyan (0, 255, 255)
    r1, g1, b1 = 255, 105, 180
    r2, g2, b2 = 0, 255, 255
    
    result = []
    for line in lines:
        colored_line = ""
        for i, char in enumerate(line):
            # Calculate gradient ratio for this column
            ratio = i / max_len if max_len > 0 else 0
            
            # Interpolate colors
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            
            colored_line += f"\033[38;2;{r};{g};{b}m{char}"
        colored_line += f"{RESET}"
        result.append(colored_line)
        
    return "\n".join(result)


def _draw_banner(h, w):
    """
    Renders the responsive Vpack branding based on available vertical space.
    Calculates the exact line where the scrolling history should start so the
    Vpack logo remains anchored at the top of the viewport.
    """
    if h >= 28:
        # Full banner for tall terminals
        art = (
            "  ██        ██    ██  ██████    █████    ██████  ██    ██ \n"
            "    ██      ██    ██  ██   ██  ██   ██  ██       ██  ██   \n"
            "      ██    ██    ██  ██████   ███████  ██       ████     \n"
            "    ██       ██  ██   ██       ██   ██  ██       ██  ██   \n"
            "  ██           ██     ██       ██   ██   ██████  ██    ██ "
        )
        print(f"\n{_apply_gradient(art)}\n")
        scroll_start = 10
    else:
        # Mini banner for short terminals
        print(f"  {BOLD}{CYAN}> VPACK{RESET}\n")
        scroll_start = 5

    print(f"{DIM}{'─' * (w - 1)}{RESET}\n")
    
    return scroll_start


def separator(char="-", color=DIM):
    """
    Draws a full-width delimiter that dynamically bounds to the active terminal size.
    Prevents text bleed between logically distinct sections.
    """
    w = get_terminal_width()
    print(f"{color}{char * (w - 1)}{RESET}")


def header(text):
    """Print a section header."""
    print(f"\n  {BOLD}{CYAN}{text}{RESET}")
    separator()


def success(text):
    """Print a success message."""
    print(f"  {ICON_SUCCESS} {GREEN}{text}{RESET}")


def error(text):
    """Print an error message."""
    print(f"  {ICON_ERROR} {RED}{text}{RESET}")


def warn(text):
    """Print a warning message."""
    print(f"  {ICON_WARN} {YELLOW}{text}{RESET}")


class CancelCommand(Exception):
    """Raised when the user cancels a prompt via Ctrl+C."""
    pass


def info(text):
    """Print an info message."""
    print(f"  {ICON_INFO} {text}")


def step(text):
    """Print a step/action indicator."""
    print(f"  {ICON_ARROW} {text}")


def prompt(label, default=None):
    """
    Synchronous blocking input that safely intercepts SIGINT (Ctrl+C).
    Instead of allowing KeyboardInterrupt to crash the python interpreter, it raises
    our custom CancelCommand to cleanly unwind the stack back to the main loop.
    """
    if default is not None:
        hint = f" {DIM}({default}){RESET}"
    else:
        hint = ""
    
    try:
        value = input(f"  {BOLD}{CYAN}?{RESET} {label}{hint}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise CancelCommand()
    
    print(f"\033[{_scroll_end};1H\n", end="", flush=True)
    if value == "" and default is not None:
        return default
    return value


def prompt_confirm(label, default=True):
    """
    Ask the user a yes/no question. Returns True/False.
    """
    hint = "Y/n" if default else "y/N"
    try:
        value = input(f"  {BOLD}{CYAN}?{RESET} {label} {DIM}({hint}){RESET}: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        raise CancelCommand()
    
    print(f"\033[{_scroll_end};1H\n", end="", flush=True)
    if value == "":
        return default
    return value in ("y", "yes")


def prompt_choice(label, options, default=0):
    """
    Show a numbered menu and let the user pick.
    options: list of strings.
    default: index of the default choice (0-based).
    Returns the selected string.
    """
    print(f"\n  {BOLD}{CYAN}?{RESET} {label}")
    for i, opt in enumerate(options):
        marker = f"{CYAN}*{RESET}" if i == default else f"{DIM}o{RESET}"
        default_tag = f" {DIM}(default){RESET}" if i == default else ""
        print(f"    {marker} {BOLD}{i + 1}{RESET}. {opt}{default_tag}")
    
    try:
        print(f"  {DIM}Enter choice [1-{len(options)}]{RESET}: ", end="", flush=True)
        value = input("").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise CancelCommand()
    
    print(f"\033[{_scroll_end};1H\n", end="", flush=True)
    if value == "":
        return options[default]
    
    try:
        idx = int(value) - 1
        if 0 <= idx < len(options):
            return options[idx]
    except ValueError:
        pass
    
    warn(f"Invalid choice, using default: {options[default]}")
    return options[default]


def _get_workspace_name():
    """Get current working directory name for the status bar."""
    return os.path.basename(os.getcwd())


def _get_git_branch():
    """Get the current git branch name, or None."""
    import subprocess
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=2
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


# Module-level scroll region state
_scroll_start = 18
_scroll_end = 20


def setup_tui():
    """
    Bootstraps the ANSI scrolling environment. 
    By defining explicit \033[T;Br scroll regions, we lock the top banner in place 
    while isolating all command output to the middle chunk of the terminal window, 
    preventing the chatbox from being overwritten.
    """
    global _scroll_start, _scroll_end
    # Nuke the entire screen AND scrollback buffer to prevent history bleed
    print("\033[2J\033[3J\033[H", end="")
    
    h = shutil.get_terminal_size((80, 24)).lines
    w = get_terminal_width()
    
    _scroll_start = _draw_banner(h, w)
    
    # Set scroll region from below banner to above prompt
    _scroll_end = max(_scroll_start + 2, h - 9)
    print(f"\033[{_scroll_start};{_scroll_end}r", end="")
    
    # Move cursor to the bottom of the scroll region
    print(f"\033[{_scroll_end};1H", end="")


def enter_scroll():
    """
    Repositions the hardware cursor back into the active scrolling zone.
    Must be called after rendering the chatbox (which lives in the static bottom pane)
    so standard prints flow naturally into the history area.
    """
    print(f"\033[{_scroll_start};{_scroll_end}r", end="")
    print(f"\033[{_scroll_end};1H", end="")


def reset_tui():
    """
    Tears down the ANSI scroll margins before exit.
    Failing to reset this would leave the user's standard cmd/powershell permanently 
    windowed to the middle of the screen.
    """
    h = shutil.get_terminal_size((80, 24)).lines
    # Reset scroll margins and move cursor to the very bottom
    print(f"\033[r\033[{h};1H", end="")


def prompt_shell():
    """
    Renders the persistent chatbox interface at the bottom of the screen.
    Uses absolute positioning (\033[Y;XH) to paint the UI grid without shifting
    the terminal's native history buffer.
    """
    w = get_terminal_width()
    safe_w = w - 1  # Prevent scrollbar wrapping on Windows for text
    h = shutil.get_terminal_size((80, 24)).lines
    
    # Calculate the fixed prompt area (bottom 9 lines)
    prompt_row = max(16, h - 8)
    
    # ANSI clear to end of line
    clear_eol = "\033[K"
    
    # Row 1: ? for shortcuts (right-aligned)
    shortcuts = "? for shortcuts"
    gap0 = max(1, safe_w - len(shortcuts))
    r1 = f"\033[{prompt_row};1H{' ' * gap0}{DIM}{shortcuts}{RESET}"
    
    # Row 2: Separator line
    r2 = f"\033[{prompt_row + 1};1H{DIM}{'─' * safe_w}{RESET}"
    
    # Row 3: Top bar
    top_left = "Type 'help' for commands"
    r3 = f"\033[{prompt_row + 2};1H{DIM}{top_left}{RESET}"
    
    # Row 4: Top padding (lower half-block in grey foreground)
    # This draws a 0.5-line grey bar at the BOTTOM of this row
    r4 = f"\033[{prompt_row + 3};1H\033[38;5;237m{'▄' * w}{RESET}"
    
    # Row 5: Center text input (full grey background)
    bg = "\033[48;5;237m"
    r5_bg = f"\033[{prompt_row + 4};1H{bg}{' ' * w}{RESET}"
    
    # Row 6: Bottom padding (upper half-block in grey foreground)
    # This draws a 0.5-line grey bar at the TOP of this row
    r6 = f"\033[{prompt_row + 5};1H\033[38;5;237m{'▀' * w}{RESET}"
    
    # Row 7: Empty breathing line below the chatbox
    r7 = f"\033[{prompt_row + 6};1H{clear_eol}"
    
    # Row 8 & 9: Tabular status
    h1, v1 = "workspace (/directory)", os.getcwd()
    h2, v2 = "branch", _get_git_branch() or "none"
    h3, v3 = "status", "ready"
    h4, v4 = "/engine", "vpack-core"
    
    cw1 = int(safe_w * 0.40)
    cw2 = int(safe_w * 0.20)
    cw3 = int(safe_w * 0.20)
    cw4 = safe_w - cw1 - cw2 - cw3
    
    if len(v1) > cw1 - 2:
        v1 = "..." + v1[-(cw1 - 5):]
        
    r8 = f"\033[{prompt_row + 7};1H{DIM}{h1:<{cw1}}{h2:<{cw2}}{h3:<{cw3}}{h4:<{cw4}}{RESET}"
    
    v3_colored = f"{MAGENTA}{BOLD}{v3:<{cw3}}{RESET}"
    v4_colored = f"{WHITE}{BOLD}{v4:<{cw4}}{RESET}"
    r9 = f"\033[{prompt_row + 8};1H{WHITE}{BOLD}{v1:<{cw1}}{v2:<{cw2}}{RESET}{v3_colored}{v4_colored}"
    
    # Draw all rows WITHOUT newlines to prevent terminal scrolling bugs!
    for row in (r1, r2, r3, r4, r5_bg, r6, r7, r8, r9):
        print(f"{row}{clear_eol}", end="", flush=True)
    
    # Move cursor onto the text line of the input bar
    prefix = f"\033[{prompt_row + 4};1H{bg} {MAGENTA}{BOLD}>{RESET}{bg} "
    print(f"{prefix}", end="", flush=True)
    
    try:
        value = input("")
    except (EOFError, KeyboardInterrupt):
        value = "exit"
        print()
    finally:
        print(RESET, end="")
        
    # Re-activate scroll region and position cursor inside it
    enter_scroll()
    
    if value and value != "exit":
        print(f"{DIM}> {value}{RESET}")
        
    return value.strip()


def show_command_table(commands):
    """
    Display available commands in a clean table.
    commands: list of (name, description) tuples.
    """
    max_name = max(len(name) for name, _ in commands)
    for name, desc in commands:
        padding = " " * (max_name - len(name) + 2)
        print(f"    {BOLD}{CYAN}{name}{RESET}{padding}{DIM}{desc}{RESET}")
