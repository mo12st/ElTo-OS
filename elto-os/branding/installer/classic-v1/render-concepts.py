from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import shutil,json,zipfile,hashlib
R=Path('/downloads/elto-classic-installer-concept');R.mkdir(exist_ok=True)
B=Path('/downloads/elto-retrofuture-v6')
C=dict(bg='#e4efe7',rail='#d3e6d9',surface='#f9fcf9',ink='#174639',muted='#4b685b',line='#aacbb6',accent='#4b9670',select='#c8e1d1',disabled='#dce5df')
TAG="I'm El. ElTo... somewhere"
@lru_cache(None)
def f(n,serif=False):
 p=B/'fonts'/('lora/Lora[wght].ttf' if serif else 'sourcesans3/SourceSans3[wght].ttf');o=ImageFont.truetype(str(p),n)
 if not serif:o.set_variation_by_axes([450])
 return o
logo=Image.open(B/'logos/logo-dark.png').convert('RGBA');logo=logo.crop(logo.getbbox())
def text(d,xy,s,n=24,c=None,serif=False):d.text(xy,s,font=f(n,serif),fill=c or C['ink'])
def rect(d,xy,col='surface',radius=12,line=True):d.rounded_rectangle(xy,radius,fill=C.get(col,col),outline=C['line'] if line else None,width=1)
def button(d,xy,s,primary=False,disabled=False):
 rect(d,xy,'disabled' if disabled else ('ink' if primary else 'surface'),8);text(d,(xy[0]+20,xy[1]+10),s,23,C['muted'] if disabled else ('white' if primary else C['ink']))
steps=['Welcome','Location','Keyboard','Your setup','Disk setup','Account','Review','Install','Finish']
def shell(stage,title,subtitle):
 im=Image.new('RGB',(1400,900),C['bg']);d=ImageDraw.Draw(im)
 text(d,(32,15),'ELTO CLASSIC / INSTALLER CONCEPT ART / NOT RUNNING SOFTWARE',18)
 rect(d,(28,60,1372,866),'surface',18);rect(d,(28,60,310,866),'rail',18)
 im.alpha_composite(logo.resize((84,62)),(60,92)) if im.mode=='RGBA' else im.paste(logo.resize((84,62)),(60,92),logo.resize((84,62)))
 text(d,(60,165),'ElTo',47,serif=True);text(d,(60,228),'A place to begin.',22)
 for i,s in enumerate(steps):
  y=299+i*45
  if i==stage:rect(d,(46,y-2,290,y+37),'select',6,False)
  text(d,(61,y),f'{i+1:02}  {s}',23)
 text(d,(350,98),title,42,serif=True);text(d,(352,160),subtitle,23,C['muted'])
 d.line((350,773,1329,773),fill=C['line'],width=1)
 text(d,(350,815),TAG,22)
 return im,d

def choice(d,y,title,desc,selected=False,radio=False):
 rect(d,(350,y,1328,y+91),'select' if selected else 'surface',9)
 if radio:d.ellipse((370,y+26,394,y+50),outline=C['ink'],width=2)
 else:d.rectangle((370,y+26,394,y+50),outline=C['ink'],width=2)
 if selected:d.ellipse((377,y+33,387,y+43),fill=C['ink'])
 text(d,(412,y+13),title,25);text(d,(412,y+50),desc,21,C['muted'])

im,d=shell(0,'Welcome to ElTo.','A small start. Room for what you need.')
rect(d,(350,224,1328,480),'rail',12,False)
im.paste(logo.resize((187,138)),(1110,278),logo.resize((187,138)))
text(d,(384,260),TAG,35,serif=True);text(d,(384,331),'Set up your language, keyboard and access needs.',25)
text(d,(384,377),'Choose optional apps. Review every disk change.',25)
text(d,(350,518),'Language',23);rect(d,(350,555,870,608));text(d,(370,565),'English                              v',26)
text(d,(350,644),'Accessibility options',24);text(d,(350,684),'Larger text, high contrast and keyboard navigation.',22,C['muted'])
button(d,(1145,797,1328,848),'Continue >',True);im.save(R/'01-welcome.png')

