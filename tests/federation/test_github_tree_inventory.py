"""Offline CI gate for the read-only GitHub tree inventory adapter."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "github_tree_inventory", ROOT / "scripts/federation/github_tree_inventory.py")
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MOD)


class TestGitHubTreeInventory(MOD.Tests):
    """Run embedded deterministic tests through existing federation discovery."""
