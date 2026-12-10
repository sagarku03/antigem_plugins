# antigem_plugins

Official custom plugin repository for **AntiGem**.

## Repository Structure

```text
antigem_plugins/
  antigem-plugins.json   # Plugin index for AntiGem
  <plugin-folder>/       # One folder per plugin
    manifest.json
    worker.js            # Optional for skills-only plugins
    icon.png
    skills/
      <skill-name>.md
```

## How to Add in AntiGem

1. Open **AntiGem** → **Settings → Custom AntiGem Plugins → Repositories**
2. Add this repository:
   ```text
   https://github.com/sagarku03/antigem_plugins
   ```
   *(or `sagarku03/antigem_plugins`)*
3. Browse and install or update plugins directly from the list.
