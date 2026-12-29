# Sword Immortal

A layout for the [Herdr](https://herdr.dev) app on macOS that shows which of your agents needs you.
Every session of Claude Code, Codex or Antigravity is a flying sword, and a swordsman on a peak commands them all without a string.

![Sword Immortal, dark](preview.png)
![Sword Immortal, light](preview-light.png)

[Tiếng Việt](README.vi.md)

## What the swords say

| The sword | The session |
| --- | --- |
| stands upright and glows, its name below, with `?` or `!` | needs you |
| flies level, a dragon, lotus, wave, feather, ribbon or streak of light behind it | is working |
| leans, with a green dot | is finished, and you have not looked yet |
| is planted dim in the hills | is idle |
| stands in the tomb of swords on the far hill | was left alone for over 24 hours |

- A spark flies back to the swordsman's hand when a session answers. The whole sword flies back when a session ends.
- Small swords around a larger one are its sub-agents.
- The sky follows your clock through dawn, day, dusk and night. A click on the sun or the moon switches between light and dark.
- The headline over the list is in Vietnamese: "kiếm gọi bạn" (swords call you), "đã xong" (finished), "Thanh tịnh" (all quiet).

## Install

```sh
git clone https://github.com/isaacnguyen0809/sword-immortal.git
cd sword-immortal
bash install-sword-immortal.sh
```

Then press `cmd-shift-L` in Herdr until Sword Immortal shows. The installer adds files and one section of `keys.json`; it does not change your other layouts or your own shortcuts.
Herdr loads a new font when it starts or when the look changes, so if the headline has the wrong letters, switch the layout once more.

Mods run unsandboxed, with your user's rights. This one reads the agents' session files on this Mac to know what each session does, and sends nothing over the network.

| Key | What it does |
| --- | --- |
| `cmd-k` | start or resume a session |
| `cmd-j` | go to the next session that needs you |
| `cmd-e` | recent sessions |
| `cmd-shift-n` | new workspace from a folder |
| `cmd-alt-b` | files |

To remove it, switch to another layout, then delete `mods/sword-immortal`, `layouts/sword-immortal.*`, `themes/sword-immortal-*.json` and the `layout:sword-immortal` section of `keys.json` in `~/.config/herdr-app`.

## Build

`mods/sword-immortal` is generated from `mods/kite-herder` and the paintings in `concepts/sword-immortal/art`:

```sh
concepts/sword-immortal/build.sh path/to/python   # needs numpy, pillow, scipy and Google Chrome
```

Change the scripts in `concepts/sword-immortal`, not the generated mod. In the mod's folder, `bun test`, `python3 test_peek.py`, `python3 test_readers.py` and `python3 test_vitals.py` check it.

With 20 sessions, the wind forced on and the window behind others, it took 22 to 24% of one core on an M1 Pro, and Kite Herder 25%. It was not measured with the window in front.

## Credits

This is a derivative of [Kite Herder](https://github.com/namht1st/kite-herder) by namht1st, under the MIT licence, and its history is kept here. The state logic, sidebar, gauges, launcher and session readers are Kite Herder's; it is also included (`install.sh`, [RECIPE.md](RECIPE.md)).
The source paintings were made with an image generator. Fonts, icons and other parts are listed in [NOTICE](NOTICE).
