"""
Interactive pack creation wizard.
Designed to replace the legacy 'link' workflow by directly scaffolding packs inside
the com.mojang development folders, ensuring hot-reloading works out of the box
without requiring symlinks or continuous syncing.
"""
import os
import subprocess
import shutil

from src import ui
from src.utils.manifest import build_manifest, write_manifest, scaffold_pack


# Default com.mojang paths per platform
_COM_MOJANG_PATHS = {
    "nt": os.path.expandvars(
        r"%LOCALAPPDATA%\Packages\Microsoft.MinecraftUWP_8wekyb3d8bbwe"
        r"\LocalState\games\com.mojang"
    ),
}

PACK_TYPE_MAP = {
    "Behavior Pack (Script / JS)": "script",
    "Behavior Pack (Functions / mcfunction)": "data",
    "Resource Pack": "resources",
}


def _detect_com_mojang():
    """
    Attempts to resolve the com.mojang path using Windows %LOCALAPPDATA%.
    Critical for establishing the default output path so users don't have to manually
    navigate the UWP sandbox filesystem.
    """
    path = _COM_MOJANG_PATHS.get(os.name)
    if path and os.path.isdir(path):
        return path
    return None


def _target_folder_for_type(com_mojang, pack_type):
    """
    Routes the scaffold to either development_resource_packs or development_behavior_packs
    based on the manifest pack type. Placing packs here allows Minecraft to load them
    unzipped for rapid prototyping.
    """
    if pack_type == "resources":
        return os.path.join(com_mojang, "development_resource_packs")
    return os.path.join(com_mojang, "development_behavior_packs")


def run():
    """
    Executes the interactive setup workflow.
    Collects metadata, provisions the manifest.json, scaffolds required folders,
    and optionally bootstraps a git repository directly in the target directory.
    """
    ui.header("Create New Pack")

    # ── Pack name ──────────────────────────────────────────────
    name = ui.prompt("Pack name", default="My Addon")

    # ── Pack type ──────────────────────────────────────────────
    type_label = ui.prompt_choice(
        "Pack type",
        list(PACK_TYPE_MAP.keys()),
        default=0,
    )
    pack_type = PACK_TYPE_MAP[type_label]

    # ── Description ────────────────────────────────────────────
    description = ui.prompt("Description", default=f"{name} — a Bedrock addon")

    # ── Version ────────────────────────────────────────────────
    version_str = ui.prompt("Pack version", default="1.0.0")
    try:
        version = [int(x) for x in version_str.split(".")]
    except ValueError:
        version = [1, 0, 0]
        ui.warn(f"Invalid version format, using {version}")

    # ── Min engine version ─────────────────────────────────────
    engine_str = ui.prompt("Min engine version", default="1.21.0")
    try:
        min_engine = [int(x) for x in engine_str.split(".")]
    except ValueError:
        min_engine = [1, 21, 0]

    # ── Author ─────────────────────────────────────────────────
    author = ui.prompt("Author", default="Unknown")

    # ── Dependencies (script packs) ────────────────────────────
    dep_module = None
    dep_version = None
    if pack_type == "script":
        dep_module = ui.prompt("API module", default="@minecraft/server")
        dep_ver_str = ui.prompt("API version", default="2.7.0")
        try:
            dep_version = [int(x) for x in dep_ver_str.split(".")]
        except ValueError:
            dep_version = [2, 7, 0]

    # ── Output path ────────────────────────────────────────────
    com_mojang = _detect_com_mojang()
    if com_mojang:
        default_path = _target_folder_for_type(com_mojang, pack_type)
        ui.info(f"Detected com.mojang at: {com_mojang}")
    else:
        default_path = "./build"
        ui.warn("Could not detect com.mojang — using ./build as fallback")

    output_base = ui.prompt("Output directory", default=default_path)
    output_dir = os.path.join(output_base, name)
    os.makedirs(output_dir, exist_ok=True)

    # ── Build manifest ─────────────────────────────────────────
    print()
    ui.step("Generating manifest.json...")
    manifest = build_manifest(
        name=name,
        description=description,
        pack_type=pack_type,
        version=version,
        min_engine_version=min_engine,
        base_game_version=min_engine,
        authors=[author],
        dependency_module=dep_module,
        dependency_version=dep_version,
    )
    manifest_path = write_manifest(manifest, output_dir)
    ui.success(f"manifest.json → {manifest_path}")

    # ── Scaffold pack files ────────────────────────────────────
    ui.step("Scaffolding project files...")
    created = scaffold_pack(pack_type, output_dir)
    for p in created:
        ui.info(f"  {p}")

    # ── Git init ───────────────────────────────────────────────
    if shutil.which("git"):
        if ui.prompt_confirm("Initialize git repository?", default=True):
            try:
                subprocess.run(
                    ["git", "init"],
                    cwd=output_dir,
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
                ui.success("Git repository initialized")
            except subprocess.CalledProcessError as e:
                ui.error(f"Git init failed: {e.stderr.decode().strip()}")

    # ── Done ───────────────────────────────────────────────────
    print()
    ui.success(f"Pack created at {output_dir}")
    print()
