#!/usr/bin/env python3
"""Yapfast with Prisma's look, on Linux: python3 install.py

Installs the newest official Yapfast (or updates it), checked against the project's own signature,
and dresses it: icon, tray icon, theme and Spanish. Nothing of Yapfast is modified, so it keeps
updating itself too: Settings > About > Update and restart. Run it again at any time.
"""
import base64, hashlib, json, os, platform, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

RELEASES = "https://api.github.com/repos/yapfast/yapfast/releases?per_page=10"
# packaging/keys/*.pub of github.com/yapfast/yapfast: nightly, stable and its spare.
KEYS = ["RWRjSg26a6eTf7rF6tw9H6deDXUQ/U/CucCp+z99NGNwqj4mQ8aBOcEF",
        "RWQdPktdUnchMn4AQWKHvKM9U1q8HLPO6MevrkGBHnAdO/IZJHqYWcHe",
        "RWSSOPUTY0ffWQ9/86IV5FWDM1jjFhtqfEehsektBD7fVh5BsBDZ7afD"]
PLUGIN = "io.github.xxkuroikenshixx.columnas"
APP_ID = "io.github.yapfast.Yapfast"
here = Path(__file__).resolve().parent
share = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
image = share / "yapfast-prisma" / "Yapfast.AppImage"
data = share / "yapfast"


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "yapfast-prisma"}), timeout=60)


def signed(content, signature):
    """Whether a minisign signature of this content was made by one of KEYS."""
    lines = signature.decode().splitlines()
    sig = base64.b64decode(lines[1])
    for key in map(base64.b64decode, KEYS):
        if sig[2:10] != key[2:10]:
            continue
        message = hashlib.blake2b(content).digest() if sig[:2] == b"ED" else content
        with tempfile.TemporaryDirectory() as t:
            files = {"key": bytes.fromhex("302a300506032b6570032100") + key[10:], "sig": sig[10:], "msg": message}
            for name, value in files.items():
                Path(t, name).write_bytes(value)
            return subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", "key", "-rawin",
                                   "-in", "msg", "-sigfile", "sig"], cwd=t, capture_output=True).returncode == 0
    return False


def download():
    release = next(r for r in json.load(fetch(RELEASES)) if not r["draft"])
    tag = release["tag_name"]
    if image.exists() and tag.lstrip("v") in run("--version"):
        return print(f"Yapfast {tag} is already the newest")
    assets = {a["name"]: a["browser_download_url"] for a in release["assets"]}
    name = next(n for n in assets if n.endswith(f"-{platform.machine()}.AppImage"))
    sums = fetch(assets["SHA256SUMS.txt"]).read()
    if not signed(sums, fetch(assets["SHA256SUMS.txt.minisig"]).read()):
        sys.exit("The signature of the release is not Yapfast's: nothing was installed")
    want = re.search(rf"^([0-9a-f]{{64}}) [ *]{re.escape(name)}$", sums.decode(), re.M)[1]
    print(f"Downloading {name}")
    image.parent.mkdir(parents=True, exist_ok=True)
    new = image.with_suffix(".new")
    digest = hashlib.sha256()
    with fetch(assets[name]) as source, new.open("wb") as out:
        while chunk := source.read(1 << 20):
            digest.update(chunk)
            out.write(chunk)
    if digest.hexdigest() != want:
        new.unlink()
        sys.exit("The download does not match the signed sums: nothing was installed")
    new.chmod(0o755)
    new.replace(image)


def run(*args):
    return subprocess.run([str(image), *args], capture_output=True, text=True).stdout


def running():
    return subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "yapfast"], capture_output=True).returncode == 0


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def plug():
    """Installs the plugin the way Yapfast files one itself (crates/yapfast-plugins/src/store.rs)."""
    files = {"plugin.js": (here / "plugin.js").read_bytes(), "manifest.json": (here / "yapfast-plugin.json").read_bytes()}
    script, manifest = (hashlib.sha256(files[name]).hexdigest() for name in ("plugin.js", "manifest.json"))
    address = hashlib.sha256(f"{script}:{manifest}".encode()).hexdigest()
    root = data / "plugins"
    lock = json.loads((root / "lock.json").read_text()) if (root / "lock.json").exists() else {"version": 1, "plugins": {}}
    old = lock["plugins"].get(PLUGIN, {})
    folder = root / "store" / address
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (folder / name).write_bytes(content)
    lock["plugins"][PLUGIN] = {"source": "https://github.com/xXKuroiKenshiXx/yapfast-prisma", "path": "", "ref": "main",
                               "rev": script[:40], "origin": "url", "store": address, "script_sha256": script,
                               "manifest_sha256": manifest, "enabled": old.get("enabled", True)}
    write(root / "lock.json", json.dumps(lock, indent=2))
    if old.get("store", address) != address:
        shutil.rmtree(root / "store" / old["store"], ignore_errors=True)


def dress(keep=False):
    """keep: what the person chose since the first time stays."""
    keep = keep and (data / "application-icon.png").exists()
    data.mkdir(parents=True, exist_ok=True)
    for name in ("application-icon.png", "tray-icon.png"):
        shutil.copy(here / "icon" / name, data / name)
    done = subprocess.run([str(image), "theme", "install", str(here), "--data-dir", str(data)], capture_output=True, text=True)
    # Installed before from another copy of this folder: Yapfast keeps that one.
    if done.returncode and "already uses" not in done.stdout + done.stderr:
        sys.exit("The theme was not installed:\n" + done.stdout + done.stderr)
    plug()
    file = data / "layout.json"
    layout = json.loads(file.read_text()) if file.exists() else {}
    # The theme's glass needs the GPU renderer; a choice already made stays.
    added = "gpu_rendering" not in layout
    layout.setdefault("gpu_rendering", True)
    if keep and added:
        write(file, json.dumps(layout, indent=2, ensure_ascii=False))
    if not keep:
        wanted = json.loads((here / "settings.json").read_text())
        # The sounds chosen for other themes stay.
        wanted["theme_sounds"] = {**layout.get("theme_sounds", {}), **wanted["theme_sounds"]}
        layout.update(wanted)
        write(file, json.dumps(layout, indent=2, ensure_ascii=False))

    # Wayland takes a window's icon from the entry named like the app.
    icon = share / "icons/hicolor/scalable/apps" / f"{APP_ID}.svg"
    icon.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(here / "icon/icon.svg", icon)
    write(share / "applications" / f"{APP_ID}.desktop", f"""[Desktop Entry]
Type=Application
Name=Yapfast
GenericName=Chat
Comment=Chat and voice for Discord
Comment[es]=Chat y voz para Discord
TryExec={image}
Exec="{image}" --open-link %u
Icon={APP_ID}
Terminal=false
Categories=Network;InstantMessaging;Chat;
MimeType=x-scheme-handler/yapfast;
Keywords=Discord;Voice;
StartupWMClass={APP_ID}
""")
    # Yapfast leaves the entry and the icon alone when another entry already runs its AppImage.
    write(share / "applications/yapfast-prisma.desktop", f"""[Desktop Entry]
Type=Application
Name=Yapfast (managed by yapfast-prisma)
Exec="{image}"
NoDisplay=true
""")


if __name__ == "__main__":
    if running():
        sys.exit("Close Yapfast first (also from its tray icon): it would write its own settings over these")
    download()
    dress(keep="--keep" in sys.argv)
    print("Yapfast is ready, with Prisma's look")
