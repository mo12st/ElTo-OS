from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
import math,shutil,json,zipfile,hashlib
R=Path('/downloads/elto-classic-installer-v2');R.mkdir(exist_ok=True);(R/'assets').mkdir(exist_ok=True)
B=Path('/downloads/elto-retrofuture-v6');TAG="I'm El. ElTo... somewhere"
P={'bg':'#e7eee5','surface':'#fbfcf7','ink':'#173f35','muted':'#52695d','line':'#c4d4c5','mint':'#d3e8d7','action':'#235d48','gold':'#eacb88','peach':'#ebc8ae'}
@lru_cache(None)
def ft(n,serif=False,bold=False):
 p=B/'fonts'/('lora/Lora[wght].ttf' if serif else 'sourcesans3/SourceSans3[wght].ttf');f=ImageFont.truetype(str(p),n)
 f.set_variation_by_axes([600 if bold else (500 if serif else 450)]);return f

def text(d,xy,s,n=24,c=None,serif=False,bold=False):d.text(xy,s,font=ft(n,serif,bold),fill=c or P['ink'])
def rr(d,xy,fill,rad=16,outline=None):d.rounded_rectangle(xy,rad,fill=fill,outline=outline)
logo=Image.open(B/'logos/logo-dark.png').convert('RGBA');logo=logo.crop(logo.getbbox())
def paste_logo(im,xy,size):
 p=logo.resize(size,Image.Resampling.LANCZOS);im.paste(p,xy,p)
def leaf(d,x,y,s,col):
 d.ellipse((x,y-s,x+s*.65,y+s*.6),fill=col);d.line((x+s*.22,y+s*.3,x+s*.32,y+s),fill='#597c5f',width=max(2,int(s/12)))
def illustration(stage):
 w,h=520,720;im=Image.new('RGB',(w,h));d=ImageDraw.Draw(im)
 for y in range(h):
  q=y/h;a=(217,237,220);b=(247,239,210);d.line((0,y,w,y),fill=tuple(round(a[i]*(1-q)+b[i]*q) for i in range(3)))
 d.ellipse((330,40,480,190),fill='#f7e0a8');d.ellipse((-260,335,650,1100),fill='#b1cdb1');d.ellipse((40,400,780,1050),fill='#85aa8c')
 d.line((520,555,270,570,180,630,280,720),fill='#eee2ba',width=95,joint='curve');d.line((520,555,270,570,180,630,280,720),fill='#f8efd4',width=70,joint='curve')
 for x,y,s in [(35,390,60),(60,520,85),(455,470,75),(385,620,70)]:leaf(d,x,y,s,'#47795c')
 for x,y in [(90,330),(170,392),(350,460),(440,350)]:
  d.ellipse((x,y,x+11,y+11),fill='#f4deb0');d.line((x+6,y+9,x+6,y+37),fill='#5d8d62',width=3)
 if stage==0:
  # welcoming garden arch and open gate
  d.arc((145,150,405,490),180,360,fill='#3e7256',width=20);d.line((145,319,145,540),fill='#3e7256',width=20);d.line((405,319,405,540),fill='#3e7256',width=20)
  for x,y in [(156,240),(187,188),(260,170),(350,195),(390,245)]:leaf(d,x,y,35,'#6a9a6e')
  rr(d,(196,346,355,425),'#f7eed5',8);text(d,(225,362),'hello.',35,serif=True)
 elif stage==1:
  for x,y,col in [(110,345,'#f6e3b9'),(230,320,'#ebc8ae'),(340,382,'#dfeada')]:
   rr(d,(x,y,x+110,y+115),col,12, '#698c71');d.line((x+55,y,x+55,y+110),fill='#9b9374',width=5)
  text(d,(110,250),'take what you need',27,serif=True)
 elif stage==2:
  d.polygon([(110,250),(230,275),(350,240),(440,280),(420,470),(310,435),(200,475),(105,430)],fill='#f6edcf',outline='#6c8a6b',width=3)
  d.line((230,275,200,475),fill='#c2c8a7',width=3);d.line((350,240,310,435),fill='#c2c8a7',width=3)
  d.line((145,375,230,330,295,390,365,325),fill='#ab7952',width=6,joint='curve');d.ellipse((353,311,377,335),fill='#e0ab66')
 elif stage==3:
  d.rectangle((105,395,450,438),fill='#f1d5a8');d.arc((105,300,450,505),180,360,fill='#466f57',width=12)
  for x in range(115,450,35):d.line((x,357,x,435),fill='#466f57',width=5)
  text(d,(180,240),'almost home',31,serif=True)
 else:
  d.polygon([(145,320),(280,210),(415,320)],fill='#3e7256');rr(d,(165,315,398,500),'#f3e6c4',8);d.rectangle((255,380,315,500),fill='#6b9776');rr(d,(190,350,235,400),'#b5d5c0',5);rr(d,(335,350,378,400),'#b5d5c0',5);d.ellipse((285,435,295,445),fill='#f4d59c')
  text(d,(176,155),'you are here.',32,serif=True)
 # actual El identity, not a substitute mascot
 d.ellipse((225,532,422,577),fill='#64826a');paste_logo(im,(230,446),(180,133))
 text(d,(31,650),'EL / FIELD NOTES',18,'#294d3b',bold=True);text(d,(31,679),['01  An open gate','02  Pack light','03  Check the route','04  Cross the bridge','05  Find your home'][stage],23,'#294d3b')
 im.save(R/'assets'/f'el-scene-{stage+1}.png');return im
