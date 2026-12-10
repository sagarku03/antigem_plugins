# AntiGem Plugins Repository (`antigem_plugins`)

Custom plugin repository for **AntiGem** (`https://github.com/sagarku03/antigem_plugins`).

## Repository Layout

```text
antigem_plugins/
  antigem-plugins.json          # Main AntiGem repository index
  marketplace.json              # Root marketplace metadata
  .claude-plugin/
    marketplace.json            # Plugin marketplace metadata
  icon.png                      # 128x128 repository icon
  plugins/                      # Symlinks to plugin folders
  scripts/
    sync_repo.py                # Validates manifests and syncs all index files
  hello-antigem/                # Working starter plugin & template
    manifest.json
    plugin.json
    worker.js
    icon.png
    skills/
      hello-antigem.md
```

## Plugins Included

| Plugin | Folder | Version | Type | Description |
|---|---|---:|---|---|
| **Hello AntiGem (Starter)** | [`hello-antigem/`](./hello-antigem) | `1.0.0` | MCP Tool + Skill | Starter plugin to verify repository setup and use as a template for new plugins. |

## How to Install in AntiGem

1. Open **AntiGem**.
2. Go to **Settings → Custom AntiGem Plugins → Repositories**.
3. Add:
   ```text
   https://github.com/sagarku03/antigem_plugins
   ```
   *(or `sagarku03/antigem_plugins`)*
4. Browse the plugin list and tap **Install** or **Update**.

## Adding a New Plugin

1. Create a folder at the repository root (for example `my-plugin/`) with `manifest.json`, `icon.png`, and `worker.js` and/or `skills/*.md`.
2. Run:
   ```bash
   python3 scripts/sync_repo.py
   ```
   This validates `manifest.json` and automatically updates `antigem-plugins.json`, `marketplace.json`, `.claude-plugin/marketplace.json`, and `plugins/` symlinks.
3. Commit and push to `main`.
