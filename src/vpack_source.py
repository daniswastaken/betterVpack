import sys
import tomllib
import json
import os
import uuid

input_path = sys.argv[1]
uuidgen = lambda: str(uuid.uuid4())

with open(input_path, "rb") as file:
    config = tomllib.load(file)

header_cfg = config.get("header", {})
rseed = bool(header_cfg.get("allow_random_seed", False))
bgv = list(header_cfg.get("base_game_version", [1, 20, 0]))
des = str(header_cfg.get("des", "A Minecraft Addon"))
lto = bool(header_cfg.get("lock_template_options", False))
name = str(header_cfg.get("name", "Unnamed Pack"))
mev = list(header_cfg.get("min_engine_version", [1, 20, 0]))
pack_scope = str(header_cfg.get("pack_scope", "any"))
version = list(header_cfg.get("version", [1, 0, 0]))

config_module = config.get("modules", {})
modules_on = []
type_ = ""

if isinstance(config_module, dict) and config_module:
    type_ = str(config_module.get("type", ""))
    
    data = {
        "description": str(config_module.get("des", "")),
        "type": type_,
        "version": list(config_module.get("version", [1, 0, 0])),
        "uuid": str(config_module.get("uuid", uuidgen()))
    }
    
    if type_ == "script":
        if "entry" != None:
            data["entry"] = str(config_module.get("entry", "scripts/main.js"))
        
        if "language" != None:
            data["language"] = str(config_module.get("language", "javascript"))
        
    modules_on.append(data)

config_depen = config.get("depen", {})
depen_on = []

if isinstance(config_depen, dict) and config_depen:
    depen_data = {
        "module_name": str(config_depen.get("module_name", "")),
        "version": list(config_depen.get("version", [1, 10, 0]))
    }
    depen_on.append(depen_data)

config_cap = config.get("capabilities", [])
cap_on = []

if isinstance(config_cap, list) and config_cap:
    for cap in config_cap:
        cap_on.append(str(cap))

metadata_cfg = config.get("metadata", {})
author = list(metadata_cfg.get("author", ["developer"]))
license = str(metadata_cfg.get("license", "MIT"))
generated_with = metadata_cfg.get("generated_with", {"toml_generator": ["1.0"]})
url = str(metadata_cfg.get("url", ""))

manifest_data = {
    "format_version": 2,
    "header": {
        "allow_random_seed": rseed,
        "base_game_version": bgv,
        "description": des,
        "lock_template_options": lto,
        "name": name,
        "min_engine_version": mev,
        "pack_scope": pack_scope,
        "version": version,
        "uuid": uuidgen()
    },
    "modules": modules_on
}

if type_ == "script" and depen_on:
    manifest_data["dependencies"] = depen_on

if cap_on:
    manifest_data["capabilities"] = cap_on

manifest_data["metadata"] = {
    "author": author,
    "license": license,
    "generated_with": generated_with,
    "url": url,
    "product_type": "addon"
}

path = str(config["locationbar"].get("path"))

full = os.path.join(path, name)
os.makedirs(full, exist_ok=True)
manifest_json = os.path.join(full, "manifest.json")

if type_ == "resources":
    textures = os.path.join(full, "textures")
    os.makedirs(textures, exist_ok=True)
if type_ == "script":
    script = os.path.join(full, "scripts")
    os.makedirs(script, exist_ok=True)
    main = os.path.join(script, "main.js")
    
    with open(main, "w") as f:
        f.write("import { world } from '@minecraft/server'")
if type_ == "data":
    data_ = os.path.join(full, "functions")
    os.makedirs(data_, exist_ok=True)
    
    mcfunction = os.path.join(data_, "main.mcfunction")
    with open(mcfunction, "w") as f:
        pass

target_folder = os.path.dirname(input_path)
# output_file = os.path.join(target_folder, "manifest.json")

with open(manifest_json, "w") as manifest:
    json.dump(manifest_data, manifest, indent=4)