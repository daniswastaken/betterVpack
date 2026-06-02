import shutil, sys, pathlib, os, uuid, tomllib, json, subprocess, zipfile

arg = sys.argv[1]

RED = "\033[31m"

match arg:
    case "--page":
        print("usage: python3 vpack.py [options] [more]\n")
        print("options:")
        print("  --page                      Show this help message")
        print("  --link [toml_file_config]   Create a symbolic link")
        print("  --mcpack [folder_project]   Create a compressed archive")
        print("  --mcaddon [link_file]       Create a Minecraft Addon container from a .txt file")

        path = pathlib.Path("CHANGELOG.txt")
        if not path.exists():
            print(f"{RED}Error: CHANGELOG.txt not found!")
            sys.exit(1)
            
        with open("CHANGELOG.txt", "r", encoding="utf-8") as version:
            line = version.readlines()
            print(line[-1].strip())

        if shutil.which("git") and shutil.which("python") or shutil.which("python3"):
            print("\npython exist!\ngit exist!")
        else:
            print(f"{RED}need python/python3 and git for requirement!\n")
    case "--link":
        input_path = sys.argv[2]
        uuidgen = lambda: str(uuid.uuid4())

        def linked():
            with open(f"{input_path}.toml", "rb") as file:
                config = tomllib.load(file)

            header_config = config.get("header", {})
            header = {
                "allow_random_seed": bool(header_config.get("allow_random_seed", False)),
                "base_game_version": list(header_config.get("base_game_version", [1, 21, 0])),
                "des": str(header_config.get("des", "A Minecraft Addon")),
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
                    "description": str(module_config.get("des", "")),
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
                    "module_name": str(dependency_config.get("module_name", "")),
                    "version": list(dependency_config.get("version", [1, 10, 0]))
                }
                dependencies.append(dependency)
            
            capabilities_config = config.get("capabilities", [])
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
                "generated_with": metadata_config.get("generated_with", {"toml_generator": ["1.0"]})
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
            
            path = str(config["locationbar"].get("path"))
            full = os.path.join(path, str(header_config.get("name", "Unnamed Pack")))
            git_init = subprocess.run("git init", cwd=full, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            os.makedirs(full, exist_ok=True)
            manifest_path = os.path.join(full, "manifest.json")

            if modules and modules[0].get("type") == "script":
                script = os.path.join(full, "scripts")
                os.makedirs(script, exist_ok=True)

                main = os.path.join(script, "main.js")
                with open(main, "w", encoding="utf-8") as main_file:
                    main_file.write("// this is main code file\n")
                    main_file.write("import { world, system } from '@minecraft/server'")
            if modules and modules[0].get("type") == "resources":
                textures = os.path.join(full, "textures")
                os.makedirs(textures, exist_ok=True)
            if modules and modules[0].get("type") == "data":
                behaviors = os.path.join(full, "functions")
                os.makedirs(behaviors, exist_ok=True)

                mcfunction = os.path.join(behaviors, "main.mcfunction")
                with open(mcfunction, "w", encoding="utf-8") as mcfunction_file:
                    mcfunction_file.write("# this is main code file\n")
                    mcfunction_file.write("say Hello World")
            
            target_folder = os.path.dirname(input_path)
            with open(manifest_path, "w", encoding="utf-8") as manifest_file:
                json.dump(manifest, manifest_file, indent=4)
        if __name__ == "__main__":
            linked()
    case "--mcpack":
        input_path = sys.argv[2]
        if not os.path.isdir(input_path):
            print(f"{RED}Error: {input_path} is not a valid directory!")
            sys.exit(1)
        
        shutil.make_archive(input_path, "zip", root_dir=input_path, base_dir=".")
        os.rename(f"{input_path}.zip", f"{input_path}.mcpack")
    case "--mcaddon":
        input_path = f"{sys.argv[2]}.txt"
        try:
            with open(input_path, "r") as file:
                links = [line.strip() for line in file if line.strip()]

                output_name = f"{input_path}.mcaddon"

                with zipfile.ZipFile(output_name, "w", zipfile.ZIP_DEFLATED) as addon_zip:
                    for i in links:
                        if os.path.exists(i):
                            addon_zip.write(i, arcname=os.path.basename(i))
                        else:
                            print(f"{RED}Error: File not found: {i}")
        except FileNotFoundError:
            print(f"File not found: {input_path}")
            sys.exit(1)
    case "commit":
        if len(sys.argv) < 3:
            print(f"{RED}Error: No project specified for commit!")
            sys.exit(1)

        input_path = sys.argv[2]

        if not shutil.which("git"):
            print(f"{RED}Error: Git is not installed or not found in PATH!")
            sys.exit(1)

        if input_path == "--all":
            # baca file TXT dan akan langsung nge-commit dan push semua nya ke GitHub
            files = sys.argv[3]
            if len(files) < 3:
                print(f"{RED}Error: No files specified for commit!")
                sys.exit(1)

            if not os.path.isfile(files) and not files.endswith(".txt"):
                print(f"{RED}Error: File {files} not found!\nThe specified file must be a .txt file!")
                sys.exit(1)
            
            try:
                with open(files, "r") as file:
                    paths = [line.strip() for line in file if line.strip()]
                    for path in paths:
                        if os.path.exists(path):
                            subprocess.run(f"git add {path}", shell=True)
                        else:
                            print(f"{RED}Error: File not found: {path}")
                subprocess.run("git commit -m 'Update multiple files' && git push", shell=True)
            except FileNotFoundError:
                print(f"{RED}Error: File not found: {files}")
                sys.exit(1)
        else:
            subprocess.run(f"git add {input_path} && git commit -m 'Update {input_path}' && git push", shell=True)
    case _:
        print(f"{RED}Error: Invalid option! Use --page for more information.")
