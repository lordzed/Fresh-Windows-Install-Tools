from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from tkinter import BooleanVar, StringVar, Tk, messagebox
from tkinter import ttk


APP_ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = APP_ROOT / "packages.json"


class InstallerApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("Windows Setup Installer")
        self.root.geometry("860x620")
        self.root.minsize(760, 520)

        self.manifest = self.load_manifest()
        self.package_vars: dict[str, BooleanVar] = {}
        self.install_packages_var = BooleanVar(value=True)
        self.apply_configs_var = BooleanVar(value=True)
        self.overwrite_configs_var = BooleanVar(value=True)
        self.start_after_var = BooleanVar(value=False)
        self.status_var = StringVar(value="Ready")
        self.events: queue.Queue[str] = queue.Queue()

        self.build_ui()
        self.check_prerequisites()
        self.root.after(100, self.drain_events)

    def load_manifest(self) -> dict:
        if not MANIFEST_PATH.exists():
            messagebox.showerror("Missing manifest", f"Could not find {MANIFEST_PATH}")
            raise SystemExit(1)
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)

        header = ttk.Frame(self.root, padding=(18, 16, 18, 8))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        title = ttk.Label(header, text="Windows Setup Installer", font=("Segoe UI", 18, "bold"))
        title.grid(row=0, column=0, sticky="w")
        subtitle = ttk.Label(
            header,
            text="Install selected apps, then copy your GlazeWM and YASB configuration templates.",
        )
        subtitle.grid(row=1, column=0, sticky="w", pady=(4, 0))

        options = ttk.LabelFrame(self.root, text="Options", padding=12)
        options.grid(row=1, column=0, sticky="ew", padx=18, pady=(4, 10))
        for index in range(4):
            options.columnconfigure(index, weight=1)

        ttk.Checkbutton(options, text="Install packages", variable=self.install_packages_var).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Checkbutton(options, text="Apply configs", variable=self.apply_configs_var).grid(
            row=0, column=1, sticky="w"
        )
        ttk.Checkbutton(options, text="Overwrite configs with backup", variable=self.overwrite_configs_var).grid(
            row=0, column=2, sticky="w"
        )
        ttk.Checkbutton(options, text="Start apps after install", variable=self.start_after_var).grid(
            row=0, column=3, sticky="w"
        )

        content = ttk.PanedWindow(self.root, orient="horizontal")
        content.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 10))

        package_frame = ttk.LabelFrame(content, text="Packages", padding=12)
        log_frame = ttk.LabelFrame(content, text="Log", padding=12)
        content.add(package_frame, weight=1)
        content.add(log_frame, weight=2)

        package_frame.columnconfigure(0, weight=1)
        for row, package in enumerate(self.manifest.get("packages", [])):
            var = BooleanVar(value=bool(package.get("selected", True)))
            self.package_vars[package["id"]] = var

            item = ttk.Frame(package_frame, padding=(0, 0, 0, 10))
            item.grid(row=row, column=0, sticky="ew")
            item.columnconfigure(0, weight=1)
            ttk.Checkbutton(item, text=package["name"], variable=var).grid(row=0, column=0, sticky="w")
            ttk.Label(item, text=package.get("description", ""), wraplength=280).grid(
                row=1, column=0, sticky="w", padx=(24, 0), pady=(2, 0)
            )
            ttk.Label(item, text=package["id"], foreground="#555555").grid(
                row=2, column=0, sticky="w", padx=(24, 0), pady=(2, 0)
            )

        self.log = ttk.Treeview(log_frame, columns=("message",), show="headings", height=18)
        self.log.heading("message", text="Events")
        self.log.column("message", width=460, anchor="w")
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=scrollbar.set)
        self.log.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        footer = ttk.Frame(self.root, padding=(18, 0, 18, 16))
        footer.grid(row=3, column=0, sticky="ew")
        footer.columnconfigure(0, weight=1)

        ttk.Label(footer, textvariable=self.status_var).grid(row=0, column=0, sticky="w")
        ttk.Button(footer, text="Check Prerequisites", command=self.check_prerequisites).grid(
            row=0, column=1, padx=(8, 0)
        )
        ttk.Button(footer, text="Open Config Folder", command=self.open_yasb_config_folder).grid(
            row=0, column=2, padx=(8, 0)
        )
        self.install_button = ttk.Button(footer, text="Run Installer", command=self.run_installer)
        self.install_button.grid(row=0, column=3, padx=(8, 0))

    def check_prerequisites(self) -> None:
        winget = shutil.which("winget")
        git = shutil.which("git")
        node = shutil.which("node")
        npm = self.find_npm()
        self.append_log(f"WinGet: {winget or 'not found'}")
        self.append_log(f"Git: {git or 'not found'}")
        self.append_log(f"Node.js: {node or 'not found'}")
        self.append_log(f"npm: {npm or 'not found'}")
        if winget:
            self.status_var.set("Ready")
        else:
            self.status_var.set("WinGet was not found. Package installation will fail until App Installer is available.")

    def run_installer(self) -> None:
        self.install_button.configure(state="disabled")
        self.status_var.set("Running installer...")
        worker = threading.Thread(target=self.install_worker, daemon=True)
        worker.start()

    def install_worker(self) -> None:
        try:
            if self.install_packages_var.get():
                self.install_selected_packages()
            if self.apply_configs_var.get():
                self.apply_config_files()
                self.apply_profile_snippets()
            if self.start_after_var.get():
                self.run_post_install_commands()
            self.events.put("DONE: Installer finished")
        except Exception as exc:
            self.events.put(f"ERROR: {exc}")
        finally:
            self.events.put("ENABLE_BUTTON")

    def install_selected_packages(self) -> None:
        for package in self.manifest.get("packages", []):
            if not self.package_vars[package["id"]].get():
                self.events.put(f"SKIP: {package['name']}")
                continue

            install_type = package.get("install_type", "winget")
            if install_type == "winget":
                if not shutil.which("winget"):
                    raise RuntimeError("WinGet is not available in PATH.")
                command = ["winget", *package["winget_args"]]
            elif install_type == "npm_global":
                npm = self.find_npm()
                if not npm:
                    raise RuntimeError(
                        f"npm is not available. Install Node.js LTS first, then rerun {package['name']}."
                    )
                command = [npm, "install", "-g", package["npm_package"]]
            else:
                raise RuntimeError(f"Unsupported install type for {package['name']}: {install_type}")

            self.events.put(f"RUN: {' '.join(command)}")
            self.run_command(command)

    def apply_config_files(self) -> None:
        for config_file in self.manifest.get("config_files", []):
            source = APP_ROOT / config_file["source"]
            target = Path(os.path.expandvars(config_file["target"])).expanduser()
            if not source.exists():
                raise FileNotFoundError(f"Missing config template: {source}")

            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if not self.overwrite_configs_var.get():
                    self.events.put(f"SKIP: {config_file['name']} already exists at {target}")
                    continue
                backup = self.backup_path(target)
                shutil.copy2(target, backup)
                self.events.put(f"BACKUP: {target} -> {backup}")

            shutil.copy2(source, target)
            self.events.put(f"COPY: {config_file['name']} -> {target}")

    def apply_profile_snippets(self) -> None:
        for snippet in self.manifest.get("profile_snippets", []):
            target = Path(os.path.expandvars(snippet["target"])).expanduser()
            marker = snippet["marker"]
            lines = snippet["lines"]
            target.parent.mkdir(parents=True, exist_ok=True)

            existing = ""
            if target.exists():
                existing = target.read_text(encoding="utf-8", errors="replace")
                if marker in existing:
                    self.events.put(f"SKIP: {snippet['name']} already exists in {target}")
                    continue
                backup = self.backup_path(target)
                shutil.copy2(target, backup)
                self.events.put(f"BACKUP: {target} -> {backup}")

            prefix = "" if not existing or existing.endswith(("\n", "\r\n")) else "\n"
            block = "\n".join(lines)
            with target.open("a", encoding="utf-8", newline="\n") as profile:
                profile.write(f"{prefix}\n{block}\n")
            self.events.put(f"APPEND: {snippet['name']} -> {target}")

    def run_post_install_commands(self) -> None:
        for command_info in self.manifest.get("post_install_commands", []):
            command = command_info["command"]
            if not shutil.which(command[0]):
                self.events.put(f"SKIP: {command_info['name']} ({command[0]} not found)")
                continue
            self.events.put(f"RUN: {command_info['name']}")
            self.run_command(command, check=False)

    def run_command(self, command: list[str], check: bool = True) -> None:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert process.stdout is not None
        for line in process.stdout:
            line = line.strip()
            if line:
                self.events.put(line)
        return_code = process.wait()
        if check and return_code != 0:
            raise RuntimeError(f"Command failed with exit code {return_code}: {' '.join(command)}")
        self.events.put(f"EXIT {return_code}: {' '.join(command)}")

    def find_npm(self) -> str | None:
        npm = shutil.which("npm")
        if npm:
            return npm

        candidates = [
            Path(os.path.expandvars("%ProgramFiles%/nodejs/npm.cmd")),
            Path(os.path.expandvars("%ProgramFiles(x86)%/nodejs/npm.cmd")),
            Path(os.path.expandvars("%LOCALAPPDATA%/Programs/nodejs/npm.cmd")),
        ]
        for candidate in candidates:
            if candidate.exists():
                return str(candidate)
        return None

    def backup_path(self, target: Path) -> Path:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return target.with_name(f"{target.name}.{stamp}.bak")

    def open_yasb_config_folder(self) -> None:
        path = Path(os.path.expandvars("%USERPROFILE%/.config/yasb")).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        os.startfile(path)

    def drain_events(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event == "ENABLE_BUTTON":
                self.install_button.configure(state="normal")
                continue
            if event.startswith("DONE:"):
                self.status_var.set(event.removeprefix("DONE:").strip())
            elif event.startswith("ERROR:"):
                self.status_var.set(event)
            self.append_log(event)
        self.root.after(100, self.drain_events)

    def append_log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log.insert("", "end", values=(f"[{timestamp}] {message}",))
        self.log.yview_moveto(1.0)


def main() -> None:
    root = Tk()
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    InstallerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
