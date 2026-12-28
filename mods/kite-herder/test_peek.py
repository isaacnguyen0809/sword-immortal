"""python3 test_peek.py - checks peek.py and what reads Claude Code's files, against a throwaway folder."""
import json, os, sys, tempfile, time, unittest, unittest.mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import peek
from readers import claude, folders, words


def said(text, at="2026-12-24T10:00:00.000Z", used=1000, **extra):
    return {"type": "assistant", "timestamp": at, "message": {"model": "claude-opus-5-6", "content": [{"type": "text", "text": text}],
            "usage": {"input_tokens": 10, "cache_read_input_tokens": used, "output_tokens": 5}}, **extra}


def asked(text, **extra):
    return {"type": "user", "message": {"content": text}, **extra}


class Words(unittest.TestCase):
    def test_headline_is_the_outcome(self):
        for text, want in {
            "**Cả hai bản vẽ đều dùng được.** Nên in bản đầu trước.\n\nChi tiết.": "Cả hai bản vẽ đều dùng được.",
            "## Vì sao có lỗi\n\nCache giữ bản cũ 30 phút.": "Cache giữ bản cũ 30 phút.",
            "# Only a heading": "Only a heading",
            "Done.\n\nThe importer now retries twice.": "Done. The importer now retries twice.",
            "`flower-agent` runs on version 1.2 now. More.": "flower-agent runs on version 1.2 now.",
            "| a | b |\n|---|---|\n| 1 | 2 |": "",
            "See [the page](https://x.test/a_b) first.": "See the page first.",
        }.items():
            self.assertEqual(words.headline(text), want)

    def test_asks_in_both_languages(self):
        for text, want in {
            "Xong.\n\nAnh có muốn tôi trồng thêm hai cây không?": "Anh có muốn tôi trồng thêm hai cây không?",
            "Done.\n\nWhich ones do you want to take? Reply with the names.": "Which ones do you want to take?",
            "Ok.\n\n**Cần anh quyết:** có sơn lại cổng không, vì nó phai màu.": "Cần anh quyết: có sơn lại cổng không, vì nó phai màu.",
            "Ok.\n\n**Bạn cần làm:** tưới cây trước buổi trưa.": "Bạn cần làm: tưới cây trước buổi trưa.",
            'Ok.\n\nNếu bạn đồng ý, hãy trả lời "in bản 2".': 'Nếu bạn đồng ý, hãy trả lời "in bản 2".',
            "Ok.\n\nTell me and I'll upload it.": "Tell me and I'll upload it.",
            "Ok.\n\n**Cần bạn giúp:**\n\n1. Cắm sạc máy.\n2. Xem log.": "Cần bạn giúp: Cắm sạc máy.",
        }.items():
            self.assertEqual(words.ask(text), want)

    def test_statements_and_code_do_not_ask(self):
        for text in ("Đã sửa xong, chưa merge gì.", "Why did it fail? The cache was stale.\n\nFixed.\n\nAll green.\n\nNothing else changed.\n\nDeployed.",
                     "Run it:\n\n```sh\ncurl 'https://x.test/?ui=new'\nls ?\n```", "Nothing left. The answer is in `a.md`.", ""):
            self.assertIsNone(words.ask(text), text)


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.addCleanup(setattr, claude, "ROOT", claude.ROOT)
        self.addCleanup(setattr, claude, "TAILS", claude.TAILS)
        claude.ROOT = self.dir.name
        only = unittest.mock.patch.object(peek, "AGENTS", ("claude",))  # not what other agents keep on the Mac that runs this
        only.start(); self.addCleanup(only.stop)
        self.cwd = os.path.join(self.dir.name, "code", "shop")
        self.checkout(self.cwd); os.makedirs(os.path.join(self.cwd, "src"))
        for d in ("sessions", "projects/p", "plugins/store"): os.makedirs(os.path.join(claude.ROOT, d))

    def checkout(self, folder, files=1):
        os.makedirs(os.path.join(folder, ".git"))
        with open(os.path.join(folder, ".git", "index"), "wb") as f:
            f.write(b"DIRC" + (2).to_bytes(4, "big") + files.to_bytes(4, "big"))

    def write(self, path, rows):
        with open(os.path.join(claude.ROOT, path), "w", encoding="utf-8") as f:
            f.write(rows if isinstance(rows, str) else "\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n")

    def session(self, rows, pid=7, status="idle", sid="0a1b2c3d-1"):
        self.write(f"sessions/{pid}.json", json.dumps({"pid": pid, "sessionId": sid, "cwd": self.cwd + "/src", "status": status}))
        self.write(f"projects/p/{sid}.jsonl", rows)

    def agent(self, name, meta, quiet=0, log=True, sid="0a1b2c3d-1"):
        os.makedirs(os.path.join(claude.ROOT, f"projects/p/{sid}/subagents"), exist_ok=True)
        base = f"projects/p/{sid}/subagents/agent-{name}"
        self.write(base + ".meta.json", json.dumps(meta))
        if log: self.write(base + ".jsonl", [said("...")])
        for end in (".meta.json", ".jsonl") if log else (".meta.json",):
            then = time.time() - quiet
            os.utime(os.path.join(claude.ROOT, base + end), (then, then))

    def test_thread(self):
        self.session([asked("Sửa lỗi giúp tôi"), said("Old."), said("side", isSidechain=True, used=9),
                      {"type": "pr-link", "prUrl": "https://git.test/a/b/-/merge_requests/12"}, {"type": "pr-link", "prUrl": "https://git.test/a/b/-/merge_requests/12"},
                      said("Đã sửa.\n\nMerge luôn không?", used=310000), said("sub agent", isSidechain=True)])
        t = claude.thread({"pid": 7}, None)
        self.assertEqual((t["said"], t["asks"], t["context"], t["prompt"]), ("Đã sửa. Merge luôn không?", "Merge luôn không?", 310015, "Sửa lỗi giúp tôi"))
        self.assertEqual(t["links"], [{"url": "https://git.test/a/b/-/merge_requests/12", "label": "!12"}])
        self.assertEqual(t["repo"], {"name": "shop", "path": self.cwd})
        self.assertEqual(claude.thread({"pid": 7}, t["sig"]), {"same": True})
        self.session([said("New answer here, longer.")], status="busy")
        self.assertNotIn("same", claude.thread({"pid": 7}, t["sig"]))
        self.assertFalse(t["unanswered"])
        self.session([asked("One"), said("The first."), asked("Two")], status="busy")
        t = claude.thread({"pid": 7}, None)
        self.assertEqual((t["prompt"], t["answer"], t["unanswered"]), ("Two", "The first.", True))

    def test_crew_is_who_still_works(self):
        self.session([asked("Go"), said("Working on it.")], status="busy")
        at = lambda name, meta, quiet=0, log=True: self.agent(name, meta, quiet, log)
        at("a1", {"agentType": "Explore", "description": "Map the schema"}, 60)
        at("a2", {"agentType": "general-purpose", "description": "Check the tests", "finished": True})
        at("a3", {"agentType": "general-purpose", "description": "Cut off long ago"}, 3 * 3600)
        at("a4", {"agentType": "Plan"}, 0, log=False)
        t = claude.thread({"pid": 7}, None)
        self.assertEqual(sorted(h["name"] for h in t["crew"]), ["Map the schema", "Plan"])
        self.assertEqual(claude.thread({"pid": 7}, t["sig"]), {"same": True})
        # The transcript stands still while it waits: the end of a sub-agent is still news.
        at("a1", {"agentType": "Explore", "description": "Map the schema", "finished": True})
        self.assertEqual([h["name"] for h in claude.thread({"pid": 7}, t["sig"])["crew"]], ["Plan"])

    def test_a_stopped_turn_has_no_crew(self):
        self.session([asked("Go"), said("Stopped.")])
        self.agent("a1", {"description": "Was stopped"}, 400)
        self.agent("a2", {"description": "Runs on in the background"}, 20)
        self.assertEqual([h["name"] for h in claude.thread({"pid": 7}, None)["crew"]], ["Runs on in the background"])

    def test_reads_further_back_only_when_needed(self):
        claude.TAILS = (400, 4000, 1 << 20)
        noise = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "x" * 3000}]}}
        self.session([asked("Hỏi"), said("The answer is far back.", used=5)] + [noise] * 5)
        self.assertEqual(claude.thread({"pid": 7}, None)["said"], "The answer is far back.")

    def test_compaction_clears_the_context_size(self):
        self.session([said("Before.", used=500000), {"type": "system", "subtype": "compact_boundary"}])
        self.assertIsNone(claude.thread({"pid": 7}, None)["context"])

    def test_broken_input_is_left_out(self):
        self.session('{"type":"assistant", oops\n\n[]\n"assistant"\n')
        self.assertNotIn("answer", peek.main({"threads": {"t1": {"agent": "claude", "pid": 7}}})["threads"].get("t1", {}))
        self.write("sessions/8.json", "not json")
        self.write("sessions/9.json", json.dumps({"pid": 9, "sessionId": "../../etc/passwd", "cwd": "/"}))
        self.assertEqual(set(peek.main({"threads": {k: {"agent": "claude", "pid": v} for k, v in {"a": 8, "b": 404, "c": None, "d": "x"}.items()}})["threads"]), set())
        self.assertNotIn("answer", claude.thread({"pid": 9}, None))

    def test_quota(self):
        self.assertIsNone(claude.quota())
        self.write("plugins/store/usage_old.json", json.dumps({"quota": {"fetchedAt": 1, "week": {"label": "wk", "percent": 9}}}))
        self.write("plugins/store/usage_new.json", json.dumps({"quota": {"fetchedAt": 2, "session": None, "week": {"label": "wk", "percent": 32, "resetsAt": "2026-12-26T21:00:00+00:00"}, "models": [{"label": "Fable", "percent": 21, "resetsAt": None}]}}))
        q = claude.quota()
        self.assertEqual([(m["label"], m["percent"]) for m in q["meters"]], [("wk", 32), ("Fable", 21)])
        self.assertEqual(q["meters"][0]["resets"], 1798318800000)

    def test_launch(self):
        now = 1798000000000
        self.write("projects/p/aaaaaaaa-1.jsonl", [{"type": "ai-title", "aiTitle": "Retry the queue"}])
        self.write("projects/p/bbbbbbbb-2.jsonl", [said("x")])
        row = lambda sid, text, days, cwd=self.cwd: {"display": text, "timestamp": now - days * 86400000, "project": cwd, "sessionId": sid}
        self.write("history.jsonl", [row("aaaaaaaa-1", "sửa queue", 1), row("bbbbbbbb-2", "hỏi", 2), row("bbbbbbbb-2", "/compact", 2), row("cccccccc-3", "live one", 1),
                                     row("dddddddd-4", "gone folder", 1, "/nope"), row("aaaaaaaa-1", "very old", 90)])
        for pid, sid in ((os.getpid(), "cccccccc-3"), (99999999, "aaaaaaaa-1")):  # open now, and left behind by a crash
            with open(os.path.join(claude.ROOT, "sessions", f"{pid}.json"), "w") as f: json.dump({"sessionId": sid}, f)
        out = peek.launch(now)
        self.assertEqual([(s["id"], s["title"]) for s in out["sessions"]], [("aaaaaaaa-1", "Retry the queue"), ("bbbbbbbb-2", "hỏi")])
        self.assertEqual([p["name"] for p in out["folders"]], ["shop"])

    def test_launch_knows_the_projects_around(self):
        now = 1798000000000
        with tempfile.TemporaryDirectory() as home, unittest.mock.patch.dict(os.environ, {"HOME": home}):
            for folder in ("dev/shop", "dev/blog", "dev/clients/one", "dev/.cache/x", "Documents/paper", "Documents/other", "loose", "beside", ".tool/one", ".tool/two"):
                self.checkout(os.path.join(home, folder))
            for folder in ("dev/shop/api/src", "dev/notes/drafts", "dev/clients/two", "plain/a", "plain/b"):
                os.makedirs(os.path.join(home, folder))
            os.symlink(os.path.join(home, "Documents"), os.path.join(home, "dev", "far"))
            worked = ("dev/shop/api", "plain", "Documents/paper", "loose", ".tool/one", "")
            self.write("history.jsonl", [{"timestamp": now - i, "project": os.path.join(home, p) if p else home} for i, p in enumerate(worked)])
            out = peek.launch(now)
            at = lambda p: p and os.path.relpath(p, home)
            self.assertEqual({(p["name"], at(p["path"]), at(p["top"])) for p in out["folders"]},
                             {("api", "dev/shop/api", "dev/shop"), ("plain", "plain", None), ("paper", "Documents/paper", "Documents/paper"), ("loose", "loose", "loose"), ("one", ".tool/one", ".tool/one"), ("~", ".", None)})
            # Not what is beside a checkout in the home folder, in one macOS guards, in a hidden one, behind a link, or in a folder without projects.
            self.assertEqual([(p["name"], at(p["path"]), at(p["top"])) for p in out["others"]],
                             [("blog", "dev/blog", "dev/blog"), ("clients", "dev/clients", None), ("notes", "dev/notes", None), ("one", "dev/clients/one", "dev/clients/one"), ("shop", "dev/shop", "dev/shop"), ("two", "dev/clients/two", None)])

    def test_a_checkout_without_files_only_groups_what_is_in_it(self):
        now = 1798000000000
        with tempfile.TemporaryDirectory() as home, unittest.mock.patch.dict(os.environ, {"HOME": home}):
            self.checkout(os.path.join(home, "work/team"), files=0)
            for project in ("work/team/one", "work/team/kit/two", "work/three"):
                self.checkout(os.path.join(home, project))
            os.makedirs(os.path.join(home, "work/new/.git")); os.makedirs(os.path.join(home, "work/tree"))
            with open(os.path.join(home, "work/tree/.git"), "w") as f: f.write("gitdir: ../three/.git/worktrees/tree")
            name = lambda p: folders.repo(os.path.join(home, p))["name"]
            self.assertEqual([name(p) for p in ("work/team", "work/team/kit", "work/team/kit/two/src", "work/tree/src")], ["team", "kit", "two", "tree"])
            self.write("history.jsonl", [{"timestamp": now - i, "project": os.path.join(home, p)} for i, p in enumerate(("work/team/kit", "work/team", "work/three"))])
            out, at = peek.launch(now), lambda p: p and os.path.relpath(p, home)
            self.assertEqual([(p["name"], at(p["path"]), at(p["top"])) for p in out["folders"]], [("kit", "work/team/kit", None), ("team", "work/team", None), ("three", "work/three", "work/three")])
            self.assertEqual([(p["name"], at(p["top"])) for p in out["others"]], [("new", None), ("one", "work/team/one"), ("tree", "work/tree"), ("two", "work/team/kit/two")])


if __name__ == "__main__":
    unittest.main()
