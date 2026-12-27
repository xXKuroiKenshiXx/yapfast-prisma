# Yapfast, with Prisma's look

[Yapfast](https://github.com/yapfast/yapfast) is a light Discord client written in Rust. This repository dresses it
for the Prisma desktop: its own icon (window, menu, tray), a second column of servers, a theme of dark glass with iridescent light, and Spanish.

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

## From inside Yapfast

The theme and the plugin are at the root, so `https://github.com/xXKuroiKenshiXx/yapfast-prisma` can be pasted as it
is in the themes' and in the plugins' "GitHub repository" field. The icon and Spanish come only with the installers.

## Columnas

`plugin.js` is a plugin of its own, installed and turned on by both installers. It adds a second column of servers
beside Discord's list that is always there. What goes in it is said with Discord's own folders: the servers of each
folder stand in the second column, in the same order, and the rest stay in the first. Since folders belong to the
account, every computer shows the same. Right-click a folder → *Pasar a la otra columna* sends it to the other one.

Yapfast lets plugins draw one extra column, so there are two side by side and no more. Turn Better Folders off if it
is on: only one plugin's column shows at a time.

`node test.mjs` tries it without Yapfast.

## Other plugins

Settings → Plugins → Marketplace; Yapfast shows what each may do. Third-party clients and plugins go against Discord's
terms: an account can be sanctioned for them.

## What is here

| | |
| --- | --- |
| `icon/` | `icon.svg` and `tray.svg`, and what is drawn from them |
| `plugin.js`, `yapfast-plugin.json` | Columnas |
| `theme.json`, `art/`, `preview.png` | The theme. `yapfast theme check .` checks it; `yapfast --preview --theme-dev .` shows it with sample chats, again each time it is saved |
| `settings.json` | What is set in Yapfast |

The window is see-through on Linux only; Yapfast does not do it on Windows yet.