scenes=[illustration(i) for i in range(5)]
steps=['Welcome','Location','Keyboard','Your setup','Disk','Account','Review','Install','Finish']
def base(idx,stage,title,sub):
 im=Image.new('RGB',(1600,1000),P['bg']);d=ImageDraw.Draw(im)
 # cached, static decoration only
 d.ellipse((1130,-370,1930,440),fill='#d9e6d8');d.ellipse((-240,550,380,1150),fill='#dae4d0')
 text(d,(37,16),'ELTO CLASSIC / INSTALLER DESIGN V2 / CONCEPT ART, NOT RUNNING SOFTWARE',19)
 shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow);rr(sd,(41,75,1565,966),(38,68,46,30),26);shadow=shadow.filter(ImageFilter.GaussianBlur(15));im=Image.alpha_composite(im.convert('RGBA'),shadow).convert('RGB');d=ImageDraw.Draw(im)
 rr(d,(30,65,1570,950),P['surface'],24)
 # left scene as real supplied asset
 art=scenes[idx].resize((438,606));im.paste(art,(50,232))
 paste_logo(im,(67,96),(65,48));text(d,(150,91),'ElTo',39,serif=True);text(d,(68,165),'A place to begin.',29,serif=True)
 text(d,(68,863),TAG,22)
 for i,s in enumerate(steps):
  x=530+i*111
  if i==stage:rr(d,(x-4,96,x+100,150),P['mint'],9)
  text(d,(x+2,104),s,19,P['ink'] if i==stage else P['muted'],bold=i==stage)
 d.line((530,171,1530,171),fill=P['line'],width=1)
 text(d,(530,203),title,43,serif=True);text(d,(532,269),sub,24,P['muted'])
 d.line((530,844,1530,844),fill=P['line'],width=1)
 text(d,(532,879),'Your desktop. Your direction.',22,P['muted'])
 return im,d

def button(d,x,s,primary=False,disabled=False):
 rr(d,(x,870,x+185,924),'#dfe7df' if disabled else (P['action'] if primary else '#f4f6ed'),10,P['line']);text(d,(x+22,882),s,24,P['muted'] if disabled else ('white' if primary else P['ink']))
def card(d,xy,title,desc,icon):
 x,y,x2,y2=xy;rr(d,(x+2,y+5,x2+2,y2+5),'#e5eadf',15);rr(d,xy,'#ffffff',15,P['line']);rr(d,(x+19,y+21,x+71,y+73),'#edf2e4',12);text(d,(x+34,y+29),icon,26);text(d,(x+90,y+17),title,26,bold=True);text(d,(x+90,y+54),desc,22,P['muted'])

im,d=base(0,0,'A little beginning. A whole world.','Welcome to ElTo. Let us make this place yours.')
rr(d,(530,335,1525,485),'#e3eddd',18);text(d,(560,359),TAG,36,serif=True);text(d,(560,420),'Choose what belongs. Leave the rest behind.',26)
card(d,(530,516,1525,615),'Speak your language','English  /  Choose language and keyboard next','Aa')
card(d,(530,638,1525,737),'Feel at home','Accessibility, readable text and a familiar Classic desktop','+')
text(d,(535,784),'Disk changes are reviewed separately before installation.',22,P['muted']);button(d,1340,'Begin >',True);im.save(R/'01-welcome.png')

