# Windows Setup Installer

A lightweight Windows desktop installer for setting up a development and tiling-window workflow in one pass. The app installs selected tools, copies known-good configuration templates, and backs up existing user configs before replacing them.

## Features

- Tkinter desktop UI with selectable packages
- WinGet package installation
- Global npm CLI installation
- Config template deployment with timestamped backups
- Idempotent PowerShell profile snippets
- Optional post-install startup commands for GlazeWM and YASB

## Included Packages

The default manifest installs:

- `DEVCOM.JetBrainsMonoNerdFont` - JetBrainsMono Nerd Font
- `Microsoft.PowerShell` - PowerShell 7
- `OpenJS.NodeJS.LTS` - Node.js LTS for npm CLIs
- `@openai/codex` - Codex CLI via npm
- `@google/gemini-cli` - Gemini CLI via npm
- `GitHub.Copilot` - GitHub Copilot CLI
- `Anysphere.Cursor` - Cursor editor
- `Fastfetch-cli.Fastfetch` - Fastfetch
- `Starship.Starship` - Starship prompt
- `glzr-io.glazewm` - GlazeWM
- `AmN.yasb` - YASB

## Configs Applied

The installer copies these templates:

- `configs/glazewm/config.yaml` to `%USERPROFILE%\.glzr\glazewm\config.yaml`
- `configs/yasb/config.yaml` to `%USERPROFILE%\.config\yasb\config.yaml`
- `configs/yasb/styles.css` to `%USERPROFILE%\.config\yasb\styles.css`
- `configs/starship/starship.toml` to `%USERPROFILE%\.config\starship.toml`

It also appends Starship initialization to:

```text
%USERPROFILE%\Documents\PowerShell\Microsoft.PowerShell_profile.ps1
```

## Requirements

- Windows 10 or Windows 11
- Python 3.14 or newer
- WinGet/App Installer
- Internet access for package downloads

Node.js is installed by the manifest before npm-based CLIs. If the current terminal does not see `npm` immediately after Node.js installation, restart the terminal and rerun the installer.

## Run

From this repository:

```powershell
.\Start-Installer.ps1
```

or:

```powershell
python app.py
```

## Customize Packages

Edit `packages.json`.

WinGet package example:

```json
{
  "id": "Microsoft.PowerShell",
  "name": "PowerShell 7",
  "selected": true,
  "winget_args": ["install", "--id", "Microsoft.PowerShell", "-e"]
}
```

npm global package example:

```json
{
  "id": "@openai/codex",
  "name": "Codex CLI",
  "selected": true,
  "install_type": "npm_global",
  "npm_package": "@openai/codex"
}
```

## Validate Changes

Run these before committing:

```powershell
python -m py_compile app.py
python -m json.tool packages.json
python -c "import tomllib, pathlib; tomllib.loads(pathlib.Path('configs/starship/starship.toml').read_text())"
```

## Notes

- Existing config files are backed up next to the original using a timestamped `.bak` suffix.
- Cursor's native Windows app is installed through WinGet. To add the `cursor` shell command, open Cursor and run `Shell Command: Install 'cursor' command in PATH` from the Command Palette.
- Some installers may show their own prompts or require admin rights.
