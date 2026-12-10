---
name: hello-antigem
description: Starter skill showing how AntiGem plugins expose MCP tools and Markdown skills together.
version: 1.0.0
---

# Hello AntiGem Starter Skill

This starter plugin verifies that `sagarku03/antigem_plugins` is properly connected in **AntiGem**.

## Available Tool

- `hello_antigem({ "name": "Sagar" })`: Greets the given name and increments a persistent counter stored via `chrome.storage.local`.

## How to Use as a Template

1. Duplicate `hello-antigem/` into a new top-level folder (e.g. `my-new-plugin/`).
2. Update `id`, `name`, `version`, `description`, and `mcp_tools` in `manifest.json` (plus `plugin.json`).
3. Implement tool handlers in `worker.js` and/or add `.md` guides inside `skills/`.
4. Run `python3 scripts/sync_repo.py` to update `antigem-plugins.json`, `marketplace.json`, `.claude-plugin/marketplace.json`, and `plugins/` symlinks automatically.
5. Commit and push to `main`.
