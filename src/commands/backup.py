"""
Safely creates immutable, timestamped snapshots of a project.
Provides a local failsafe against destructive actions without requiring a full
git commit history. Archives are sorted automatically by ISO timestamp strings.
"""
import shutil
import pathlib
from datetime import datetime
from src import ui

def run():
    ui.header("Backup Project")
    
    backup_f = pathlib.Path("backup")
    if not backup_f.exists():
        backup_f.mkdir(exist_ok=True)
        ui.info("`backup` folder has been created.")
        
    input_str = ui.prompt("Project path to backup")
    if not input_str:
        return
        
    input_path = pathlib.Path(input_str)
    if not input_path.exists():
        ui.error(f"Path '{input_str}' does not exist.")
        return
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target_folder = backup_f / timestamp
    
    try:
        target_folder.mkdir(parents=True, exist_ok=True)
        
        ui.step(f"Copying to {target_folder}...")
        if input_path.is_dir():
            shutil.copytree(input_path, target_folder / input_path.name)
        elif input_path.is_file():
            shutil.copy2(input_path, target_folder / input_path.name)
            
        ui.success(f"Backup created at: {target_folder}")
    except Exception as e:
        ui.error(f"Backup failed: {str(e)}")
