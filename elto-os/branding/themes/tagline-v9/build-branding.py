from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import json,shutil,zipfile,hashlib
R=Path('/downloads/elto-tagline-branding-v9');R.mkdir(exist_ok=True);B=Path('/downloads/elto-retrofuture-v6');TAG="I'm El. ElTo... somewhere"
T={
'classic':dict(name='Classic',bg='#e4efe7',ink='#174639',accent='#c8e1d1',font='lora',wall=None),
'flow':dict(name='Flow',bg='#102a20',ink='#b7e4cc',accent='#28513b',font='outfit',wall=None),
'retro95':dict(name='Retro95',bg='#bcb2d6',ink='#34234b',accent='#e2b9e6',font='barlow',wall='retro95-memphis-v5.png'),
'faithful':dict(name='Faithful95',bg='#008080',ink='#111111',accent='#c6c6c6',font='archivonarrow',wall=None),
'aero':dict(name='Aero',bg='#c2e7f1',ink='#14546c',accent='#e8fbff',font='exo2',wall='aero-orbital-static-frost.png'),
'retroaero':dict(name='Pearl',bg='#d7f5f8',ink='#256e89',accent='#a7deea',font='comfortaa',wall='retroaero-pearl-wallpaper.png'),
'y2k':dict(name='Y2K',bg='#0b142a',ink='#daebf5',accent='#273b5e',font='rajdhani',wall='y2k-signal-wallpaper.png'),
'mono':dict(name='Mono',bg='#f0f0ea',ink='#111111',accent='#ffffff',font='spacegrotesk',wall='mono-wallpaper.png'),
'unix':dict(name='Unix',bg='#071209',ink='#91cb9c',accent='#142a19',font='ibmplexmono',wall='unix-static-v5.png')}
@lru_cache(None)
def ft(k,n):
 p=next((B/'fonts'/T[k]['font']).glob('*.ttf'));f=ImageFont.truetype(str(p),n)
 try:
  axes=f.get_variation_axes();f.set_variation_by_axes([500 if a['name']==b'Weight' else a['default'] for a in axes])
 except:pass
 return f
def txt(d,k,xy,s,n=30,c=None):d.text(xy,s,font=ft(k,n),fill=c or T[k]['ink'])
def base(k):
 t=T[k];im=Image.new('RGB',(1920,1080),t['bg'])
 if t['wall']:im=Image.open(B/'wallpapers'/t['wall']).convert('RGB').resize((1920,1080))
 return im
def panel(d,k,xy):
 t=T[k]
 if k in ['faithful','retro95']:
  d.rectangle(xy,fill=t['accent'],outline='white',width=5);x,y,x2,y2=xy;d.rectangle((x+5,y+5,x2-5,y+50),fill='#000080' if k=='faithful' else '#7b57ac');txt(d,k,(x+20,y+12),'ElTo / '+t['name'],25,'white')
 elif k=='unix':d.rectangle(xy,fill=t['bg'],outline=t['ink'],width=2)
 elif k=='mono':d.rectangle(xy,fill=t['bg']);d.line((xy[0],xy[1],xy[2],xy[1]),fill=t['ink'],width=7)
 elif k=='y2k':
  x,y,x2,y2=xy;d.polygon([(x,y),(x2-50,y),(x2,y+50),(x2,y2),(x+50,y2),(x,y2-50)],fill=t['accent'],outline='#9aafca',width=3);d.rectangle((x+25,y+30,x+32,y2-30),fill='#c5f372')
 else:d.rounded_rectangle(xy,radius=65 if k in ['flow','retroaero'] else 18,fill=t['accent'],outline=t['ink'],width=1)
