"""
Zips and renames project directories into standard Bedrock deployment formats.
Handles both single-pack (.mcpack) flat compression and multi-pack (.mcaddon) bundling.
"""
import os
import shutil
import zipfile
import pathlib

from src import ui

def run():
    ui.header("Package Project")
    choice = ui.prompt_choice("Pack format", ["mcpack", "mcaddon"], default=0)
    
    if choice == "mcpack":
        input_path = ui.prompt("Directory to package")
        if not input_path:
            return
        
        path = pathlib.Path(input_path)
        if not path.exists() or not path.is_dir():
            ui.error(f"Directory '{input_path}' is not a valid directory")
            return
        
        ui.step(f"Zipping {input_path}...")
        shutil.make_archive(input_path, 'zip', root_dir=input_path, base_dir='.')
        os.rename(f"{input_path}.zip", f"{input_path}.mcpack")
        ui.success(f"Packaged successfully as {input_path}.mcpack")
        
    elif choice == "mcaddon":
        target_name = ui.prompt("Text file containing paths (without .txt)")
        if not target_name:
            return
            
        input_file = f"{target_name}.txt"
        path = pathlib.Path(input_file)
        
        if not path.exists() or not path.is_file():
            ui.error(f"File {input_file} not found!")
            return
            
        output_file = f"{target_name}.mcaddon"
        
        try:
            ui.step(f"Reading {input_file}...")
            with open(input_file, "r", encoding="utf-8") as file:
                links = [line.strip() for line in file if line.strip()]
                
            ui.step(f"Creating {output_file}...")
            with zipfile.ZipFile(output_file, "w", zipfile.ZIP_DEFLATED) as zipped:
                for link in links:
                    if not pathlib.Path(link).exists():
                        ui.warn(f"File not found: {link}")
                        continue
                    zipped.write(link, arcname=os.path.basename(link))
            ui.success(f"Container successfully created as {output_file}")
        except Exception as e:
            ui.error(f"Error: {str(e)}")
