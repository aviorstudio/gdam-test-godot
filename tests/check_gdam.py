"""Restore the locked add-ons with gdam and assert the frozen install stays clean."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
project = root / "project.godot"
before = hashlib.sha256(project.read_bytes()).hexdigest()
lock = json.loads((root / "gdam.lock").read_text())
assert lock["version"] == 2, "gdam.lock must use lock format 2"
shutil.rmtree(root / "addons", ignore_errors=True)
subprocess.run(["gdam", "install", "--frozen-lockfile"], cwd=root, check=True, timeout=120)
for entry in lock["addons"].values():
    for install in entry["installs"]:
        folder = root / install["path"]
        assert (folder / "plugin.cfg").is_file(), f"{install['path']} lacks plugin.cfg"
        assert any(folder.glob("*.gd")), f"{install['path']} lacks scripts"
assert hashlib.sha256(project.read_bytes()).hexdigest() == before, "frozen install changed project.godot"
assert "[editor_plugins]" not in project.read_text(), "project.godot must not enable add-on plugins"
print(f"Restored {len(lock['addons'])} locked add-on(s); project.godot unchanged")
