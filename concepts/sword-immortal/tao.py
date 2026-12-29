"""Dựng layout `sword-immortal` trong repo từ Kite Herder gốc. usage: tao.py <repo> (tranh: mod_art.py, kiem_art.py, sang.py trước đó, vào mods/sword-immortal/art)"""
import json, os, re, shutil, subprocess, sys
repo = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); src, dst = f"{repo}/mods/kite-herder", f"{repo}/mods/sword-immortal"
subprocess.run(["rsync", "-a", "--exclude", "art", "--exclude", "tools", "--exclude", "__pycache__", "--exclude", ".kite-herder", "--exclude", "gpui-kit.d.ts", "--exclude", "jsconfig.json", src+"/", dst+"/"], check=True)
subprocess.run([sys.executable, "-I", f"{here}/kiem_mod.py", src, dst], check=True)
def ed(f, *subs):
    t = open(f"{dst}/{f}", encoding="utf-8").read()
    for a, b in subs: assert a in t, (f, a[:90]); t = t.replace(a, b)
    open(f"{dst}/{f}", "w", encoding="utf-8").write(t)
def between(f, a, b): t = open(f"{dst}/{f}", encoding="utf-8").read(); return t[t.index(a):t.index(b)]
ed("id.js", ('"kite-herder"', '"sword-immortal"'))
ed("mod.json", ("kite-herder", "sword-immortal"), ("Kite Herder", "Sword Immortal"))
ed("main.js", ("layouts/kite-herder.json", "layouts/sword-immortal.json"), ("class KiteHerder", "class SwordImmortal"))
ed("peek.py", ("Kite Herder layout", "Sword Immortal layout"))
for f in ("pick.js", "window.test.js"): ed(f, ("KitePick", "SwordPick"))          # phím Tab: không lẫn với Kite Herder khi cả hai cùng có mặt
ed("pick.js", ("kite_turn", "sword_turn"))
# Người đứng trước vầng trăng: mặt trời, mặt trăng luôn ở sau lưng, giờ chỉ đổi ánh sáng.
ed("land.js", (between("land.js", "// The buffalo's tail", "// How the land sinks"), ""), (between("land.js", "// Every pose lies there", "/**\n * Everything behind"), ""),
   ("\n    .child(tail(look, most({ light, next, mix }), windy));", ";"), ("[face(`moon-${String(lunar).padStart(2, \"0\")}`, 1)]", "[face(\"moon\", 1)]"), ("width, lunar, windy, scene)", "width, windy, scene)"), ("each minute's step glides and the tail moves", "each minute's step glides"),
   ("// The kite strings, and what", "/** The swordsman stands before the sun or the moon at any hour: only the light changes. In the dark look it is always the moon. */\nexport const behind = (look, hour) => ({ ...hour, body: { kind: look === \"dark\" ? \"moon\" : hour.body.kind, x: 246, y: 63.7 } });\n\n// The kite strings, and what"))
ed("sky.js", ("import { land, reach,", "import { behind, land, reach,"), ("this.hour = skyAt(now);", "this.hour = behind(look, skyAt(now));"), ("this.width, this.day, windy, this.scene)", "this.width, windy, this.scene)"))
ed("side.js", ('picture(`egret-a-${settings().dark ? "dark" : "light"}`, 22, 14)', 'picture("co-1", 20, 20)'),
   ('n.needs === 1 ? "needs you" : "need you"', '"kiếm gọi bạn"'), ('[n.finished, "finished", t.done]', '[n.finished, "đã xong", t.done]'), ('"Nothing waiting"', '"Thanh tịnh"'),
   ("`${n.finished} finished`", "`${n.finished} đã xong`"), ("`${n.working} working`", "`${n.working} đang chạy`"), ("`${n.background} in background`", "`${n.background} chạy nền`"))
ed("sky.js", ('const shade = night ? "#05070B" : "#2B2B58";', 'const shade = night ? "#05070B" : "#26343F";'), ("night ? 0.6 : 0.4), alpha(shade, 0.08)", "night ? 0.45 : 0.42), alpha(shade, night ? 0.06 : 0.12)"))  # trời giông ban ngày: xám chì, không tím
ed("ui.js", ('export const DISPLAY = TITLE; // the headline over the list; "Kite Herder Display" is the original Newsreader italic', 'export const DISPLAY = "Bangers"; // the headline over the list: comic-book lettering that has all of Vietnamese (SIL OFL)'))
ed("side.js", (".font_family(DISPLAY).text_size(23)", ".font_family(DISPLAY).text_size(26)"), (".child(div().min_w(0).truncate().child(say[1])))", ".child(div().min_w(0).pr(8).truncate().child(say[1])))"))
ed("head.js", ('(n.needs === 1 ? "needs you" : "need you") : "finished"', '"kiếm gọi bạn" : "đã xong"'))
ed("launch.js", (".absolute().left(44).top(4).w(115).h(75)", ".absolute().left(30).top(-28).w(132).h(132)"), ("kite-carp-", "kite-diamond-"))
shutil.copy(f"{here}/font/Bangers-Regular.ttf", f"{dst}/fonts/Bangers-Regular.ttf"); shutil.copy(f"{here}/font/OFL.txt", f"{dst}/fonts/Bangers-OFL.txt")
open(f"{dst}/.sword-immortal", "w").write("Installed from the kite-herder repo; install-sword-immortal.sh only replaces a mod that carries this file.\n")
shutil.copy(f"{repo}/LICENSE", f"{dst}/LICENSE")
L = open(f"{repo}/layouts/kite-herder.json", encoding="utf-8").read().replace("kite-herder", "sword-immortal").replace("Kite Herder", "Sword Immortal")
for a, b in (("with a kite for every thread", "with a flying sword for every thread"), ("Kites sway, mist drifts and news runs along the strings", "Swords sway, mist drifts and news flies to your hand"),
             ("The sky follows your clock: the sun and the moon rise and set as they do in Hanoi.", "The light of the sky follows your clock: dawn, day, dusk and night."), ("Rest on a thread or its kite", "Rest on a thread or its sword")): assert L.count(a) == 1, a; L = L.replace(a, b)
json.loads(L); open(f"{repo}/layouts/sword-immortal.json", "w", encoding="utf-8").write(L)
for look in ("dark", "light"): shutil.copy(f"{repo}/themes/kite-herder-{look}.json", f"{repo}/themes/sword-immortal-{look}.json")
open(f"{repo}/keys-sword-immortal.json", "w").write(open(f"{repo}/keys.json").read().replace("kite-herder", "sword-immortal"))
I = open(f"{repo}/install.sh", encoding="utf-8").read(); I = I.replace('os.path.join(here, "keys.json")', 'os.path.join(here, "keys-sword-immortal.json")').replace("keys.json here", "keys-sword-immortal.json here").replace("kite-herder", "sword-immortal").replace("Kite Herder", "Sword Immortal"); open(f"{repo}/install-sword-immortal.sh", "w", encoding="utf-8").write(I); os.chmod(f"{repo}/install-sword-immortal.sh", 0o755)
