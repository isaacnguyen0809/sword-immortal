"""python3 test_readers.py - checks what reads Codex's and Antigravity's files, against made-up ones in a throwaway folder."""
import json, os, sqlite3, sys, tempfile, time, unittest, unittest.mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import peek
from readers import antigravity, claude, codex, files

ONE, TWO, NEW, SUB, LATE = (f"01a2bd00-000{n}-7000-8000-00000000000{n}" for n in range(1, 6))


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.shop = os.path.join(self.dir.name, "code", "shop")
        os.makedirs(os.path.join(self.shop, ".git")); os.makedirs(os.path.join(self.shop, "src"))
        with open(os.path.join(self.shop, ".git", "index"), "wb") as f:
            f.write(b"DIRC" + (2).to_bytes(4, "big") + (1).to_bytes(4, "big"))
        for reader in (claude, codex, antigravity):
            self.patch(reader, "ROOT", os.path.join(self.dir.name, reader.__name__.rsplit(".", 1)[-1]))
        self.open = {}  # what each process has open
        self.patch(codex, "opened", lambda pid: self.open.get(pid, []))
        self.patch(antigravity, "opened", lambda pid: self.open.get(pid, []))
        for reader in (codex, antigravity):
            self.patch(reader, "within", lambda pid: [pid])
            self.patch(reader, "programs", lambda name: sorted(self.open))

    def patch(self, module, name, value):
        change = unittest.mock.patch.object(module, name, value)
        change.start(); self.addCleanup(change.stop)

    def write(self, path, rows, ago=0):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows))
        os.utime(path, (time.time() - ago,) * 2)
        return path


