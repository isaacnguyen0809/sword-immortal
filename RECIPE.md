# Kite Herder

See which of your agents needs you, without checking them one by one.
Every session of Claude Code, Codex or Antigravity is a kite on a string, in a painted sky over your terminals.
At work it flies high and leaves you alone.
When it has a question or gets stuck, it comes down low and large, and a bamboo flute calls if you are looking elsewhere.
Below the sky are your terminals, a sidebar with a card for each space, and a lotus pond with gauges for this Mac.

![Kite Herder](preview.png)

## What you see

- **Sky:** a 124 px band over the whole window, a silk painting in the light theme and lacquer with sprinkled gold in the dark one.
- It has a dawn, a day, a dusk and a night that fade into each other, a sun or a moon that rises and sets as in Hanoi but by the person's own clock, and the moon shows the real lunar day.
- The herder's hand holds a string for every thread; a kite keeps its shape and place for as long as its thread lives, and its color is the color of its space.
- **Sidebar:** 320 px wide (250 to 460), with how many threads need you on top in Newsreader italic, then one card for each space with its own painted kite, and the threads as rows on that card.
- A row has at most two lines: the title with its age, and what the thread says or does; a long context, sub-agents and merge requests follow in small grey text.
- Once the threads are of two or more agents, each row has its agent's icon before the age.
- One column at the left holds the state: a filled `?` or `!` is new, an outlined one was seen, a green tick is finished, a ring is working, and an idle thread has no sign.
- **Foot:** 186 px, with rings for the quota of the agent in front (Codex notes its own, Claude's needs a Claude Code mod called `usage`, Antigravity keeps none, and then another agent's stay with its icon), CPU, memory and disk, then network and VPN on one line, over a lotus pond with a lantern for every session that answered today.
- **Header:** a 38 px strip over the terminal with the thread's kite, title and folder, its uncommitted files and a Files button.
- **Panes:** 4 px apart by default, with 11 px corners, on the `chrome` color.
- **Colors:** the themes `kite-herder-light` (`#FAF9FB`, text `#2B2838`, `chrome` `#E9E7EF`) and `kite-herder-dark` (`#171513`, text `#EAE3D5`, `chrome` `#0C0D0F`).
- The sky and the pond fade into the theme's `chrome`, so any other theme fits as well.
- Kites use eight pigments: `#C9432E`, `#3A56A6`, `#DD9A26`, `#27877C`, `#7650B8`, `#D65D86`, `#3E93C2` and `#6E9A3C`.
- **Type:** Geist, a semibold cut of it called Kite Herder Title for titles, and Kite Herder Display (Newsreader italic) for headlines; the terminals keep the person's font.

## How it behaves

- **Asks or blocked:** the kite is big and low with a `?` or `!` seal, the row turns amber, and a bamboo flute plays the note of that space when the thread isn't on screen.
- **Working:** the kite is high in the wind, a letter climbs its string when the work begins, and the row says what the thread does.
- **Done:** a light comes down the string, the kite gets a green dot and the row a green tick until you look at it.
- **Idle:** the kite is small and pale.
- After 24 hours without a change the thread becomes an egret, last and dimmed on its card; a click on the egrets opens every card.
- Running sub-agents are up to six small kites under their thread's kite.
- Pointing at a kite or a row shows the last answer; a click goes there; pointing at a space's name lights its kites.
- While a question has no answer yet, the answer before it shows in grey and says so.
- A click on a space's name folds its card, option-click folds all, and dragging it moves the space.
- CPU at 90% for 15 s or macOS memory pressure brings clouds, critical pressure or a minute at 95% brings rain and lightning; pointing at the clouds names the programs behind it.
- A click on the sun or the moon switches between light and dark.
- `cmd-k` starts or resumes a session, with the agent used last in that folder; Tab there, or a click on its icon, takes another one, those used last first, and a resumed session keeps its own.
- `cmd-shift-n` makes a space from a folder, `cmd-e` lists recent threads, `cmd-j` goes to the next thread that needs you, `cmd-alt-b` shows the files, and `cmd-alt-shift-[` and `]` move the space.
- Settings > Look turns off the sky, wind, real hours, storms, flutes and quick look, groups threads by space or by state, and sets the pane gaps.
- The wind and every effect stop while the window isn't in front.

## Built from

