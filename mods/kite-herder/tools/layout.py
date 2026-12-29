"""layouts/kite-herder.json from the shipped main layout: same sheet, panes and panel; own sidebar and header."""
import json,sys
src,out=sys.argv[1:3]; d=json.load(open(src)); by={}
def walk(n):
    if 'id' in n: by[n['id']]=n
    for c in n.get('children',[]): walk(c)
walk(d)
part=lambda p: {"mod":"kite-herder","props":{"part":p}}
# The gap beside each sidebar is its handle: all of it drags, and a line shows there under the pointer.
EDGE={"width":3,"color":"#00000000","hover":"accent"}
gaps=d['options']['pane_gaps']; gaps['default']='4'
for n,patch in gaps['set'].items(): patch['sheet'].update({"gap":max(8,int(n))-EDGE['width'],"divider":EDGE})
by['sheet']['divider']['hover']="accent"
main=by['main']; main['content']['pane'].update({"lone":False,"header":{"content":part("pane"),"height":30}})
# lone panes keep the sheet's own corners; the options below only change split panes' look
SKY=273/2.2
root={"id":"root","type":"column","title":"Kite Herder","preview":"layouts/kite-herder.png","titlebar":"none","traffic_lights":[14,15],
 "background":"chrome","terminal_padding":[8,18],"theme":{"light":"kite-herder-light","dark":"kite-herder-dark"},
 "options":{
  "sky":{"kind":"choice","label":"Sky","description":"The painting over the window, with a kite for every thread.","default":"on","choices":[{"value":"on","label":"On"},{"value":"off","label":"Off"}],
   "set":{"off":{"sky":{"hidden":True},"sidebar-top":{"hidden":False},"sidebar-foot":{"size":{"px":104}},"head":{"size":{"px":46}}}}},
  "wind":{"kind":"switch","label":"Wind","description":"Kites sway, mist drifts and news runs along the strings while the window is in front.","default":True},
  "hours":{"kind":"switch","label":"Real hours","description":"The sky follows your clock: the sun and the moon rise and set as they do in Hanoi.","default":True},
  "daylight":{"kind":"switch","label":"Light by day, dark by night","description":"The theme turns when the sun of this sky rises and sets. What you choose in between holds until the next time.","default":False},
  "storms":{"kind":"switch","label":"Storms","description":"Clouds gather when this Mac runs hot or short of memory.","default":True},
  "flutes":{"kind":"switch","label":"Flutes","description":"A bamboo note, one for each space, when a thread needs you.","default":True},
  "group":{"kind":"choice","label":"Group threads by","description":"The space they run in, or what needs you first.","default":"space","choices":[{"value":"space","label":"Space"},{"value":"state","label":"State"}]},
  "quick_look":{"kind":"switch","label":"Quick look","description":"Rest on a thread or its kite to read the last answer.","default":True},
  "skips":{"kind":"switch","label":"Skip permission prompts","description":"A new session never asks when most of your running ones of the same agent don't. Codex then runs without its sandbox too.","default":False},
  "pane_gaps":gaps},
 "children":[
  {"id":"sky","type":"block","size":{"px":round(SKY,4)},"window_drag":True,"content":part("sky")},
  {"id":"body","type":"row","gap":8-EDGE['width'],"divider":EDGE,"children":[
  {"id":"sidebar","type":"column","size":{"px":320},"min":250,"max":460,"resizable":False,"children":[
   {"id":"sidebar-top","type":"block","hidden":True,"size":{"px":46},"window_drag":True,"content":part("top")},
   {"id":"sidebar-list","type":"block","content":part("list")},
   {"id":"sidebar-foot","type":"block","size":{"px":186},"content":part("foot")}]},
  {"id":"work","type":"column","resizable":False,"children":[
   {"id":"head","type":"block","size":{"px":38},"window_drag":True,"content":part("head")},
   {"id":"work-body","type":"row","resizable":False,"children":[
    by['sheet-left-margin'], by['sheet'], by['sheet-right-margin']]},
   by['work-bottom']]}]}]}
json.dump(root,open(out,'w'),indent=2,ensure_ascii=False); open(out,'a').write('\n')