class Codex(Case):
    def setUp(self):
        super().setUp()
        codex.named.cache_clear(); codex.read.clear(); codex.found.clear()

    def meta(self, sid, **more):
        return {"type": "session_meta", "payload": {"session_id": sid, "id": sid, "cwd": self.shop, "source": "cli", "thread_source": "user", **more}}

    def event(self, kind, at="2026-12-28T10:00:00.500Z", **more):
        return {"timestamp": at, "type": "event_msg", "payload": {"type": kind, **more}}

    def item(self, kind, text, **more):
        return self.event("item_completed", item={"type": kind, "content": [{"type": "text", "text": text}], **more})

    def used(self, tokens, **limits):
        return self.event("token_count", info={"last_token_usage": {"total_tokens": tokens}, "model_context_window": 250000}, **({"rate_limits": limits} if limits else {}))

    def turn(self, prompt, answer, tokens=9000):
        return [self.event("task_started"), {"type": "turn_context", "payload": {"model": "gpt-6.3-astra"}}, self.item("UserMessage", prompt),
                self.item("AgentMessage", "I'll look at the queue first.", phase="commentary"), self.used(tokens),
                self.item("AgentMessage", answer, phase="final_answer"), self.event("task_complete", last_agent_message=answer)]

    def session(self, sid, *rows, ago=0, **more):
        return self.write(os.path.join(codex.ROOT, "sessions/2026/12/28", f"rollout-2026-12-28T10-00-00-{sid}.jsonl"), [self.meta(sid, **more), *rows], ago)

    def names(self, **named):
        codex.named.cache_clear()
        self.write(os.path.join(codex.ROOT, "session_index.jsonl"), [{"id": {"one": ONE, "two": TWO, "late": LATE}[k], "thread_name": v} for k, v in named.items()])

    def lock(self, sid):
        return os.path.join(codex.ROOT, "thread-writer-locks", sid + ".lock")

    def ask(self, title="", pid=7, known=None, cwd=None):
        return codex.thread({"pid": pid, "title": title, "cwd": cwd or self.shop}, known)

    def test_thread(self):
        self.open[7] = [self.session(ONE, *self.turn("Old one", "Old."), *self.turn("Sửa hàng đợi giúp tôi", "Đã sửa hàng đợi.\n\nMerge luôn không?", 31000)), self.lock(ONE), "/dev/ttys001"]
        self.names(one="Sửa hàng đợi")
        t = self.ask("⠙ Sửa hàng đợi | shop")
        self.assertEqual((t["session"], t["title"], t["said"], t["asks"], t["prompt"]), (ONE, "Sửa hàng đợi", "Đã sửa hàng đợi. Merge luôn không?", "Merge luôn không?", "Sửa hàng đợi giúp tôi"))
        self.assertEqual((t["context"], t["window"], t["model"], t["at"], t["repo"]), (31000, 250000, "gpt-6.3-astra", 1798452000500, {"name": "shop", "path": self.shop}))
        self.assertNotIn("doing", t)  # that turn is over
        self.assertEqual(self.ask("Sửa hàng đợi | shop", known=t["sig"]), {"same": True})

    def test_a_running_turn_says_what_it_does(self):
        old, new = self.turn("One", "The first answer."), self.turn("Two", "x")
        self.open[7] = [self.session(ONE, *old, *new[:-2])]
        t = self.ask()
        self.assertEqual((t["doing"], t["answer"], t["prompt"], t["unanswered"]), ("I'll look at the queue first.", "I'll look at the queue first.", "Two", False))
        self.open[7] = [self.session(ONE, *old, *new[:3])]
        t = self.ask()
        self.assertNotIn("doing", t)  # nothing said in this turn: not what the last one did
        self.assertEqual((t["answer"], t["prompt"], t["unanswered"]), ("The first answer.", "Two", True))
        self.open[7] = [self.session(ONE, *old, *new[:-2], self.event("turn_aborted", reason="interrupted"))]
        t = self.ask()
        self.assertNotIn("doing", t)
        self.assertEqual(t["answer"], "I'll look at the queue first.")

    def test_the_session_on_screen_among_those_left_open(self):
        first, second = self.session(ONE, *self.turn("a", "The first.")), self.session(TWO, *self.turn("b", "The second."), ago=50)
        self.names(one="Fix the queue", two="Read the notes and make a list of all that is open")
        self.open[7] = [first, self.lock(ONE), second, self.lock(TWO)]
        said = lambda title: (self.ask(title) or {}).get("said")
        self.assertEqual(said("⠙ Fix the queue | shop"), "The first.")
        self.assertEqual(said("Read the notes and make a list of all... | shop"), "The second.")  # picked up with /resume: older on disk
        self.assertIsNone(self.ask("shop"))  # both have names and the title shows none: no guess
        self.assertIsNone(self.ask("Fix the | shop"))
        # After /new: a session without a word in it is open too.
        self.open[7].append(self.lock(NEW))
        t = self.ask("shop")
        self.assertEqual((t["session"], t.get("answer"), t["repo"]["name"]), (NEW, None, "shop"))
        self.assertEqual(said("Fix the queue | shop"), "The first.")
        self.open[7].append(self.session(NEW, *self.turn("c", "The new one.")))
        self.assertEqual(said("⠸ shop"), "The new one.")  # its name comes later

    def test_names_in_titles(self):
        for title, name, want in [("⠙ Fix it | shop", "Fix it", True), ("Fix it", "Fix it", True), ("[!] ⠙ [WIP] Fix it | shop", "[WIP] Fix it", True), ("Fix a | b | shop", "Fix a | b", True), ("working | Fix it | shop", "Fix it", True),
                                  ("shop", "shop", False), ("shop | shop", "shop", True), ("Fix it all | shop", "Fix it", False), ("Fix… | shop", "Fix it", False), ("Fix the long l… | shop", "Fix the long line", True), ("", "Fix it", False), ("shop", None, False)]:
            self.assertEqual(codex.shows(title, name, "/code/shop"), want, (title, name))

    def test_through_the_shared_server(self):
        # Typed by hand, the terminal's own program has nothing open.
        self.session(ONE, *self.turn("a", "The first."), source="vscode"); self.session(TWO, *self.turn("b", "Elsewhere."), source="vscode", cwd="/code/blog")
        both = [os.path.join(codex.ROOT, "sessions/2026/12/28", f"rollout-2026-12-28T10-00-00-{s}.jsonl") for s in (ONE, TWO)]
        self.names(one="Fix it", two="Fix it")
        self.open = {7: ["/dev/ttys001"], 90: both}
        self.assertEqual(self.ask("Fix it | shop")["said"], "The first.")  # of the same name, the one in this folder
        self.assertIsNone(self.ask("Fix it | src", cwd=self.shop + "/src"))
        self.assertIsNone(self.ask("shop"))
        self.open[91] = [self.session(LATE, *self.turn("c", "Same name, same folder."), source="vscode")]
        self.names(one="Fix it", two="Fix it", late="Fix it")
        self.assertIsNone(self.ask("Fix it | shop"))

    def test_crew_is_who_still_works(self):
        sub = lambda sid, path, *rows, ago=0, **more: self.session(sid, self.meta(ONE), *self.turn("a", "The parent's."), *rows, ago=ago, **{"session_id": ONE, "source": {"subagent": {"thread_spawn": {"parent_thread_id": ONE}}}, "thread_source": "subagent", "agent_path": path, **more})
        begun, over = self.event("task_started"), self.event("task_complete", last_agent_message="DONE")
        main = self.session(ONE, *self.turn("a", "Waiting.")[:-2])
        self.open[7] = [main, sub(SUB, "/root/check_links", begun), sub(TWO, "/root/read_notes", begun, over), sub(LATE, "", begun, ago=3 * 3600),
                        self.session(NEW, begun, session_id=ONE, source={"subagent": {"other": "guardian"}}, thread_source="guardian_review")]
        t = self.ask()
        self.assertEqual((t["session"], [c["name"] for c in t["crew"]]), (ONE, ["Check links"]))
        self.assertEqual(self.ask(known=t["sig"]), {"same": True})
        self.open[7][1] = sub(SUB, "/root/check_links", begun, over)
        self.assertEqual(self.ask(known=t["sig"])["crew"], [])  # its own file stood still, and yet this is news

    def test_reads_further_back_only_when_needed(self):
        self.patch(codex, "TAILS", (600, 9000, 1 << 20))
        noise = self.item("CommandExecution", "x" * 3000)
        self.open[7] = [self.session(ONE, *self.turn("Hỏi", "The answer is far back."), *[noise] * 5)]
        self.assertEqual(self.ask()["said"], "The answer is far back.")

    def test_compaction_clears_the_context_size(self):
        self.open[7] = [self.session(ONE, *self.turn("a", "Before.", 240000), {"type": "compacted", "payload": {"message": ""}})]
        self.assertIsNone(self.ask()["context"])

    def test_broken_input_is_left_out(self):
        bad = os.path.join(codex.ROOT, "sessions/2026/12/28", f"rollout-x-{ONE}.jsonl")
        self.write(bad, []); self.open[7] = [bad]
        self.assertIsNone(self.ask())
        with open(bad, "w") as f: f.write(json.dumps(self.meta(ONE)) + '\n{"type":"event_msg","payload":{"type":"task_complete", oops\n"task_complete"\n{"type":"event_msg","payload":[]}\n')
        self.assertNotIn("answer", self.ask())
        out = peek.main({"threads": {"a": {"agent": "codex"}, "b": {"agent": "codex", "pid": 404}, "c": {"agent": "nobody", "pid": 7}, "d": 7}})
        self.assertEqual(out["threads"], {})
        self.assertIn("thread: KeyError", out["trouble"]["codex"])

    def test_quota(self):
        self.assertIsNone(codex.quota())
        soon, gone = time.time() + 3600, time.time() - 60
        self.session(ONE, self.used(5, primary={"used_percent": 88.0, "window_minutes": 300, "resets_at": gone}, secondary={"used_percent": 19.6, "window_minutes": 10080, "resets_at": soon}))
        self.session(TWO, self.used(5, primary={"used_percent": 3, "window_minutes": 10080, "resets_at": soon}, secondary=None), ago=600)
        q = codex.quota()
        self.assertEqual([(m["label"], m["percent"], m["resets"], m["length"]) for m in q["meters"]], [("5h", 0, None, 18000000), ("wk", 20, int(soon * 1000), 604800000)])
        self.assertEqual(q["at"], 1798452000500)
        # A session that began days ago and is still used knows better than today's others.
        old = self.write(os.path.join(codex.ROOT, "sessions/2026/12/01", f"rollout-x-{NEW}.jsonl"), [self.meta(NEW), self.used(5, primary={"used_percent": 7, "window_minutes": 43200, "resets_at": soon})])
        for day in ("26", "27"): os.makedirs(os.path.join(codex.ROOT, "sessions/2026/12", day))
        os.utime(old, (time.time() + 5,) * 2)
        self.assertEqual(codex.quota()["meters"][0]["label"], "5h")
        self.open[7] = [old]; self.ask()
        self.assertEqual([(m["label"], m["percent"]) for m in codex.quota()["meters"]], [("30d", 7)])