def screen(k,kind):
 t=T[k];im=base(k);d=ImageDraw.Draw(im)
 if kind=='welcome':
  if k=='classic':
   panel(d,k,(155,190,1765,850));txt(d,k,(235,260),'Welcome to ElTo.',70);txt(d,k,(235,395),TAG,66);txt(d,k,(235,560),'A place to begin. A desktop to make your own.',31);txt(d,k,(1400,740),'Continue >',30)
  elif k=='flow':
   panel(d,k,(100,230,1820,800));txt(d,k,(190,305),'Find your flow.',65);txt(d,k,(190,430),TAG,68);txt(d,k,(1300,670),'Begin your journey >',30)
  elif k=='retro95':
   panel(d,k,(260,170,1660,900));txt(d,k,(320,300),'WELCOME TO YOUR NEXT DESKTOP!',52);txt(d,k,(320,440),TAG,72);txt(d,k,(320,610),'[1] Explore   [2] Customize   [3] Make something',30);txt(d,k,(1380,790),'Next >',35)
  elif k=='faithful':
   panel(d,k,(370,180,1550,920));txt(d,k,(420,300),'Welcome to ElTo',65);txt(d,k,(420,430),TAG,67);txt(d,k,(420,590),'This wizard introduces your new desktop.',33);txt(d,k,(1200,790),'< Back   Next >',32)
  elif k=='aero':
   panel(d,k,(180,180,1740,880));txt(d,k,(250,280),'A clearer place to start',68);txt(d,k,(250,430),TAG,68);txt(d,k,(250,625),'Your desktop, ready for a new view.',32);txt(d,k,(1430,770),'Start >',30)
  elif k=='retroaero':
   panel(d,k,(210,200,1710,890));txt(d,k,(360,300),'Welcome to your world',64);txt(d,k,(360,460),TAG,60);txt(d,k,(360,630),'Little details. New possibilities.',32);txt(d,k,(1350,760),'Let’s begin',32)
  elif k=='y2k':
   panel(d,k,(140,180,1780,900));txt(d,k,(230,270),'ELTO // FIRST CONTACT',64);txt(d,k,(230,430),TAG,78);txt(d,k,(230,625),'DESTINATION: YOUR DESKTOP',34);txt(d,k,(1280,780),'[ ENTER SYSTEM ]',32)
  elif k=='mono':
   panel(d,k,(130,140,1790,930));txt(d,k,(160,200),'01 / BEGIN',40);txt(d,k,(160,345),TAG,92);txt(d,k,(160,600),'Your desktop. Your direction.',50);txt(d,k,(1410,820),'Continue >',32)
  else:
   panel(d,k,(100,150,1820,920));txt(d,k,(150,210),'elto-first-run :: welcome',38);txt(d,k,(150,380),TAG,76);txt(d,k,(150,580),'[1] explore   [2] configure   [3] start',32);txt(d,k,(150,790),'[Enter] continue    [F1] help',32,'#e1c56c')
 elif kind=='boot':
  panel(d,k,(300,230,1620,820));txt(d,k,(390,315),'ElTo' if k not in ['y2k','unix'] else 'ELTO / STARTUP',85);txt(d,k,(390,460),TAG,68);txt(d,k,(390,610),'Starting your space…' if k!='unix' else '[....] starting desktop session',30);d.rectangle((390,700,1480,708),fill=t['ink'])
 elif kind=='login':
  orig=B/'concepts'/f'{k}-login-v6.png';im=Image.open(orig).convert('RGB');d=ImageDraw.Draw(im)
  # Footer is additive and does not cover credentials or existing concept labels.
  d.rectangle((0,978,1920,1040),fill=t['bg']);txt(d,k,(65,989),TAG,34,'white' if k=='faithful' else None)
 elif kind=='wallpaper':
  # Quiet branding variants. Main wallpaper art stays available unchanged in v6.
  if k in ['classic','flow']:
   d.ellipse((1100,50,2100,1050),outline=t['ink'],width=3);d.ellipse((1250,210,1950,910),outline=t['ink'],width=2)
  if k=='faithful':d.rectangle((70,780,1500,980),fill='#c6c6c6',outline='white',width=4)
  elif k=='mono':d.rectangle((65,780,1775,990),fill='#f0f0ea');d.line((85,795,1755,795),fill='#111111',width=6)
  elif k not in ['classic','flow','mono','unix']:panel(d,k,(65,750,1775,990))
  txt(d,k,(105,820),TAG,68,'#d3f4dd' if k=='unix' else ('white' if k=='flow' else None))
 elif kind=='banner':
  im=Image.new('RGB',(1600,380),t['bg']);d=ImageDraw.Draw(im);panel(d,k,(15,15,1585,365));txt(d,k,(65,85),'ElTo OS / '+t['name'],34,None);txt(d,k,(65,185),TAG,66,None)
 if kind not in ['banner','wallpaper']:
  d.rectangle((0,1042,1920,1080),fill='#07180f');txt(d,k,(25,1048),'CONCEPT ART / NOT A RUNNING SYSTEM',20,'#cce8d5')
 return im
