# Kite Herder

**See which of your agents needs you, without checking them one by one.**

You start five Claude Code sessions and go back to your own work.
Four are busy.
The fifth asked you a question twenty minutes ago, in a tab you are not looking at, and it is still waiting.

Kite Herder is a layout for the [Herdr](https://herdr.dev) app on macOS that makes this hard to miss.
Every session is a kite on a string, in a painted sky over your terminals.
At work it flies high and leaves you alone.
When it has a question or gets stuck, it comes down low and large, and a bamboo flute calls if you are looking elsewhere.

![Kite Herder at dusk](preview.png)

| You wonder | You get |
|---|---|
| **Who needs me?** | The low, large kites, marked `?` or `!`. `⌘J` goes to the next one. |
| **What did it say?** | Rest the pointer on a kite to read its last answer, without leaving your place. |
| **Can I leave the others alone?** | Yes, while they fly high. The small kites behind one are its sub-agents. |
| **Where was I?** | `⌘E`, then Enter. |
| **Can I start one more?** | `⌘K`, a few letters of the project, Enter. Storm clouds mean the Mac is at its limit. Point at them to see which programs use it up. |
| **What got done today?** | A lantern on the pond for every session that answered you. |

A green dot is a session that finished and that you have not looked at yet.
A small, pale kite is idle, and the egrets are sessions nobody touched for 24 hours.
Click a kite to go to its session, or the sun or the moon to change between light and dark.

![The same window in the morning](preview-light.png)

## Install

You need a Mac with Apple silicon, Claude Code, and the Herdr app opened at least once.
Kite Herder was made on Herdr 0.1.21 and macOS 27.

Ask your agent:

```text
Read ~/.config/herdr-app/AGENTS.md, then add this layout: github.com/namht1st/kite-herder
```

Or run the installer:

```sh
git clone https://github.com/namht1st/kite-herder.git ~/kite-herder
~/kite-herder/install.sh
```

Then press `⇧⌘L` in Herdr until Kite Herder shows.
Your own layout stays as it is, and `⇧⌘L` brings it back.

To update, run `cd ~/kite-herder && git pull && ./install.sh`.
The installer keeps the theme and the shortcuts you chose.
It does replace the files of this mod, so make your changes in the clone and run it again.

[Đọc bằng tiếng Việt](README.vi.md)

## Keys

| Key | Does |
|---|---|
| `⌘K` | Start a session, or pick up an old one |
| `⇧⌘N` | New workspace from a folder |
| `⌘E` | Recent sessions |
| `⌘J` | Next session that needs you |
| `⌥⌘B` | Show or hide the files |
| `⌥⇧⌘[` `⌥⇧⌘]` | Move the space up or down |

They work in this layout only.

## Options

Settings > Look turns off the painting, the wind, the real hours, the storms and the flutes, each by itself.
With the wind on and a session at work, Herdr takes about 38% of one core while it is in front, and 2 to 3% behind other apps.
On a slow Mac, turn the wind off.

New sessions ask for permission as Claude Code always does.
If you switch on "Skip permission prompts", they start with `--dangerously-skip-permissions` whenever most of your running sessions do.

## What it touches

- **Reads** in `~/.claude`: the running sessions, the end of their transcripts, and your prompt history to suggest folders in `⌘K`. It also lists the folders beside your projects.
- **Runs** `python3`, `git status`, `ps` and `netstat`, and `claude` when you start a session.
- **Writes** its own state in Herdr, and Herdr's light or dark setting when you click the sun or the moon.
- **Network:** none.

The installer adds one section to Herdr's `keys.json` and keeps the old file as `keys.json.before-kite-herder`.
From then on Herdr takes that file as yours and adds no new default shortcuts to it.

## Limits

- Only Claude Code sessions on this Mac have an answer, sub-agents and a context size to show.
- The sun and the moon follow your clock, but rise and set as they do in Hanoi.
- Rings for Claude's quota show only if a Claude Code mod called `usage` keeps those numbers. Without it they stay hidden.

## Remove

Press `⇧⌘L` to go to another layout, then:

```sh
cd ~/.config/herdr-app &&
  rm -r mods/kite-herder \
    layouts/kite-herder.json layouts/kite-herder.png \
    themes/kite-herder-light.json themes/kite-herder-dark.json
```

The `layout:kite-herder` section in `keys.json` does nothing without the layout, so it can stay.

## The picture

In Vietnamese folk pictures, a child herds a buffalo and flies a kite from its back.
The kites of the north carry bamboo flutes that sing in the wind.
You do not have to watch a kite to know how it is doing: you feel it in the string.

The light theme is painted like silk, the dark one like lacquer sprinkled with gold.
Code in `mods/kite-herder/tools` draws every picture and makes the flutes.

## Change it

[RECIPE.md](RECIPE.md) describes the whole layout, for an agent that wants to build it again or change it.
Before you send a pull request, run `bun test`, `python3 test_peek.py` and `python3 test_vitals.py` in `mods/kite-herder`.

## Licence

[MIT](LICENSE).
The fonts, the icons and Herdr's own layout file keep their licences, listed in [NOTICE](NOTICE).
