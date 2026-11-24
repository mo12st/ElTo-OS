from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import json,shutil,zipfile
B=Path('/downloads/elto-retrofuture-v6');R=Path('/downloads/elto-nine-worlds-lore');R.mkdir(exist_ok=True)
worlds=[
('flow','Flow','The quiet current','El follows a green current into a world that gives every task room to breathe.','He arrives on a leaf carried by the current.','ايل ماشي ورا تيار أخضر لحد عالم بيدي كل حاجة مساحتها.','بيوصل على ورقة شجر شايلها التيار.'),
('classic','Classic','The mint home','El finds a mint-green home where a small beginning can become anything.','He arrives along a garden path, then leaves the gate open.','ايل لقى بيت بلون المينت، أي بداية صغيرة فيه ممكن تكبر لأي حاجة.','بيوصل من ممر في جنينة، ويسيب البوابة مفتوحة للي بعده.'),
('retro95','Retro 95','The playful grid','El crosses a lavender grid where yesterday comes back with a mischievous smile.','He arrives through a pixel door beneath a striped sunset.','ايل عدى شبكة بنفسجية، في عالم امبارح راجع فيه بروح لعب جديدة.','بيوصل من باب بكسلات تحت غروب مخطط.'),
('faithful','95 Faithful','The familiar room','El visits a careful little world where every button still knows its place.','He arrives through an old desktop shortcut that never stopped working.','ايل زار عالم صغير، كل زرار فيه لسه فاكر مكانه.','بيوصل من اختصار قديم على سطح المكتب، عمره ما بطل يشتغل.'),
('aero','Aero','The glass horizon','El climbs into a blue sky of glass, light and wide-open views.','He arrives inside a drifting bubble that settles on a glass bridge.','ايل طلع لسما زرقا من زجاج ونور، والمنظر فيها مفتوح للآخر.','بيوصل جوا فقاعة بتنزل بهدوء على كوبري زجاج.'),
('retroaero','Retro Aero Pearl','The floating garden','El discovers a pearl-lit water garden where the future still feels full of wonder.','He arrives on a floating seed beside a bright lagoon.','ايل اكتشف جنينة فوق الميه بنور لؤلؤي، المستقبل فيها لسه مليان دهشة.','بيوصل على بذرة عايمة جنب بحيرة منورة.'),
('y2k','Y2K','The signal city','El tunes into a chrome city where every signal points toward a possible tomorrow.','He arrives as a tiny green blip on a midnight frequency.','ايل لقط إشارة مدينة كروم، كل تردد فيها فاتح احتمال لبكرة.','بيوصل كنقطة خضرا صغيرة على تردد نص الليل.'),
('mono','Mono','The room of light','El steps into a world of paper, shadow and type, and learns how much less can say.','He arrives through the white margin of an unfinished page.','ايل دخل عالم ورق وضِل وخطوط، واتعلم قد إيه القليل يقدر يقول كتير.','بيوصل من الهامش الأبيض لصفحة لسه ما خلصتش.'),
('unix','Unix','The amber outpost','El reaches a quiet terminal outpost where a few clear commands open a whole world.','He arrives at a blinking cursor and types his first hello.','ايل وصل لمحطة طرفية هادية، كام أمر واضح فيها يفتحوا عالم كامل.','بيوصل عند مؤشر بيومض، ويكتب أول سلام.')]
records=[dict(id=k,theme=n,world_title=t,story=s,arrival=a,story_ar=sa,arrival_ar=aa) for k,n,t,s,a,sa,aa in worlds]
pack=dict(status='Proposed lore and UI concept only, not implemented',premise='The nine themes are worlds El has already visited. Each future world he visits becomes a new theme.',tagline="I'm El. ElTo... somewhere",worlds=records,store=dict(heading='New world discovered',body='El found somewhere new. Take a look before you visit.',primary_action='Explore world',secondary_action='Keep my current world',rules=['Preview never applies a theme.','Show actual availability, download size, compatibility and effect level separately from lore.','Install and apply require distinct explicit actions.','Do not mark concept-only worlds as installable.','No forced online feed, background service or gamified unlock requirement.','Classic remains the default. Lore is optional and skippable.']))
(R/'lore.json').write_text(json.dumps(pack,ensure_ascii=False,indent=2))
md='# El has been somewhere\n\nProposed lore and UI concept. Not implemented.\n\n'+pack['premise']+'\n\n'+pack['tagline']+'\n\n'
for w in records:md+=f"## {w['theme']} / {w['world_title']}\n\n{w['story']}\n\nArrival: {w['arrival']}\n\n{w['story_ar']}\n\nالوصول: {w['arrival_ar']}\n\n"
md+='''## Theme Center / New world discovered

El found somewhere new. Take a look before you visit.

Primary: Explore world. Secondary: Keep my current world.

Open a preview with the world story, real screenshots and implementation status. For an unbuilt theme show Concept, not Install. For a validated theme show real download size, requirements, effect level and compatibility. Download/install and Apply are separate explicit actions. Previewing or reading lore never changes the desktop. Keep offline browsing and the last installed theme working; no mandatory account, always-on service, unlock grind or fake scarcity. Lore stays skippable; Classic remains the default.

Arabic concept copy:
عالم جديد اتكتشف
ايل لقى حتة جديدة. خد بصّة قبل ما تزورها.
استكشف العالم / خليك في عالمك الحالي

## Naming and integration

Theme names and identifiers do not change. World subtitles are story labels, not new package names. These are nine past destinations, not nine required sequential levels. No dates or official visit order are invented. The story does not assert that any extra theme is already installable. Keep Concept, Available, Downloaded and Active tied to real implementation state. The El name, snail asset and exact official tagline stay consistent. English/Arabic strings are in lore.json for future localization review. These world subtitles and story lines are new proposals, not pre-existing canon beyond the user's premise.
'''
(R/'LORE.md').write_text(md)
fonts={}
def font(n,serif=False):
 key=(n,serif)
 if key not in fonts:
  p=B/'fonts'/('lora/Lora[wght].ttf' if serif else 'sourcesans3/SourceSans3[wght].ttf');fonts[key]=ImageFont.truetype(str(p),n)
  if not serif:fonts[key].set_variation_by_axes([450])
 return fonts[key]