class Antigravity(Case):
    def step(self, kind, text="", source=None, at="2026-12-28T10:00:00Z", **more):
        return {"type": kind, "source": source or {"USER_INPUT": "USER_EXPLICIT", "SYSTEM_MESSAGE": "SYSTEM"}.get(kind, "MODEL"), "status": "DONE", "created_at": at, "content": text, **more}

    def said(self, text, calls=(), **more):
        return self.step("PLANNER_RESPONSE", text, model="gemini-4-neon-high", input_tokens=2000, cache_read_tokens=16000, output_tokens=40000, tool_calls=[{"name": n, "args": a} for n, a in calls], **more)

    def typed(self, text):
        return self.step("USER_INPUT", f"<USER_REQUEST>\n{text}\n</USER_REQUEST>\n<ADDITIONAL_METADATA>\nThe current local time is: noon.\n</ADDITIONAL_METADATA>")

    def talk(self, sid, *rows, ago=0):
        return self.write(antigravity.written(sid), rows, ago)

    def ask(self, *ids, known=None, status="idle"):
        self.open[7] = [os.path.join(antigravity.ROOT, "presence", i + ".lock") for i in ids]
        return antigravity.thread({"pid": 7, "title": "", "cwd": self.shop + "/src", "status": status}, known)

    def test_thread(self):
        self.talk(ONE, self.typed("Old"), self.said("Old."), self.typed("Vẽ lại sơ đồ"), self.said("", [("run_command", {"toolSummary": "Draw the map"})]), self.step("GENERIC", "Created At: noon"), self.said("Sơ đồ đã xong.\n\nBạn muốn in không?", at="2026-12-28T10:05:00Z"))
        t = self.ask(ONE)
        self.assertEqual((t["session"], t["said"], t["asks"], t["prompt"], t["at"]), (ONE, "Sơ đồ đã xong. Bạn muốn in không?", "Bạn muốn in không?", "Vẽ lại sơ đồ", 1798452300000))
        self.assertEqual((t["context"], t["model"], t["repo"]["name"], t["crew"]), (18000, "gemini-4-neon-high", "shop", []))
        self.assertEqual(self.ask(ONE, known=t["sig"]), {"same": True})
        self.assertEqual((self.ask(TWO)["session"], self.ask(TWO).get("answer")), (TWO, None))  # after /new
        self.assertIsNone(self.ask(ONE, TWO))
        self.assertIsNone(self.ask())

    def test_a_running_turn_says_what_it_does(self):
        self.talk(ONE, self.typed("Go"), self.said("I will draw it. Then I print it."), self.said("", [("run_command", {"toolSummary": "Draw the map"})]))
        self.assertEqual(self.ask(ONE)["doing"], "Draw the map")
        self.talk(ONE, self.said("The last answer."), self.typed("Go on"))
        t = self.ask(ONE)
        self.assertNotIn("doing", t)
        self.assertEqual((t["answer"], t["prompt"], t["unanswered"]), ("The last answer.", "Go on", True))
        self.talk(ONE, self.typed("Go"), self.said("The answer, before the next prompt is noted."))
        self.assertNotIn("doing", self.ask(ONE, status="working"))

    def test_crew_is_who_still_works(self):
        began = lambda child: self.step("GENERIC", f'Created the following subagent:\n{{\n  "conversationId":  "{child}",\n  "logAbsoluteUri":  "file:///x"\n}}')
        clock = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + s))
        news = lambda who, s: self.step("SYSTEM_MESSAGE", f"[Message] timestamp={clock(s)} sender={who} priority=HIGH content=DONE", at=clock(s))
        start = [self.typed("Go"), self.said("", [("invoke_subagent", {"Role": "Link checker"}), ("invoke_subagent", {"Role": "Reader"})]), began(SUB), began(TWO), self.said("Waiting for both.")]
        self.talk(SUB, self.said("...")); self.talk(TWO, self.said("..."))
        self.talk(ONE, *start)
        t = self.ask(ONE, status="working")
        self.assertEqual(([c["name"] for c in t["crew"]], t["doing"]), (["Link checker", "Reader"], "Waiting for both."))
        self.talk(ONE, *start, news(SUB, 0), news(f"{TWO}/task-2", 0))  # a job's end is no report of who started it
        self.assertEqual([c["name"] for c in self.ask(ONE, status="working")["crew"]], ["Reader"])
        self.talk(ONE, *start, news(SUB, -60))
        self.assertEqual(len(self.ask(ONE, status="working")["crew"]), 2)  # it reported and went on
        for sub in (SUB, TWO): self.talk(sub, self.said("..."), ago=400)
        self.talk(ONE, *start)
        self.assertEqual([len(self.ask(ONE, status=s)["crew"]) for s in ("working", "idle")], [2, 0])  # with the turn over, a silent one was stopped

    def test_broken_input_is_left_out(self):
        path = self.talk(ONE)
        with open(path, "w") as f: f.write('{"type":"PLANNER_RESPONSE", oops\n[]\n"x"\n{}\n{"type":"PLANNER_RESPONSE","tool_calls":[1,{"args":null}]}\n')
        self.assertNotIn("answer", self.ask(ONE))