im,d=base(1,3,'Pack light. Make it yours.','Optional apps start off. Choose only what you need.')
text(d,(530,328),'DESKTOP FEEL',19,P['muted'],bold=True)
rr(d,(530,366,1007,432),P['mint'],12,P['line']);text(d,(552,382),'(o) Normal',27)
rr(d,(1028,366,1525,432),'#ffffff',12,P['line']);text(d,(1050,382),'( ) Low-effects',27)
text(d,(533,448),'Hardware may suggest. You always decide.',21,P['muted'])
for j,(a,b) in enumerate([('Everyday & study','Productivity and learning apps'),('Development','Compilers and tools, no automatic services'),('Gaming','Optional gaming tools, no silent drivers'),('Media','Optional audio and video apps')]):
 y=497+j*72;rr(d,(530,y,1525,y+61),'#ffffff',12,P['line']);d.rectangle((552,y+18,576,y+42),outline=P['ink'],width=2);text(d,(598,y+13),a,24,bold=True);text(d,(930,y+15),b,21,P['muted'])
text(d,(535,805),'See exact apps, themes and resolved sizes >',22);button(d,1130,'< Back');button(d,1340,'Review >',True);im.save(R/'02-questionnaire.png')

im,d=base(2,6,'A clear view before the next step.','Illustrative summary. No disk has been selected.')
rr(d,(530,330,1525,678),'#ffffff',18,P['line'])
for i,(a,b) in enumerate([('Desktop','Classic / Normal effects'),('Optional bundles','None selected'),('Downloads','No optional bundles requested'),('Install size','Waiting for package resolution'),('Disk plan','Not selected, review Disk setup')]):
 y=352+i*63;text(d,(555,y),a,23,P['muted']);text(d,(850,y),b,24)
 if i<4:d.line((554,y+47,1502,y+47),fill='#e5eadd')
rr(d,(530,707,1525,814),'#f5ead0',14);text(d,(555,725),'Your files deserve a separate decision.',27,serif=True);text(d,(555,767),'Install stays disabled until a real disk plan is reviewed and confirmed.',23)
button(d,1130,'< Back');button(d,1340,'Install',True,True);im.save(R/'03-review.png')

im,d=base(3,7,'A new home is taking shape.','Illustrative progress. This artwork did not run an installation.')
rr(d,(530,335,1525,577),'#e3eddd',18);text(d,(563,365),'Only what you chose.',38,serif=True);text(d,(563,431),'A small base. Your selected tools. A familiar place to land.',25);text(d,(563,491),'More can wait until you need it.',25)
text(d,(532,630),'Installing the selected base system',28);text(d,(1458,630),'62%',27,bold=True)
rr(d,(530,688,1525,704),'#e1e7db',8);rr(d,(530,688,1147,704),P['action'],8)
text(d,(532,741),'Show installation details >',23);text(d,(532,789),'Progress, errors and logs must reflect real backend state.',21,P['muted']);button(d,1340,'Installing',False,True);im.save(R/'04-progress.png')

im,d=base(4,8,'Somewhere new. Somewhere yours.','Finish-state concept, not evidence of a completed installation.')
rr(d,(530,335,1525,563),'#e3eddd',18);text(d,(565,372),'Welcome home.',49,serif=True);text(d,(565,457),TAG,31,serif=True)
text(d,(535,613),'Shown only after real installation checks succeed.',27);text(d,(535,663),'Review the result, then restart into your Classic desktop.',24,P['muted'])
rr(d,(530,723,1525,808),'#ffffff',14,P['line']);d.rectangle((553,750,579,776),outline=P['ink'],width=2);text(d,(600,745),'Restart now',25,bold=True);text(d,(835,749),'Review removable-media guidance before reboot.',21,P['muted']);button(d,1340,'Done',True);im.save(R/'05-finish.png')