im,d=shell(3,'Make room for your needs.','Optional bundles start off. You can add apps later.')
text(d,(350,215),'Desktop effects',23)
rect(d,(350,253,820,308),'select',8);text(d,(370,263),'(o) Normal',25)
rect(d,(842,253,1328,308));text(d,(862,263),'( ) Low-effects',25)
text(d,(350,327),'A suggestion, never a forced hardware choice.',21,C['muted'])
choice(d,375,'Everyday & study','Optional productivity apps. Show exact package list.')
choice(d,478,'Development','Optional compilers and tools. No service starts by itself.')
choice(d,581,'Gaming & media','Separate app choices in details. No silent driver installs.')
text(d,(350,700),'View individual apps and themes >',23)
button(d,(943,797,1124,848),'< Back');button(d,(1145,797,1328,848),'Continue >',True);im.save(R/'02-questionnaire.png')

im,d=shell(6,'Review before you install.','Example summary. Nothing has been written to disk.')
rows=[('Desktop','Classic / Normal effects'),('Optional bundles','None selected'),('Internet downloads','No optional bundles requested'),('Install size','Awaiting package resolution'),('Account','Local account, reviewed in Account'),('Disk and partition plan','Not selected, return to Disk setup')]
for i,(a,b) in enumerate(rows):
 y=222+i*70;text(d,(350,y),a,23,C['muted']);text(d,(665,y),b,24);d.line((350,y+52,1328,y+52),fill=C['line'])
rect(d,(350,670,1328,744),'rail',8);text(d,(370,683),'Disk plan is required. Destructive changes need their own confirmation.',23)
text(d,(370,713),'This preview cannot start an installation.',21,C['muted'])
button(d,(943,797,1124,848),'< Back');button(d,(1145,797,1328,848),'Install',True,True);im.save(R/'03-review.png')

im,d=shell(7,'A new home is taking shape.','Illustrative progress only. No installer was run for this artwork.')
rect(d,(350,226,1328,529),'rail',12,False)
im.paste(logo.resize((220,163)),(1040,285),logo.resize((220,163)))
text(d,(385,267),'Small by choice.',37,serif=True);text(d,(385,334),'Your selected apps, your familiar Classic desktop.',25)
text(d,(385,380),'More can be added when you need it.',25)
text(d,(350,571),'Installing the selected base system',27);text(d,(1260,574),'62%',26)
rect(d,(350,624,1328,639),'disabled',7,False);rect(d,(350,624,956,639),'accent',7,False)
text(d,(350,669),'Package details and errors stay available in the real installer.',22,C['muted'])
text(d,(350,712),'Show installation log >',23)
button(d,(1145,797,1328,848),'Installing',False,True);im.save(R/'04-progress.png')

im,d=shell(8,'Welcome home.','Finish-state concept. Actual install and reboot tests are still required.')
im.paste(logo.resize((250,185)),(710,235),logo.resize((250,185)))
text(d,(555,470),TAG,34,serif=True)
text(d,(480,540),'ElTo is ready when installation checks succeed.',27)
text(d,(480,584),'Review the result, then restart into your new desktop.',24,C['muted'])
rect(d,(350,658,1328,734),'rail',8);text(d,(373,679),'[ ] Restart now   /   removable-media guidance appears before reboot.',24)
button(d,(1145,797,1328,848),'Done',True);im.save(R/'05-finish.png')

