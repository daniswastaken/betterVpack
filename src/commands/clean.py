"""
Destructively purges all local backup snapshots.
Requires explicit user confirmation to prevent accidental data loss of legacy archives.
"""
import shutil
import pathlib
from src import ui

def run():
    ui.header("Clean Backups")
    
    backup_f = pathlib.Path("backup")
    if not backup_f.exists() or not any(backup_f.iterdir()):
        ui.info("Backup folder is already empty or doesn't exist.")
        return
        
    if ui.prompt_confirm("Are you sure you want to delete ALL backups?", default=False):
        ui.step("Purging backups...")
        for i in backup_f.iterdir():
            try:
                if i.is_dir():
                    shutil.rmtree(i)
                else:
                    i.unlink()
            except Exception as e:
                ui.warn(f"Failed to delete {i.name}: {e}")
                
        ui.success("All backups have been purged.")
    else:
        ui.info("Operation cancelled.")