class Launch(Case):
    def test_all_agents_in_one_list(self):
        now, day = time.time() * 1000, 86400e3
        blog = os.path.join(self.dir.name, "code", "blog"); os.makedirs(blog)
        C, X, A = Codex(), Codex(), Antigravity()
        C.dir = self.dir; C.shop = self.shop
        codex.named.cache_clear(); codex.found.clear()
        row = lambda sid, text, days, folder: {"display": text, "timestamp": now - days * day, "project": folder, "sessionId": sid}
        self.write(os.path.join(claude.ROOT, "history.jsonl"), [row("aaaaaaaa-1", "sửa queue", 3, self.shop), row("aaaaaaaa-1", "merge", 2, self.shop)])
        self.write(os.path.join(claude.ROOT, "projects/p/aaaaaaaa-1.jsonl"), [{"type": "ai-title", "aiTitle": "Retry the queue"}])
        C.session(ONE, *C.turn("Read the notes", "Read."), ago=86400)
        C.session(TWO, *C.turn("Typed in the app", "Yes."), ago=5 * 86400, source="vscode", cwd=blog)
        C.session(NEW, ago=60, source="exec"); C.session(SUB, ago=60, session_id=ONE, source={"subagent": {}}, thread_source="subagent")
        self.open[90] = [C.session(LATE, *C.turn("Open now", "Yes."), ago=60)]
        self.write(os.path.join(codex.ROOT, "history.jsonl"), [{"session_id": ONE, "ts": now / 1000 - 86400, "text": "read the notes"}])
        C.names(one="Read the notes")
        told = lambda sid, text, days, folder, **more: {"display": text, "timestamp": now - days * day, "workspace": folder, **({"conversationId": sid} if sid else {}), **more}
        a1, a2, a3 = (f"aaaaaaaa-0000-4000-8000-00000000000{n}" for n in range(1, 4))
        self.write(os.path.join(antigravity.ROOT, "history.jsonl"), [told(None, "draw", 4, blog), told(a1, "draw", 4, blog), told(a1, "/model", 4, blog, type="slash_command"), told(a2, "no name", 6, blog), told(a3, "deleted", 1, blog)])
        for a in (a1, a2, a3): self.write(antigravity.written(a), [A.typed("draw")])  # agy leaves this behind when it deletes one
        for a, kind in ((a1, "db"), (a2, "pb")): self.write(os.path.join(antigravity.ROOT, "conversations", f"{a}.{kind}"), [])
        db = sqlite3.connect(os.path.join(antigravity.ROOT, "conversation_summaries.db"))
        db.execute("create table conversation_summaries (conversation_id text primary key, title text, last_modified_time text)")
        db.execute("insert into conversation_summaries values (?, 'Draw the map', '2026-12-28')", (a1,)); db.commit(); db.close()
        out = peek.main({"launch": True})
        self.assertNotIn("trouble", out)
        self.assertEqual([(s["agent"], s["title"]) for s in out["sessions"]], [("codex", "Read the notes"), ("claude", "Retry the queue"), ("antigravity", "Draw the map"), ("codex", "Typed in the app"), ("antigravity", "no name")])
        self.assertEqual({p["name"]: p["agent"] for p in out["folders"]}, {"shop": "codex", "blog": "antigravity"})  # the one used last there
        # Reading left nothing behind.
        self.assertEqual(sorted(os.listdir(antigravity.ROOT)), ["brain", "conversation_summaries.db", "conversations", "history.jsonl"])

    def test_one_broken_reader_leaves_the_others_alone(self):
        self.write(os.path.join(claude.ROOT, "history.jsonl"), [{"display": "hi", "timestamp": time.time() * 1000, "project": self.shop, "sessionId": "aaaaaaaa-1"}])
        self.patch(codex, "programs", unittest.mock.Mock(side_effect=OSError("no libproc")))
        self.patch(antigravity, "prompts", unittest.mock.Mock(side_effect=RuntimeError("new format")))
        out = peek.main({"launch": True})
        self.assertEqual([p["name"] for p in out["folders"]], ["shop"])
        self.assertEqual(set(out["trouble"]), {"codex", "antigravity"})


class Processes(unittest.TestCase):
    """The real thing: this test's own process and a child of it."""

    def test_open_files(self):
        with tempfile.NamedTemporaryFile(suffix="-đang mở.txt") as f:
            self.assertIn(os.path.realpath(f.name), files.opened(os.getpid()))
        self.assertNotIn(os.path.realpath(f.name), files.opened(os.getpid()))
        self.assertEqual(files.opened(99999999), [])
        self.assertEqual(files.within(99999999), [99999999])

    def test_a_program_started_through_another(self):
        import subprocess
        with tempfile.NamedTemporaryFile() as f:
            outer = subprocess.Popen(["/bin/sh", "-c", f"/bin/sleep 20 3<'{f.name}' & wait"], start_new_session=True)
            try:
                for _ in range(100):
                    holding = [p for p in files.within(outer.pid) if os.path.realpath(f.name) in files.opened(p)]
                    if holding: break
                    time.sleep(0.02)
                self.assertTrue(holding and holding[0] != outer.pid)
                self.assertIn(holding[0], files.programs("sleep"))
            finally:
                os.killpg(outer.pid, 15); outer.wait()


if __name__ == "__main__":
    unittest.main()