for kind in ['welcome','boot','login','wallpaper','banner']:(R/kind).mkdir(exist_ok=True)
for k in T:
 for kind in ['welcome','boot','login','wallpaper','banner']:
  im=screen(k,kind);im.save(R/kind/(k+('.png' if kind=='banner' else '.jpg')),**({} if kind=='banner' else {'quality':95,'subsampling':0}))
for kind in ['welcome','boot','login','wallpaper','banner']:
 w,h=(640,360) if kind!='banner' else (640,152);out=Image.new('RGB',(w*3,h*3+70),'#e8eee8');d=ImageDraw.Draw(out);d.text((20,15),'ElTo / official tagline / '+kind+' / nine identities',font=ft('classic',30),fill='#174639')
 for i,k in enumerate(T):out.paste(Image.open(R/kind/(k+('.png' if kind=='banner' else '.jpg'))).resize((w,h)),(i%3*w,70+i//3*h))
 out.save(R/(kind+'-nine-themes.jpg'),quality=95)
(R/'branding.json').write_text(json.dumps(dict(tagline=TAG,spelling='Exact user wording. ASCII apostrophe, three periods, lowercase somewhere. Do not translate or alter.',status='Official wording; all screen treatments are design concepts.',themes=T),indent=2))
(R/'README.md').write_text('# ElTo OS\n\n![ElTo tagline banner](banner/classic.png)\n\n'+TAG+'\n\nOfficial tagline, preserved verbatim. The three periods are literal, not an ellipsis glyph. Do not add a final period, translate it, or change capitalization.\n\n## Included\n\nNine identities each have a welcome concept, boot concept, additive login-footer concept, branded wallpaper variant and README banner. The welcome layouts follow their own theme grammar. Banners can be used as the README image; keep the exact tagline in the alt text and plain text too.\n\nAll screens are concept art. No installer, bootloader or login manager has been changed or VM-tested. The newly drawn boot variants are visual targets, not implemented splash screens. Branded wallpaper variants are optional; the original unbranded wallpapers stay unchanged. The v6 login layout is preserved with an additive footer. Font licenses and manifests are bundled. Main design archives remain unchanged.\n\nConcept film uses the tagline at power-on, welcome, boot and login, and on the desktop before/after the example theme switch.\n')
shutil.copy2(__file__,R/'build-branding.py');shutil.copytree(B/'fonts',R/'fonts',dirs_exist_ok=True)
(R/'checklist.md').write_text('Exact wording verified against original user message in parent transcript, 24 November 2026 03:51:50 EET. Preserve apostrophe/case/three periods. Nine themes, five treatments each. Original themes only. Static concept labels on screens. No ISO/runtime claim. Do not overwrite prior assets.\n')
z=Path('/downloads/elto-official-tagline-branding-v9.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:
 for p in R.rglob('*'):
  if p.is_file():f.write(p,p.relative_to(R.parent))
with zipfile.ZipFile(z) as f:assert f.testzip() is None
print('zip',z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest())
