#!/usr/bin/env python3
"""Scan plugin folders and sync antigem-plugins.json, marketplace.json,
.claude-plugin/marketplace.json, and plugins/ symlinks.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/sagarku03/antigem_plugins"
OWNER = {"name": "Sagar Kumar", "url": "https://github.com/sagarku03"}
SKIP_DIRS = {".git", ".claude-plugin", "plugins", "scripts", "assets"}
ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def resolve_icon(plugin_dir: Path, manifest: dict) -> str | None:
    """Return the relative icon path declared in manifest or fallback icon.png."""
    if isinstance(manifest.get("icon"), str) and (plugin_dir / manifest["icon"]).exists():
        return manifest["icon"]
    icons = manifest.get("icons")
    if isinstance(icons, dict) and icons:
        best_key = max(icons.keys(), key=lambda k: int(k) if str(k).isdigit() else 0)
        candidate = icons[best_key]
        if isinstance(candidate, str) and (plugin_dir / candidate).exists():
            return candidate
    if (plugin_dir / "icon.png").exists():
        return "icon.png"
    return None


def validate_plugin(plugin_dir: Path, manifest: dict) -> list[str]:
    """Validate AntiGem manifest requirements for a plugin folder."""
    errors: list[str] = []
    plugin_id = manifest.get("id") or plugin_dir.name
    if not ID_PATTERN.match(plugin_id):
        errors.append(f"{plugin_dir.name}: invalid id '{plugin_id}'")
    if not manifest.get("name"):
        errors.append(f"{plugin_dir.name}: missing non-empty name")
    if not manifest.get("version"):
        errors.append(f"{plugin_dir.name}: missing recommended version")

    has_tools = bool(manifest.get("mcp_tools"))
    bg = manifest.get("background") or {}
    worker_file = bg.get("service_worker") or manifest.get("worker")
    has_skills = any((plugin_dir / "skills").glob("*.md")) if (plugin_dir / "skills").is_dir() else False

    if has_tools and (not worker_file or not (plugin_dir / worker_file).exists()):
        errors.append(f"{plugin_dir.name}: mcp_tools declared without valid worker file")
    if not has_tools and not has_skills:
        errors.append(f"{plugin_dir.name}: must provide mcp_tools + worker or skills/*.md")
    return errors


def load_plugins() -> tuple[list[dict], list[dict]]:
    """Collect AntiGem index entries and marketplace entries from plugin folders."""
    antigem_entries: list[dict] = []
    marketplace_entries: list[dict] = []
    all_errors: list[str] = []

    for child in sorted(ROOT.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir() or child.name in SKIP_DIRS or child.name.startswith("."):
            continue
        manifest_path = child / "manifest.json"
        if not manifest_path.exists():
            continue

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        all_errors.extend(validate_plugin(child, manifest))

        plugin_id = manifest.get("id") or child.name
        version = str(manifest.get("version", "1.0.0"))
        name = manifest.get("name", child.name)
        description = manifest.get("description", "")
        icon = resolve_icon(child, manifest)
        tools = manifest.get("mcp_tools") or []

        plugin_json_path = child / "plugin.json"
        plugin_meta = json.loads(plugin_json_path.read_text(encoding="utf-8")) if plugin_json_path.exists() else {}

        entry: dict = {
            "path": child.name,
            "id": plugin_id,
            "name": name,
            "version": version,
            "description": description,
        }
        if icon:
            entry["icon"] = icon
        if tools:
            entry["toolCount"] = len(tools)
        antigem_entries.append(entry)

        mp_entry: dict = {
            "name": plugin_id,
            "source": f"./{child.name}",
            "displayName": name,
            "description": description,
            "version": version,
            "author": {"name": manifest.get("author") or OWNER["name"]},
            "homepage": manifest.get("homepage") or REPO_URL,
        }
        if icon:
            mp_entry["icon"] = icon
        if plugin_meta.get("keywords"):
            mp_entry["keywords"] = plugin_meta["keywords"]
        if tools:
            mp_entry["toolCount"] = len(tools)
        marketplace_entries.append(mp_entry)

    if all_errors:
        raise SystemExit("Validation failed:\n- " + "\n- ".join(all_errors))
    return antigem_entries, marketplace_entries


def sync_symlinks(plugin_paths: list[str]) -> None:
    """Keep plugins/<folder> -> ../<folder> symlinks in sync."""
    plugins_dir = ROOT / "plugins"
    plugins_dir.mkdir(exist_ok=True)
    wanted = set(plugin_paths)

    for existing in plugins_dir.iterdir():
        if existing.name not in wanted and (existing.is_symlink() or existing.is_file()):
            existing.unlink()

    for rel in plugin_paths:
        link = plugins_dir / rel
        target = os.path.join("..", rel)
        if link.is_symlink():
            if os.readlink(link) == target:
                continue
            link.unlink()
        elif link.exists():
            continue
        os.symlink(target, link)


def main() -> None:
    antigem_entries, marketplace_entries = load_plugins()

    antigem_index = {
        "name": "Antigem Plugins",
        "plugins": antigem_entries,
    }
    (ROOT / "antigem-plugins.json").write_text(
        json.dumps(antigem_index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    summary = ", ".join(f"{p['name']} (v{p['version']})" for p in antigem_entries) or "No plugins yet"
    marketplace_doc = {
        "name": "antigem-plugins",
        "displayName": "Antigem Plugins",
        "description": f"Custom AntiGem plugins repository: {summary}.",
        "owner": OWNER,
        "plugins": marketplace_entries,
    }
    encoded_marketplace = json.dumps(marketplace_doc, indent=2, ensure_ascii=False) + "\n"
    (ROOT / "marketplace.json").write_text(encoded_marketplace, encoding="utf-8")

    claude_dir = ROOT / ".claude-plugin"
    claude_dir.mkdir(exist_ok=True)
    (claude_dir / "marketplace.json").write_text(encoded_marketplace, encoding="utf-8")

    sync_symlinks([p["path"] for p in antigem_entries])
    print(f"Synced {len(antigem_entries)} plugin(s): {', '.join(p['id'] for p in antigem_entries)}")


if __name__ == "__main__":
    main()