board=Image.new('RGB',(2400,2470),C['bg']);bd=ImageDraw.Draw(board)
text(bd,(44,23),'ElTo Classic / The installer, at your pace.',52,serif=True)
text(bd,(46,98),'Concept art | Mint, El the snail and the official tagline | No real installation shown',27)
for i,p in enumerate(sorted(R.glob('0*.png'))):
 x=40+(i%2)*1180;y=175+(i//2)*750
 tile=Image.open(p).resize((1140,733),Image.Resampling.LANCZOS);board.paste(tile,(x,y))
x,y=1220,1675
text(bd,(x+25,y+35),'Classic, without extra weight.',40,serif=True)
for j,s in enumerate(['One quiet sidebar for the whole journey.','Normal or Low-effects is always your choice.','Optional apps are never preselected.','Disk changes get a separate confirmation.','Progress and failure states must be truthful.','Native controls, focus rings, scalable text.']):text(bd,(x+25,y+130+j*70),s,29)
text(bd,(x+25,y+600),'Design targets, not shipped behavior.',26,C['muted'])
board.save(R/'elto-classic-installer-board.jpg',quality=95,subsampling=0)
(R/'tokens.json').write_text(json.dumps(C,indent=2))
for family in ['lora','sourcesans3']:shutil.copytree(B/'fonts'/family,R/'fonts'/family,dirs_exist_ok=True)
shutil.copy(B/'logos/logo-dark.png',R/'el-snail-dark.png')
logo.save(R/'el-snail-trimmed.png')
shutil.copy(__file__,R/'render-concepts.py')
(R/'IMPLEMENTATION.md').write_text('''# ElTo Classic installer design handoff

Concept art only. These screens are not screenshots of Calamares, an installation or a reboot. Package sizes, completion, and progress must come from the real backend, never this artwork.

## Visual tokens

See tokens.json for exact colors. Background #e4efe7; sidebar #d3e6d9; content #f9fcf9; primary ink/action #174639; secondary text #4b685b; borders #aacbb6; selection #c8e1d1; progress #4b9670. Use a 1px border, restrained 8-12px radii and no blur, animated wallpaper, or persistent animation. Rounded container geometry is optional if native Calamares makes it fragile.

Headings use Lora medium, body and controls Source Sans 3 regular/medium. Both bundled with OFL licenses. Reference artwork is 1400x900; sizes in the renderer are composition pixels, not mandatory Qt point sizes. Start UI text at 11-12pt, headings 22-28pt. Use fonts installed with the branding package; provide Noto Sans as the localized body fallback, including Arabic. This English concept does not claim Arabic/RTL validation.

Use el-snail-trimmed.png with its preserved transparent background and aspect ratio. Original el-snail-dark.png is also included. Do not redraw El or stretch him. Use the logo on welcome and finish; small branding in the sidebar is enough on forms. Keep the literal tagline in UTF-8: I'm El. ElTo... somewhere

## Calamares integration boundaries

This is a design target, not a tested configuration or stylesheet. Map the background, logo, window/slideshow assets and names through the pinned Calamares version's branding schema. Confirm the actual schema before adding keys. The five PNGs are review references, not screens to ship as flattened backgrounds with fake controls. Use layouts and native controls for forms, labels and buttons. A stylesheet may style those controls, but questionnaire structure/selection logic requires the relevant real module, not CSS alone. No code or config here changes the ISO.

Keep the normal location, keyboard, disk, account and summary steps. The sidebar shows the full journey; the board focuses on five requested checkpoints. The questionnaire screen is a visual overview: gaming and media need distinct optional choices in implementation, and use cases should suggest individual app choices rather than silently select them. Provide package details and resolved download/disk sizes when known, never made-up estimates. More app rows should scroll inside the content region while navigation stays visible. Hardware detection may suggest Normal/Low-effects but never force it. Normal here is an illustrative selection, not a new policy overriding the approved model.

The Review example intentionally has no disk selected, so Install is disabled. A valid real disk plan needs the separate destructive-change confirmation. Never hide data-loss information behind the mint theme. Progress must reflect backend state; expose logs and errors. The illustrated finish appears only after success in real software. Do not promise success, auto-reboot, or cancelability that the backend cannot provide.

## Implementation checks

Keep global stylesheet selectors narrow. Do not replace native focus, check, radio, disabled, error and high-contrast states with color alone. Ensure keyboard order and screen-reader names, 44px-equivalent pointer targets, wrapping and scalable text. Test at 1024x768 and 1366x768 with 100%, 125% and 200% text, long localized strings, RTL and missing font fallback. Let the sidebar collapse or content scroll on short screens. Test contrast against the final rendered Qt palette, especially disabled text and selected rows. No claim that these tests have passed.

Keep this branding separate from actual install validation. First run the dummy questionnaire, then a pinned Calamares build on disposable VM disks, package resolution, install/reboot and error-path checks before including it in an ISO.
''')
with zipfile.ZipFile('/downloads/elto-classic-installer-design.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in R.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(R.parent))
p=Path('/downloads/elto-classic-installer-design.zip');print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
