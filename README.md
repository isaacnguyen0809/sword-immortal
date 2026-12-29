# Kite Herder

**See which of your agents needs you, without checking them one by one.**

You start three sessions in Claude Code and two in Codex, and go back to your own work.
Four are busy.
The fifth asked you a question twenty minutes ago, in a tab you are not looking at, and it is still waiting.

Kite Herder is a layout for the [Herdr](https://herdr.dev) app on macOS that makes this hard to miss.
Every session is a kite on a string, in a painted sky over your terminals.
At work it flies high and leaves you alone.
When it has a question or gets stuck, it comes down low and large, and a bamboo flute calls if you are looking elsewhere.
It reads Claude Code, Codex and Antigravity, and once you mix them, a small icon on each session says whose it is.

![Kite Herder at dusk](preview.png)

| You wonder | You get |
|---|---|
| **Who needs me?** | The low, large kites, marked `?` or `!`. `⌘J` goes to the next one. |
| **What did it say?** | Rest the pointer on a kite to read its last answer, without leaving your place. |
| **Can I leave the others alone?** | Yes, while they fly high. The small kites behind one are its sub-agents. |
| **Where was I?** | `⌘E`, then Enter. |
| **Can I start one more?** | `⌘K`, a few letters of the project, Enter. Tab picks another agent. Storm clouds mean the Mac is at its limit. Point at them to see which programs use it up. |
| **What got done today?** | A lantern on the pond for every session that answered you. |

A green dot is a session that finished and that you have not looked at yet.
A small, pale kite is idle, and the egrets are sessions nobody touched for 24 hours.
Click a kite to go to its session, or the sun or the moon to change between light and dark.

![The same window in the morning](preview-light.png)

## Install

You need a Mac with Apple silicon, the Herdr app opened at least once, and one or more of Claude Code, Codex and Antigravity (`agy`).
Kite Herder was made on macOS 27 with Herdr 0.1.21, Claude Code 2.1, Codex 0.177 and agy 1.6.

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
| `Tab` in `⌘K` | Another agent for the new session, those you used last first |
| `⇧⌘N` | New workspace from a folder |
| `⌘E` | Recent sessions |
| `⌘J` | Next session that needs you |
| `⌥⌘B` | Show or hide the files |
| `⌥⇧⌘[` `⌥⇧⌘]` | Move the space up or down |

They work in this layout only.

## Options

Settings > Look turns off the painting, the wind, the real hours, the storms and the flutes, each by itself.
Switch on "Light by day, dark by night" there and the theme turns at sunrise and at sunset.
If you change it yourself in between, that holds until the next of the two.

With the wind on and a session at work, Herdr takes about 38% of one core while it is in front, and 2 to 3% behind other apps.
On a slow Mac, turn the wind off.

New sessions ask for permission as your agent always does.
If you switch on "Skip permission prompts", a new one skips them whenever most of your running sessions of the same agent do.
Claude Code and Antigravity then start with `--dangerously-skip-permissions`.
Codex starts with `--dangerously-bypass-approvals-and-sandbox`, so it runs without its sandbox too.

## What it touches

- **Reads** in `~/.claude`, `~/.codex` and `~/.gemini/antigravity-cli`: the running sessions, the end of their transcripts, the quota numbers kept there, and your prompt history to suggest folders in `⌘K`. It also lists the folders beside your projects, and asks macOS which files Codex and Antigravity have open.
- **Runs** `python3`, `git status`, `ps` and `netstat`, and your agent when you start a session.
- **Writes** its own state in Herdr, and Herdr's light or dark setting: when you click the sun or the moon, and at sunrise and sunset if you switched that on.
- **Network:** none.

The installer adds one section to Herdr's `keys.json` and keeps the old file as `keys.json.before-kite-herder`.
From then on Herdr takes that file as yours and adds no new default shortcuts to it.

## Limits

- Only sessions of Claude Code, Codex and Antigravity on this Mac have an answer, sub-agents and a context size to show. Any other agent Herdr knows has a kite and its state, but no words.
- Those words come from files the agents keep for themselves. If an update changes them, the words of that agent can go missing until Kite Herder catches up. Its kites stay.
- When you type `codex` in a terminal yourself, its words show only if its name and folder fit a single session. A Codex started with `⌘K` does not depend on that.
- The sun and the moon follow your clock, but rise and set as they do in Hanoi.
- The quota rings belong to the agent whose session is in front. Codex keeps its numbers itself, Claude Code only with a mod called `usage`, and Antigravity not at all. While the one in front keeps none, another agent's rings stay, with its icon beside them. Without any numbers they are hidden.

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
To make it read one more agent, add a file to `mods/kite-herder/readers`; `__init__.py` there says what it has to answer.
Before you send a pull request, run `bun test`, `python3 test_peek.py`, `python3 test_readers.py` and `python3 test_vitals.py` in `mods/kite-herder`.

## Licence

[MIT](LICENSE).
The fonts, the icons and Herdr's own layout file keep their licences, listed in [NOTICE](NOTICE).