- `layouts/kite-herder.json` is Herdr's main layout with its own sidebar and header, made by `tools/layout.py`: root column → `sky`, `body` row → `sidebar` column (`sidebar-top`, `sidebar-list`, `sidebar-foot`) and `work` column (`head`, `work-body` with the panes and a side panel, `work-bottom`).
- One mod, `kite-herder`, draws every part; the layout says which in `props.part`: `sky`, `top`, `list`, `foot`, `head`, `pane`, `card`, `launch` or `recent`.
- The side panel shows Herdr's own `files` and `changes`.
- `threads.js` decides each thread's state, `kites.js` where it flies, `sky.js` draws the band, `side.js` the list, `foot.js` and `pond.js` the gauges and the pond, `head.js` the header, `pick.js` with `launch.js` and `recent.js` the two boxes.
- `peek.py` asks one reader for each agent in `readers/`, and all of them answer with the same facts (`readers/__init__.py` lists them); it also reads the names of project folders, and writes nothing.
- `readers/claude.py` reads the session registry, the ends of transcripts, `history.jsonl` and the cached quota under `~/.claude` (or `CLAUDE_CONFIG_DIR`).
- `readers/codex.py` reads the rollouts, `session_index.jsonl` and `history.jsonl` under `~/.codex` (or `CODEX_HOME`), and `readers/antigravity.py` the transcripts, `history.jsonl` and `conversation_summaries.db` under `~/.gemini/antigravity-cli`.
- Claude Code lists its sessions by process; for the other two macOS says which session file the program in a terminal has open.
- `agents.js` holds how each agent resumes a session and skips its prompts; its name, icon, command and whether it is installed come from Herdr's `knownAgents()`.
- `vitals.py` reads CPU, memory, disk, network and VPN from macOS, with `netstat` and `ps`.
- `appearance.py` changes the one key `appearance` in `settings.json`.
- The mod also runs `git status` in the shown thread's folder, and the agent when the person starts a session; nothing goes over the network.
- The art is 527 pictures drawn by `tools/` (numpy, pillow, scipy and headless Chromium), and the flutes are eight notes made by `tools/flute.py`.

## Watch out

- macOS only: the gauges ask its kernel, and the launcher uses its folder dialog.
- Only threads of these three agents on this computer get a card's text, sub-agents and context; those of other machines keep their files there, and any other agent has just a kite and its state.
- The agents keep those files for themselves, so an update can change them: that agent's words go missing, the rest goes on, and `python3 peek.py '{"launch": true}'` names a reader that stumbled under `trouble`.
- A `codex` typed by hand works through a server that all terminals share, so it gets words only when its title and folder fit one session.
- Herdr takes Tab before a key handler sees it, so `pick.js` binds it as an action in a key context of its own.
- It needs `python3` from Homebrew or Apple's command line tools; Apple's 3.9 is enough.
- Copy `themes/` too and merge `keys.json`; `install.sh` does both and leaves the person's own choices alone.
- To rename the mod, change `ID` in `id.js`, its folder, the `mod` names in the layout, `mod.json` and `keys.json`.
- The sun passes between two sheets of the painting, so fade the picture into `chrome` with ramps drawn over both (`sink()` in `land.js`), not with transparent sheets.
- `hours.js` turns the person's clock into Hanoi's, so noon is noon under this sky everywhere.
- Herdr cuts a drawing off after about 50 ms, so keep drawing cheap: `main.js` draws a part again within a second when that happens.
- What costs is the frames, not how many things move: in front, with the wind and a thread at work, it takes about 38% of one core, and 2 to 3% behind other apps.
- `herdr-app status` and `herdr-app check` can pass while a part shows a stack trace, so look at a shot too.
- A layout can't bring its own keys: `keys.json` has them, and merging them makes that file the person's, without later default shortcuts.
- `skips` is off, so new sessions ask for permission; turned on, a new one starts with the flag of its agent when most running ones of that agent do, and Codex's flag drops its sandbox too.

## Done when

- `herdr-app check mods/kite-herder` passes, and so do `bun test`, `python3 test_peek.py`, `python3 test_readers.py` and `python3 test_vitals.py` in the mod's folder.
- Every thread in `herdr-app ls` has a row on the card of its space, and one that isn't an egret has a kite.
- A thread that asks a question has a big, low kite with a `?`, and `cmd-j` goes to it.
- In both appearances, also with Herdr's own `paper` and `graphite`, the sky and the pond fade into the window without a seam.
- Without any files of the agents the window still draws, `cmd-k` opens, and no quota rings show.
- Tab in `cmd-k` changes the icon on every folder, and Enter starts that agent.
- A session started from `cmd-k` runs the agent without any flag that skips its prompts while "Skip permission prompts" is off.