board=Image.new('RGB',(2600,2770),P['bg']);d=ImageDraw.Draw(board)
text(d,(40,24),'ElTo Classic / Somewhere feels like home.',60,serif=True);text(d,(43,109),'Installer v2: illustrated field notes, warm light, layered cards and quiet mint.',30)
text(d,(43,159),'CONCEPT ART / Static illustrations, no blur needed at runtime / No real installation shown',24)
for i,p in enumerate(sorted(R.glob('0*.png'))):
 x=40+i%2*1280;y=230+i//2*825;board.paste(Image.open(p).resize((1240,775)),(x,y))
x,y=1345,1900;text(d,(x,y),'A journey, not a blank form.',44,serif=True)
for j,s in enumerate(['El opens the garden gate.','He packs only what belongs.','He checks the route before leaving.','He crosses the bridge into a new home.','Every scene is a cached static asset.']):text(d,(x,y+100+j*66),s,29)
text(d,(x,y+500),'Native controls stay real and readable.',28);text(d,(x,y+548),'No heavy effects, forced animation or hidden choices.',25)
board.save(R/'elto-classic-installer-v2-board.jpg',quality=95,subsampling=0)
for family in ['lora','sourcesans3']:shutil.copytree(B/'fonts'/family,R/'fonts'/family,dirs_exist_ok=True)
shutil.copy(B/'logos/logo-dark.png',R/'assets/el-original-dark.png');shutil.copy(__file__,R/'render-v2.py')
(R/'tokens.json').write_text(json.dumps(P,indent=2))
(R/'IMPLEMENTATION.md').write_text('''# Classic installer v2 / illustrated journey

Concept art only, not Calamares screenshots or VM install proof. Supersedes the v1 visual direction, not its safety requirements. Five actual original static scene assets in assets/: open gate, light packing, route map, bridge, home. They use the approved El snail silhouette over new garden illustrations. No image-generation service, remote asset or animation is required. Optional theme-world lore is separate; these are installer journey scenes, not a new set of themes.

Use PNG scenes as a static welcome/slideshow region, scaled with aspect ratio preserved. At short/narrow window sizes omit the illustration region before reducing form readability. Keep the real content pane flexible. Do not flatten labels/fields/buttons into a screenshot background. A hero welcome and finish can use larger scene regions. Shadows in artwork are composition depth; runtime can use a pre-rendered edge or a 1px border, no live blur. All scene assets are static, with no recurring renderer/daemon. This is not a measured performance claim.

Tokens in tokens.json. Warm off-white surface #fbfcf7, mint #d3e8d7, deep green #173f35, action #235d48, muted #52695d, pale gold #eacb88 and peach #ebc8ae used only as illustration detail. Lora 500 headings, Source Sans 3 450 body / 600 section names. Bundled OFL licenses. Reference canvas 1600x1000, not mandatory Qt dimensions. Use real scalable UI point sizes, typically 11-12pt body, 22-28pt headings; localize using Noto Sans fallback. Test Arabic/RTL rather than assuming these English paintings prove support. Exact tagline: I'm El. ElTo... somewhere

Pinned Calamares branding schema must be checked before adding any branding keys. Theme native Qt controls using narrow stylesheet selectors. Sidebar in v1 is replaced here by a quiet top stepper, if the pinned framework permits it without brittle overrides; otherwise keep native sidebar with the v2 artwork and tokens. No promise that stock Calamares can match every layout without module/UI work. Stage titles and stepper are navigation, not permission to skip disk/account/location/keyboard steps.

Questionnaire has four separate bundles, all off. Use cases suggest app choices, never silently select them. Sizes and package lists must come from resolved real packages. Normal is an illustrative selected state, not policy replacing user choice. Review has no disk selected; Install remains disabled. Separate destructive-change confirmation is mandatory. Progress and finish must only reflect backend state; never copy 62% into functioning UI. No automatic reboot, services or driver install is implied.

Implementation QA still required: actual rendered Qt pixels at 1024x768 / 1366x768, 100/125/200% scale, long localized strings, keyboard focus/tab order, screen-reader names, disabled/error/high-contrast states, visible scroll and no clipped bottom actions. Keep native focus/check/radio semantics, 44px-equivalent hit targets and adequate text contrast. A neutral caution needs text/symbol, not only a color. Dummy questionnaire first; pinned Calamares on disposable disk, real install/reboot/error testing before ISO inclusion. None of those validations is claimed here.
''')
with zipfile.ZipFile('/downloads/elto-classic-installer-v2-design.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in R.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(R.parent))
p=Path('/downloads/elto-classic-installer-v2-design.zip');print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
