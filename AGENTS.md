# Repository Guidelines

## Project Structure & Module Organization

This repository contains a small Windows setup installer.

- `app.py` contains the Tkinter desktop UI, install orchestration, config copying, profile snippet handling, and command execution.
- `packages.json` is the data manifest for installable packages, config file targets, PowerShell profile snippets, and post-install commands.
- `configs/` contains source configuration templates copied onto the user profile:
  - `configs/glazewm/config.yaml`
  - `configs/yasb/config.yaml`
  - `configs/yasb/styles.css`
  - `configs/starship/starship.toml`
- `Start-Installer.ps1` launches the app from PowerShell.
- `README.md` is user-facing setup documentation.

There is currently no dedicated `tests/` directory.

## Build, Test, and Development Commands

Run locally:

```powershell
python app.py
```

Launch through the helper script:

```powershell
.\Start-Installer.ps1
```

Validate Python syntax:

```powershell
python -m py_compile app.py
```

Validate the package manifest:

```powershell
python -m json.tool packages.json
```

Validate Starship TOML when editing it:

```powershell
python -c "import tomllib, pathlib; tomllib.loads(pathlib.Path('configs/starship/starship.toml').read_text())"
```

## Coding Style & Naming Conventions

Use Python 3.14-compatible code and standard library APIs unless a dependency is justified. Keep indentation at four spaces. Use `snake_case` for functions, methods, and variables; use `PascalCase` for classes. Keep installer behavior manifest-driven when possible instead of hard-coding package logic in the UI.

For JSON manifest entries, use stable IDs such as `Microsoft.PowerShell`, `@openai/codex`, or `configs/yasb/config.yaml`. Prefer explicit install types: default WinGet entries use `winget_args`; npm CLIs use `"install_type": "npm_global"`.

## Testing Guidelines

There is no automated test suite yet. Before submitting changes, run the syntax and manifest validation commands above. For installer logic changes, test with a low-risk package unchecked/checked combination and verify the log output. Do not run destructive install or overwrite flows without confirming backup behavior.

## Commit & Pull Request Guidelines

This folder is not currently initialized as a Git repository, so no historical commit convention exists. Use concise imperative commit messages, for example `Add Gemini CLI manifest entry` or `Support npm global installers`.

Pull requests should include a short summary, changed files, validation commands run, and any manual install behavior tested. Include screenshots only for visible UI changes.

## Security & Configuration Tips

Only add package sources from official documentation or trusted package managers. Be careful with npm package names, especially scoped packages such as `@google/gemini-cli` and `@openai/codex`. Config writes must preserve timestamped backups for existing user files.
