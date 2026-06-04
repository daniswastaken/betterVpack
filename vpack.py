import sys
import shutil
import pathlib
import uuid
import os
import tomllib
import json
import zipfile
import subprocess
from datetime import datetime

RED = "\033[31m"
GREEN = "\033[92m"
YELLOW = "\033[33m"
BOLD = "\033[1m"
RESET = "\033[0m"

def message(text, level: int):
    if level == 1:
        print(text)
    elif level == 2:
        print(f"{BOLD}{GREEN}Success:{RESET} {text}")
    elif level == 3:
        print(f"{BOLD}{YELLOW}Warning:{RESET} {text}")
    elif level == 4:
        print(f"{BOLD}{RED}Error:{RESET} {text}")
    else:
        print(text)

if len(sys.argv) < 2:
    message("No command specified! Use `help` for help.", 4)
    sys.exit(1)

arg = sys.argv[1]

match arg:
    case "help":
        print("usage: python3 vpack.py [options] [more]\n")
        print("options:")
        print("  help                               Show this help message")
        print("  link [toml_file_config]            Create a symbolic link")
        print("  mcpack [folder_project]            Create a compressed archive")
        print("  mcaddon [link_file]                Create a Minecraft Addon container from a .txt file")
        print("  commit [path] [repository_name]    Git auto-sync")
        print("  backup [project]                   Backup project to `backup` folder")
        print("  auto-clean                         clear `backup` folder all\n")
        
        if shutil.which("python") or shutil.which("python3"):
            message("Python found.", 2)
        else:
            message("Python not found! Please install Python to use this tool.", 4)
            sys.exit(1)
            
        if shutil.which("git"):
            message("Git found.", 2)
        else:
            message("Git not found! Please install Git to use this tool.", 4)
            sys.exit(1)
    case "link":
        if len(sys.argv) < 3:
            message("No TOML config specified for `link`!", 4)
            sys.exit(1)
        
        input_path = sys.argv[2]
        uuidgen = lambda: str(uuid.uuid4())
        
        if not pathlib.Path(f"{input_path}.toml").exists():
            message(f"Config file {input_path}.toml not found!", 4)
            sys.exit(1)
        
        with open(f"{input_path}.toml", "rb") as file:
            config = tomllib.load(file)
        
        header_config = config.get("header", {})
        header = {
            "allow_random_seed": bool(header_config.get("allow_random_seed", False)),
            "base_game_version": list(header_config.get("base_game_version", [1, 21, 0])),
            "description": str(header_config.get("des", "A Minecraft Addon")),
            "lock_template_options": bool(header_config.get("lock_template_options", False)),
            "name": str(header_config.get("name", "Unnamed Pack")),
            "min_engine_version": list(header_config.get("min_engine_version", [1, 20, 0])),
            "pack_scope": str(header_config.get("pack_scope", "any")),
            "version": list(header_config.get("version", [1, 0, 0])),
            "uuid": str(header_config.get("uuid", uuidgen()))
        }
        
        module_config = config.get("modules", {})
        modules = []
        
        if isinstance(module_config, dict) and module_config:
            module = {
                "description": str(module_config.get("des", "A Minecraft Add-on Modules")),
                "type": str(module_config.get("type", "")),
                "version": list(module_config.get("version", [1, 0, 0])),
                "uuid": str(module_config.get("uuid", uuidgen()))
            }
            
            if module["type"] == "script":
                module["entry"] = str(module_config.get("entry", "scripts/main.js"))
                module["language"] = str(module_config.get("language", "javascript"))
            
            modules.append(module)
        
        dependency_config = config.get("depen", {})
        dependencies = []
        
        if isinstance(dependency_config, dict) and dependency_config:
            dependency = {
                "module_name": str(dependency_config.get("module_name", "@minecraft/server")),
                "version": list(dependency_config.get("version", [1, 10, 0]))
            }
            dependencies.append(dependency)
        
        capabilities_config = config.get("cap", [])
        capabilities = []
        
        if isinstance(capabilities_config, list) and capabilities_config:
            for capability in capabilities_config:
                capabilities.append(str(capability))
        
        metadata_config = config.get("metadata", {})
        metadata = {
            "authors": list(metadata_config.get("authors", ["Unknown"])),
            "license": str(metadata_config.get("license", "MIT")),
            "url": str(metadata_config.get("url", "")),
            "product_type": "addon",
            "generated_with": metadata_config.get("generated_with", {})
        }
        
        manifest = {
            "format_version": 2,
            "header": header,
            "modules": modules,
            "dependencies": dependencies,
            "capabilities": capabilities,
            "metadata": metadata
        }
        
        if modules and modules[0].get("type") == "script":
            manifest["dependencies"] = dependencies
        if capabilities:
            manifest["capabilities"] = capabilities
        
        raw_path = config["location"].get("path")
        path_string = str(pathlib.Path(raw_path).resolve())
        
        full = os.path.join(path_string, str(header_config.get("name", "Unnamed Pack")))
        os.makedirs(full, exist_ok=True)
        manifest_path = os.path.join(full, "manifest.json")
        
        try:
            subprocess.run(['git', 'init'], cwd=full, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            print(f"Git initialized successfully in {full}")
        except subprocess.CalledProcessError as e:
            message(f"Failed to initialize git: {e.stderr.decode().strip()}", 4)
        
        if modules and modules[0].get("type") == "script":
            scripts_path = os.path.join(full, "scripts")
            os.makedirs(scripts_path, exist_ok=True)
            
            main = os.path.join(scripts_path, "main.js")
            with open(main, "w", encoding="utf-8") as main_file:
                main_file.write("import { world } from '@minecraft/server';\n")
        
        if modules and modules[0].get("type") == "resources":
            resources_path = os.path.join(full, "textures")
            os.makedirs(resources_path, exist_ok=True)
        
        if modules and modules[0].get("type") == "data":
            data_path = os.path.join(full, "functions")
            os.makedirs(data_path, exist_ok=True)
            
            mcfunction = os.path.join(data_path, "main.mcfunction")
            with open(mcfunction, "w", encoding="utf-8") as mcfunction_file:
                mcfunction_file.write("say Hello, world!")
        
        target_folder = os.path.dirname(input_path)
        with open(manifest_path, "w", encoding="utf-8") as manifest_file:
            json.dump(manifest, manifest_file, indent=4)
        
        message(f"Pack created successfully at {full}", 2)
    case "mcpack":
        if len(sys.argv) < 3:
            message("No directory specified for `mcpack`!", 4)
            sys.exit(1)
        
        input_path = sys.argv[2]
        if not pathlib.Path(input_path).exists():
            message(f"Directory {input_path} not found!", 4)
            sys.exit(1)
        
        if not os.path.isdir(input_path):
            message(f"{input_path} is not a valid directory!", 4)
            sys.exit(1)
        
        shutil.make_archive(input_path, 'zip', root_dir=input_path, base_dir='.')
        os.rename(f"{input_path}.zip", f"{input_path}.mcpack")
        message(f"Packaged successfully as {input_path}.mcpack", 2)
    case "mcaddon":
        if len(sys.argv) < 3:
            message("No text file specified for `mcaddon`!", 4)
            sys.exit(1)
        
        input_path = f"{sys.argv[2]}.txt"
        if not pathlib.Path(input_path).exists():
            message(f"File {input_path} not found!", 4)
            sys.exit(1)
        
        if not os.path.isfile(input_path):
            message(f"{input_path} is not a valid file!", 4)
            sys.exit(1)
        
        try:
            with open(input_path, "r", encoding="utf-8") as file:
                links = [line.strip() for line in file if line.strip()]
                with zipfile.ZipFile(f"{input_path}.mcaddon", "w", zipfile.ZIP_DEFLATED) as zipped:
                    for i in links:
                        if not pathlib.Path(i).exists():
                            message(f"File not found: {i}", 4)
                            continue
                        zipped.write(i, arcname=os.path.basename(i))
        except Exception as e:
            message(str(e), 4)
            sys.exit(1)
        message(f"Container successfully created as {input_path}.mcaddon", 2)
    case "commit":
        if len(sys.argv) < 4:
            message("No project specified for `commit`!", 4)
            sys.exit(1)
        
        if not shutil.which("git"):
            message("Git is not installed or not found in PATH!", 4)
            sys.exit(1)
        
        input_path = sys.argv[2]
        repo = sys.argv[3]
        
        if not pathlib.Path(".git").exists():
            subprocess.run("git init", shell=True)
            message("Initialized a new Git Repository.", 2)
        
        subprocess.run(["git", "add", input_path], check=True)
        subprocess.run(["git", "commit", "-m", "Update Repository"], check=True)
        
        subprocess.run(["git", "push", "origin", repo], check=True)
        message(f"Changes committed and pushed to {repo} successfully.", 2)
    case "backup":
        if len(sys.argv) < 3:
            if not pathlib.Path("backup").exists():
                os.makedirs("backup", exist_ok=True)
                message("`backup` folder has been created!", 2)
                sys.exit(1)
            message("No project specified for backup", 4)
            sys.exit(1)
        
        input_path = pathlib.Path(sys.argv[2])
        backup_f = pathlib.Path("backup")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target_folder = backup_f / timestamp
        
        target_folder.mkdir(parents=True, exist_ok=True)
        
        if input_path.is_dir():
            shutil.copytree(input_path, target_folder / input_path.name)
            message(f"Backup folder {input_path} has been created!", 2)
        elif input_path.is_file():
            shutil.copy2(input_path, target_folder / input_path.name)
            message(f"Backup file {input_path} has been created!", 2)
    case "auto-clean":
        backup_f = pathlib.Path("backup")
        while True:
            confirm = input("Are you sure you want to delete ALL backups? [y/n] ")
            if confirm == "y" or confirm == "Y":
                if backup_f.exists() and any(backup_f.iterdir()):
                    for i in backup_f.iterdir():
                        if i.is_dir():
                            shutil.rmtree(i)
                        else:
                            i.unlink()
                            message("All backup have been purged", 2)
                else:
                    message("Backup folder is already empty or doesn't exist.", 3)
                break
            elif confirm == "n" or confirm == "N":
                message("Operation cancelled..", 1)
                break
            else:
                continue
    case _:
        message(f"Unknown command: {arg}. Use `help` for help.", 4)
        sys.exit(1)