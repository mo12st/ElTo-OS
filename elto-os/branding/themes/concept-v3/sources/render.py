from pathlib import Path
import subprocess,json
r=Path(__file__).resolve().parent.parent
for src,out in json.loads((r/'sources/render-list.json').read_text()):
 subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--force-device-scale-factor=1','--window-size=1920,1080','--screenshot='+str(r/out),(r/src).as_uri()],check=True)
