from pathlib import Path
import subprocess,json
r=Path(__file__).resolve().parent
aliases=json.loads((r/'aliases.json').read_text())
for d in (r/'sources').iterdir():
 cur=r/'themes'/('ElTo-'+d.name)/'cursors'
 for p in d.glob('*.conf'):
  subprocess.run(['xcursorgen',p.name,str(cur/p.stem)],cwd=d,check=True)
  for alias in aliases[p.stem]:(cur/alias).write_bytes((cur/p.stem).read_bytes())
