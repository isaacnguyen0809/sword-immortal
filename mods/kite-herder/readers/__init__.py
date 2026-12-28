"""One file for each agent whose sessions can be read. To add an agent, write its reader and name it in AGENTS in peek.py.

A reader is a module, named as the agent's key in Herdr's programs.json, with:

    thread(terminal, known)   The session in a terminal ({"pid", "title", "cwd", "status"}), as facts. {"same": True} if its `sig` is `known`.
                              None if it can't be told which one it is: no words are better than another session's.
    prompts(since)            What was typed lately: {"id", "folder", "at", "words"} for each, in any order.
    closed(session)           What a session is called that could be picked up again: "" if it has no name, None if it is gone.
    running()                 The ids of the sessions open now, in any terminal.
    quota()                   {"at", "meters": [{"label", "percent", "resets", "length"}]}, or None.

The facts: sig, session, repo {name, path}, crew [{id, name}] (the sub-agents at work), and where known
answer, said, asks, at, prompt, unanswered (the prompt is newer than the answer), model, context, window (how many
tokens fit), title, doing, links and status.
Times are milliseconds since 1970. Readers only read, never use the network, and need nothing but Python 3.9.
"""
