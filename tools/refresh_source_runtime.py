"""Three-way refresh of runtime; retains destination adaptations, never overwrites conflicts."""
from pathlib import Path
import subprocess,re,json,tempfile
R=Path(__file__).resolve().parents[1];S=R.parent/'attendance-source'
BASE='e0a39bc839d766f32418fad0354a640a411cc37f'
KEY='sb_publishable_aClD6oI0rr-KwanFlRyUTg_GUQKwRw0'
sourcekey=re.search(r'SUPABASE_ANON_KEY:\s*"([^"]+)"',(S/'index.html').read_text())[1]
def normalize(s,name):
 s=s.replace('waluhdgqhwjjwmflhrle','xkeowpbbsllfuauifdqb').replace(sourcekey,KEY)
 s=s.replace('baekeok','franchise').replace('Baekeok','Franchise').replace('백억커피','프랜차이즈').replace('인하대학교점','현재 지점').replace('인하대점','현재 지점')
 s=s.replace('logo_combine.jpg','brand.svg').replace('logo_single.jpg','brand.svg')
 s=s.replace('1-0on5kKhnIrjrutEDAR9y4nkBGlB1VL6YaLD49eG024','')
 if name.endswith('.html'):s=s.replace('<head>','<head><script src="tenant-context.js?v=005"></script>',1)
 if name=='index.html':s=re.sub(r'const APP_VERSION="v0\.[0-9]+"','const APP_VERSION="v0.05"',s)
 return s
changes=[];conflicts=[]
for src in S.iterdir():
 if src.suffix not in ['.html','.js','.css'] or src.name.startswith(('qa_','test_','visual_qa')) or src.name=='operations_reference_v208.js':continue
 dest=R/src.name;theirs=normalize(src.read_text(),src.name)
 if not dest.exists():dest.write_text(theirs);changes.append(src.name);continue
 base=subprocess.run(['git','show',BASE+':'+src.name],cwd=S,capture_output=True,text=True)
 if base.returncode:continue
 base=normalize(base.stdout,src.name)
 ours=dest.read_text().replace('tenant-context.js?v=004','tenant-context.js?v=005')
 ours=re.sub(r'const APP_VERSION="v0\.04"','const APP_VERSION="v0.05"',ours)
 # Update the existing public credential without changing authorization headers.
 ours=re.sub(r'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',KEY,ours)
 with tempfile.TemporaryDirectory() as td:
  paths=[Path(td)/x for x in ['ours','base','theirs']]
  for p,v in zip(paths,[ours,base,theirs]):p.write_text(v)
  merge=subprocess.run(['git','merge-file','-p',*map(str,paths)],capture_output=True,text=True)
  if merge.returncode:conflicts.append(src.name)
  dest.write_text(merge.stdout);changes.append(src.name)
(R/'provenance/source-runtime-baseline.json').write_text(json.dumps({'source':'koith/attendance-proto','sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=S,text=True).strip(),'version':'v0.392','previous_sha':BASE,'destination_version':'v0.05','conflicts':conflicts},indent=2)+'\n')
print(json.dumps({'files':len(changes),'conflicts':conflicts}))
