"""
Abstracts standard version control workflows.
Wraps git subprocess commands (add, commit, push) into a single macro command
to save the user from context-switching out of the Vpack TUI during fast iteration.
"""
import shutil
import pathlib
import subprocess
from src import ui

def run():
    ui.header("Git Commit & Push")
    
    if not shutil.which("git"):
        ui.error("Git is not installed or not found in PATH!")
        return
        
    input_path = ui.prompt("Path to add", default=".")
    if not input_path: return
    
    repo = ui.prompt("Repository remote/branch (e.g. origin main)", default="origin main")
    if not repo: return
    
    parts = repo.split()
    remote = parts[0] if len(parts) > 0 else "origin"
    branch = parts[1] if len(parts) > 1 else "main"
    
    if not pathlib.Path(".git").exists():
        if ui.prompt_confirm("Initialize new Git Repository?", default=True):
            subprocess.run(["git", "init"], check=True)
            ui.success("Initialized a new Git Repository.")
        else:
            return
            
    try:
        ui.step(f"Adding {input_path}...")
        subprocess.run(["git", "add", input_path], check=True)
        
        ui.step("Committing...")
        subprocess.run(["git", "commit", "-m", "Update Repository from Vpack"], check=True)
        
        ui.step(f"Pushing to {remote} {branch}...")
        subprocess.run(["git", "push", remote, branch], check=True)
        
        ui.success(f"Changes committed and pushed successfully.")
    except subprocess.CalledProcessError:
        ui.error(f"Git command failed.")
