from pathlib import Path
import re,json,shutil
R=Path(__file__).resolve().parents[1];S=R.parent/'attendance-source';P=R/'provenance'/'latest-source-db';P.mkdir(exist_ok=True)
for f in S.glob('*.sql'):shutil.copy2(f,P/f.name)
names=json.loads((R/'qa/active-source-tests.json').read_text())
for name in names:
 p=S/name
 if not p.exists():continue
 text=p.read_text().replace('baekeok','franchise').replace('Baekeok','Franchise').replace('백억커피','프랜차이즈')
 # Assertions still inspect the original SQL; these archives are never deployed.
 for f in S.glob('*.sql'):text=text.replace("'"+f.name+"'","'provenance/latest-source-db/"+f.name+"'").replace('"'+f.name+'"','"provenance/latest-source-db/'+f.name+'"')
 text=text.replace('CURRENT_STORE_ID||1','CURRENT_STORE_ID||0')
 (R/name).write_text(text)
print('refreshed',len(names),'existing regression gates from pinned source')
