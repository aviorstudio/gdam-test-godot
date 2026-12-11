"""Restore the locked add-ons with gdam and assert the frozen install stays clean."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile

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
test_addon = lock["addons"]["aviorstudio/gdam-test-addon@v0.0.1"]
assert not test_addon.get("mutable", False), "the test add-on must install through the immutable-only path"
assert (root / "addons/@aviorstudio_gdam-test-addon/gdam_test_addon.gd").is_file(), "test add-on script missing"
assert hashlib.sha256(project.read_bytes()).hexdigest() == before, "frozen install changed project.godot"
assert "[editor_plugins]" not in project.read_text(), "project.godot must not enable add-on plugins"
with tempfile.TemporaryDirectory() as temp:
    shutil.copy2(project, temp)
    subprocess.run(["gdam", "init"], cwd=temp, check=True, timeout=60)
    refused = subprocess.run(["gdam", "add", "aviorstudio/gd-audio@v0.0.3"], cwd=temp, capture_output=True, text=True, timeout=120)
    assert refused.returncode != 0 and "immutable" in refused.stdout + refused.stderr, "mutable release must be refused without --mutable"
    assert not (Path(temp) / "addons").exists(), "refused add must install nothing"
print(f"Restored {len(lock['addons'])} locked add-on(s); project.godot unchanged")
