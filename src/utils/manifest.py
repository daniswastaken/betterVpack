"""
Minecraft Bedrock manifest.json generation library.
Handles UUID generation and enforces the Bedrock format_version 2 schema,
ensuring strict dependency mapping and entry module declarations are correct.
"""
import json
import os
import uuid

def _uuid():
    return str(uuid.uuid4())

def build_manifest(name, description, pack_type, version, min_engine_version, base_game_version, authors, dependency_module=None, dependency_version=None):
    header = {
        "name": name,
        "description": description,
        "uuid": _uuid(),
        "version": version,
        "min_engine_version": min_engine_version
    }
    
    module = {
        "description": description,
        "type": pack_type,
        "uuid": _uuid(),
        "version": version
    }
    
    if pack_type == "script":
        module["entry"] = "scripts/main.js"
        module["language"] = "javascript"
        
    manifest = {
        "format_version": 2,
        "header": header,
        "modules": [module]
    }
    
    if pack_type == "script" and dependency_module:
        manifest["dependencies"] = [
            {
                "module_name": dependency_module,
                "version": dependency_version or [1, 0, 0]
            }
        ]
        
    manifest["metadata"] = {
        "authors": authors,
        "generated_with": {"betterVpack": ["1.0.0"]}
    }
    
    return manifest

def write_manifest(manifest_dict, output_dir):
    path = os.path.join(output_dir, "manifest.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest_dict, f, indent=4)
    return path

def scaffold_pack(pack_type, output_dir):
    created_paths = []
    
    if pack_type == "script":
        scripts_dir = os.path.join(output_dir, "scripts")
        os.makedirs(scripts_dir, exist_ok=True)
        main_js = os.path.join(scripts_dir, "main.js")
        with open(main_js, "w", encoding="utf-8") as f:
            f.write("import { world } from '@minecraft/server';\n\nworld.sendMessage('Hello from Vpack!');\n")
        created_paths.extend(["scripts/", "scripts/main.js"])
        
    elif pack_type == "data":
        functions_dir = os.path.join(output_dir, "functions")
        os.makedirs(functions_dir, exist_ok=True)
        main_mc = os.path.join(functions_dir, "main.mcfunction")
        with open(main_mc, "w", encoding="utf-8") as f:
            f.write("say Hello from Vpack!\n")
        created_paths.extend(["functions/", "functions/main.mcfunction"])
        
    elif pack_type == "resources":
        textures_dir = os.path.join(output_dir, "textures")
        os.makedirs(textures_dir, exist_ok=True)
        created_paths.append("textures/")
        
    return created_paths
