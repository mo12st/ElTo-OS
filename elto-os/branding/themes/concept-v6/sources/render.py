from pathlib import Path
import subprocess,json,shutil
root=Path(__file__).resolve().parent
chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:raise SystemExit('Install Google Chrome or Chromium first.')
for item in json.loads((root/'render-list.json').read_text()):
 out=(root/item['output']).resolve();out.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--force-device-scale-factor=1','--virtual-time-budget=1500','--window-size=1920,'+str(item['height']),'--screenshot='+str(out),(root/item['source']).as_uri()],check=True)
