# Sword Immortal

**See which of your coding agents needs you, without checking them one by one.**

Sword Immortal is a layout for the [Herdr](https://herdr.dev) app on macOS.
Every session of Claude Code, Codex or Antigravity is a flying sword in a painted xianxia sky over your terminals, and one swordsman commands them all by will alone, without a string.
At work a sword flies past and leaves you alone.
When it needs you it stands upright and glows, with its name below, and a flute calls if you are looking elsewhere.

![Swords flying, calling and coming home](docs/flight.webp)

![Sword Immortal at night](preview.png)

[Đọc bằng tiếng Việt](README.vi.md)

## Read the sky

| A sword that | Is a session that |
|---|---|
| stands upright and glows, marked `?` or `!`, its name below | **needs you**: it asked a question, wants permission or is stuck |
| flies level with a dragon, lotus, wave, feather, ribbon or streak of light | is working |
| leans, with a green dot | has finished, and you have not looked yet |
| is planted dim in the hills | is idle |
| rests in the tomb of swords, far right | nobody touched for 24 hours |

- Small swords behind a larger one are its sub-agents.
- A spark flies to the swordsman's hand when a session answers, and the whole sword flies home when a session closes.
- Each space has its own color, and each session answered today leaves a glowing pill on the pond.

| You want to | Do this |
|---|---|
| go to a session | click its sword |
| go to the next one that needs you | press `⌘J` |
| read its last answer without leaving your place | rest the pointer on its sword |
| start a session, or resume one | press `⌘K`, type a few letters of the project, press Enter |
| change between light and dark | click the sun or the moon |

The headline over the list is in Vietnamese: *kiếm gọi bạn* (swords call you), *đã xong* (finished) and *Thanh tịnh* (all quiet).

### Weather

Ink clouds drift in when your Mac works hard, and rain and lightning follow when it is out of breath.
Point at the clouds to see which programs use it up.

![Clouds at night and by day](docs/storm.png)

### Light theme

The sky follows your clock through dawn, day, dusk and night.

![Sword Immortal by day](preview-light.png)

## Install

You need a Mac with Apple silicon, the Herdr app opened at least once, and one or more of Claude Code, Codex and Antigravity (`agy`).
It was made with Herdr 0.1.21.

```sh
git clone --depth 1 https://github.com/isaacnguyen0809/sword-immortal.git ~/sword-immortal
~/sword-immortal/install-sword-immortal.sh
```

Then press `⇧⌘L` in Herdr until Sword Immortal shows.
Your own layout stays as it is, and `⇧⌘L` brings it back.
If the headline shows in a plain font, switch the layout once more: Herdr loads new fonts when the look changes.

To update:

```sh
cd ~/sword-immortal && git pull && ./install-sword-immortal.sh
```

The installer keeps the theme and the shortcuts you chose, but replaces the files of this mod.

## Keys

| Key | Does |
|---|---|
| `⌘K` | Start a session, or pick up an old one. `Tab` picks another agent |
| `⌘J` | Next session that needs you |
| `⌘E` | Recent sessions |
| `⇧⌘N` | New workspace from a folder |
| `⌥⌘B` | Show or hide the files |
| `⌥⇧⌘[` `⌥⇧⌘]` | Move the space up or down |

They work in this layout only.

## Options

In Herdr, open Settings > Look.

| Option | Default | Does |
|---|---|---|
| Sky | On | The painting over the window |
| Wind | On | Lets the swords, the mist and the sparks move |
| Real hours | On | The light of the sky follows your clock |
| Light by day, dark by night | Off | Changes the theme at sunrise and sunset |
| Storms | On | Clouds when this Mac runs hot or short of memory |
| Flutes | On | A note when a session needs you |
| Group threads by | Space | By space, or by what needs you first |
| Quick look | On | The last answer when you rest on a sword |
| Skip permission prompts | Off | See below |
| Pane gaps | 4 | Space between split panes |

**Skip permission prompts** removes a safety check.
A new session then starts without asking whenever most of your running sessions of the same agent do, and Codex also runs without its sandbox.

On a slow Mac, turn the wind off.
With 20 sessions, the wind on and the window behind others, Herdr took 22 to 24% of one core on an M1 Pro.
It was not measured with the window in front.

## What it touches

Herdr mods are not sandboxed: they run with your user's rights, so it is worth knowing what this one does.

- **Reads** in `~/.claude`, `~/.codex` and `~/.gemini/antigravity-cli`: the running sessions, the end of their transcripts, the quota numbers kept there, and your prompt history to suggest folders in `⌘K`. It also lists the folders beside your projects, and asks macOS which files Codex and Antigravity have open.
- **Runs** `python3`, `git status`, `ps` and `netstat`, and your agent when you start a session.
- **Writes** its own state in Herdr, and Herdr's light or dark setting when you click the sun or the moon, or at sunrise and sunset if you switched that on.
- **Network:** none.

The installer adds one section to Herdr's `keys.json` and keeps the old file as `keys.json.before-sword-immortal`.

## Limits

- Only sessions of Claude Code, Codex and Antigravity on this Mac show an answer, sub-agents and a context size. Any other agent Herdr knows has a sword and its state, but no words.
- Those words come from files the agents keep for themselves, so an update of an agent can make them go missing. Its swords stay.
- The sun and the moon rise and set as they do in Hanoi.
- The quota rings show only when the agent in front keeps its numbers: Codex does, Claude Code only with a mod called `usage`, Antigravity does not.

## Remove

Press `⇧⌘L` to go to another layout, then:

```sh
cd ~/.config/herdr-app &&
  rm -r mods/sword-immortal \
    layouts/sword-immortal.json layouts/sword-immortal.png \
    themes/sword-immortal-light.json themes/sword-immortal-dark.json
```

The `layout:sword-immortal` section in `keys.json` does nothing without the layout, so it can stay.

## Change it

`mods/sword-immortal` is generated, so edit the scripts and not the mod.

| Path | Holds |
|---|---|
| `concepts/sword-immortal/art` | the source paintings |
| `concepts/sword-immortal/mod_art.py`, `kiem_art.py`, `sang.py`, `may.py` | the sky, the swords, the light look and the clouds |
| `concepts/sword-immortal/tao.py`, `kiem_mod.py` | the code, layout, themes, keys and installer, made from `mods/kite-herder` |
| `mods/sword-immortal` | the result, which the installer copies |

To build it you need Google Chrome and a Python with `numpy`, `pillow` and `scipy`:

```sh
python3 -m venv .venv && .venv/bin/pip install numpy pillow scipy
concepts/sword-immortal/build.sh "$PWD/.venv/bin/python"
```

Then check it, with [Bun](https://bun.sh) for the first line:

```sh
cd mods/sword-immortal
bun test
python3 test_peek.py && python3 test_readers.py && python3 test_vitals.py
```

## Credits

Sword Immortal is built on [Kite Herder](https://github.com/namht1st/kite-herder) by [namht1st](https://github.com/namht1st), whose history is kept here.
Reading the agents, the sidebar, the launcher, the gauges, the weather and the flutes are Kite Herder's work.
The swords, the skies, the clouds, the themes and the headline are new.
Kite Herder itself is still in this repository, with its headline font changed; its [RECIPE.md](RECIPE.md) describes how the layout works.

The source paintings were made with an AI image generator.

## License

[MIT](LICENSE).
The fonts, the icons and Herdr's own layout file keep their licenses, listed in [NOTICE](NOTICE).