def txt(d,xy,s,n=26,c='#174639',serif=False):d.text(xy,s,font=font(n,serif),fill=c)
def wrap(d,s,width,n=28):
 lines=[];line=''
 for w in s.split():
  test=(line+' '+w).strip()
  if d.textlength(test,font=font(n))>width:lines.append(line);line=w
  else:line=test
 lines.append(line);return lines
wall={'retro95':'retro95-memphis-v5.png','aero':'aero-orbital-static-frost.png','retroaero':'retroaero-pearl-wallpaper.png','y2k':'y2k-signal-wallpaper.png','mono':'mono-wallpaper.png','unix':'unix-static-v5.png'}
logo=Image.open(B/'logos/logo-dark.png').convert('RGBA');logo=logo.crop(logo.getbbox())
im=Image.new('RGB',(2400,2470),'#e4efe7');d=ImageDraw.Draw(im)
txt(d,(45,25),'El has been somewhere.',60,serif=True);txt(d,(48,105),'Nine visited worlds. Every new journey can become a new theme.',32)
txt(d,(48,155),"I'm El. ElTo... somewhere",28);txt(d,(1610,160),'LORE + UI CONCEPT / NOT BUILT',24)
for i,w in enumerate(records):
 x=45+i%3*785;y=230+i//3*675;cw=740;ch=640
 d.rounded_rectangle((x,y,x+cw,y+ch),16,fill='#f9fcf9',outline='#aacbb6',width=1)
 if w['id'] in wall:art=ImageOps.fit(Image.open(B/'wallpapers'/wall[w['id']]).convert('RGB'),(cw-28,200))
 else:
  col={'flow':'#102a20','classic':'#d3e6d9','faithful':'#008080'}[w['id']];art=Image.new('RGB',(cw-28,200),col);ad=ImageDraw.Draw(art)
  for j in range(4):ad.arc((30+j*70,-90+j*10,770+j*30,360+j*20),170,350,fill='#659c7c' if w['id']!='faithful' else '#c6c6c6',width=5)
 im.paste(art,(x+14,y+14));d.rounded_rectangle((x+28,y+108,x+168,y+194),9,fill='#e4efe7');mark=logo.resize((100,74));im.paste(mark,(x+48,y+114),mark)
 txt(d,(x+27,y+237),w['theme'],39,serif=True);txt(d,(x+28,y+294),w['world_title'].upper(),21,'#4b685b')
 yy=y+342
 for line in wrap(d,w['story'],cw-56,29):txt(d,(x+28,yy),line,29);yy+=39
 yy=max(yy+24,y+493);txt(d,(x+28,yy),'ARRIVAL',20,'#4b685b');yy+=33
 for line in wrap(d,w['arrival'],cw-56,25):txt(d,(x+28,yy),line,25,'#4b685b');yy+=34
# bottom ribbon, never claiming installability
y=2280;d.rounded_rectangle((45,y,2355,2435),14,fill='#d3e6d9');txt(d,(75,y+18),'New world discovered',36,serif=True);txt(d,(75,y+73),'Explore world  >  Preview  >  Check availability  >  Install if supported  >  Apply by choice',28)
txt(d,(75,y+112),'Story is optional. No theme changes itself. Concept-only worlds are never labeled installable.',24)
im.save(R/'elto-nine-worlds-sheet.jpg',quality=95,subsampling=0)
shutil.copy(__file__,R/'render-lore.py')
with zipfile.ZipFile('/downloads/elto-nine-worlds-lore.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in R.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(R.parent))
print('ready')
