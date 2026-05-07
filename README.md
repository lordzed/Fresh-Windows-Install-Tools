# Windows Setup Installer

A small Windows desktop app for installing tools and applying repeatable user configs.

The first bundle targets a GlazeWM + YASB setup:

- GlazeWM via WinGet package `glzr-io.glazewm`
- YASB via WinGet package `AmN.yasb`
- JetBrainsMono Nerd Font via WinGet package `DEVCOM.JetBrainsMonoNerdFont`
- PowerShell 7 via WinGet package `Microsoft.PowerShell`
- Node.js LTS via WinGet package `OpenJS.NodeJS.LTS`
- Codex CLI via npm package `@openai/codex`
- Gemini CLI via npm package `@google/gemini-cli`
- GitHub Copilot CLI via WinGet package `GitHub.Copilot`
- Cursor via WinGet package `Anysphere.Cursor`
- Fastfetch via WinGet package `Fastfetch-cli.Fastfetch`
- Starship via WinGet package `Starship.Starship`
- GlazeWM config copied to `%USERPROFILE%\.glzr\glazewm\config.yaml`
- YASB config copied to `%USERPROFILE%\.config\yasb\config.yaml`
- YASB styles copied to `%USERPROFILE%\.config\yasb\styles.css`
- Starship config copied to `%USERPROFILE%\.config\starship.toml`
- Starship PowerShell init appended to `%USERPROFILE%\Documents\PowerShell\Microsoft.PowerShell_profile.ps1`

## Run

```powershell
python app.py
```

## How It Works

Packages and config files are defined in `packages.json`. To add another app, add a new object to the `packages` list. WinGet entries use `winget_args`; global npm entries use `"install_type": "npm_global"` and `npm_package`. To add another config file, place the template under `configs/` and add an entry to `config_files`.

The app backs up existing target config files before replacing them. Backups are written next to the original file with a timestamp suffix. PowerShell profile snippets are appended once using a marker comment, and an existing profile is backed up before the snippet is added.

## Notes

- WinGet is required for automatic package installation.
- Node.js/npm is required for npm-based CLIs. The installer includes Node.js LTS before Codex and Gemini so a second run is usually not needed.
- Some installers may still show prompts depending on the package.
- Run the app from a normal user account first. Use an elevated terminal only if a selected package requires admin rights.
- Config templates are intentionally minimal starters. Tune them after installation for your exact monitors, shortcuts, and widgets.
- Cursor's native Windows app can be installed with WinGet. Cursor's separate `cursor-agent` installer is officially documented for Windows through WSL; for the native `cursor` shell command, open Cursor and run `Shell Command: Install 'cursor' command in PATH` from the Command Palette.

## Sources Checked

- Microsoft WinGet docs: https://learn.microsoft.com/en-us/windows/package-manager/winget/
- YASB installation docs: https://docs.yasb.dev/latest/installation
- YASB config docs: https://docs.yasb.dev/latest/configuration
- GlazeWM repository/docs: https://github.com/glzr-io/glazewm
- Starship install/config docs: https://starship.rs/guide/ and https://starship.rs/config/
- OpenAI Codex CLI docs/repo: https://help.openai.com/en/articles/11096431 and https://github.com/openai/codex
- Gemini CLI docs/repo: https://google-gemini.github.io/gemini-cli/docs/get-started/ and https://github.com/google-gemini/gemini-cli
- GitHub Copilot CLI docs: https://docs.github.com/copilot/how-tos/set-up/install-copilot-cli
- Cursor CLI docs: https://docs.cursor.com/tools/cli and https://docs.cursor.com/en/cli/installation
