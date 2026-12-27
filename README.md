# Yapfast, with Prisma's look

[Yapfast](https://github.com/yapfast/yapfast) is a light Discord client written in Rust. This repository dresses it
for the Prisma desktop: its own icon (window, menu, tray), a theme of dark glass with iridescent light, and Spanish.

It is not a copy of its code. Everything here goes through what Yapfast already lets a person change, so the
program stays the official one, signed by its authors, and gets each new version the day it comes out.

## Install or update

Linux (AppImage; needs `openssl` and `fuse3`):

```
python3 install.py
```

It downloads the newest release, checks its signature and its sum, and dresses it. Run it again to update, or let
Yapfast do it: Settings → About → Update and restart.

Windows, over the Yapfast already installed, once it is closed:

```
powershell -ExecutionPolicy Bypass -File install.ps1
```

`layout.json`, its settings, is kept beside itself as `layout.json.before-prisma`.

## Plugins

Settings → Plugins → Marketplace. **Better Folders** and **Fake Nitro** are there; install them from the program, which
shows what each may do. Third-party clients and plugins like these go against Discord's terms: an account can be
sanctioned for them.

## What is here

| | |
| --- | --- |
| `icon/` | `icon.svg` and `tray.svg`, and what is drawn from them |
| `theme/` | The theme. `yapfast theme check theme` checks it; `yapfast --preview --theme-dev theme` shows it with sample chats, again each time it is saved |
| `settings.json` | What is set in Yapfast |

The window is see-through on Linux only; Yapfast does not do it on Windows yet.
