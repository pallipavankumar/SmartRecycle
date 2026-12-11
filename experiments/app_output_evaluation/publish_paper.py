"""Audit and publish the new actual-app evaluation paper and editable source."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import zipfile
import pymupdf

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
PAPER=PROJECT/'output/latex/SmartRecycle_IEEE_App_Evaluation'
source=(PAPER/'main.tex').read_text(encoding='utf8')
base=(PROJECT/'output/latex/SmartRecycle_IEEE_Updated/main.tex').read_text(encoding='utf8')
entries=lambda s:dict(re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',s,re.S))
old,new=entries(base),entries(source)
assert len(old)==45 and len(new)==46 and all(new[k].strip()==v.strip() for k,v in old.items())
figures=len(re.findall(r'\\begin\{figure\}',source));tables=len(re.findall(r'\\begin\{table\}',source))
assert figures==9 and tables==7
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}',source):
    assert source.index(r'\ref{'+label+'}')<source.index(r'\label{'+label+'}'),label
log=(PAPER/'main.log').read_text(encoding='utf8',errors='replace')
assert not re.search(r'Overfull|LaTeX Warning:.*undefined|Undefined control sequence',log)
metrics=json.loads((PAPER/'metrics.json').read_text())
audit=json.loads((ROOT/'evidence_audit.json').read_text())
assert audit['app_files_verified_unchanged']==94 and audit['metrics_recomputed']
assert metrics['scorable_correct']==314 and metrics['scorable_attempted']==357
assert abs(metrics['all_request_macro_f1']-.9300248949099914)<1e-12
doc=pymupdf.open(PAPER/'main.pdf')
pages=len(doc);assert pages==12
text='\n'.join(p.get_text() for p in doc)
assert '\ufffd' not in text and '??' not in text
for n in range(1,10):assert f'Fig. {n}.' in text
for val in ['87.96','90.49','0.930','357','378']:assert val in text
font_ids={f[0] for p in doc for f in p.get_fonts()}
assert all(len(doc.extract_font(x)[3])>0 for x in font_ids)
doc.close()
out=PROJECT/'output/pdf/SmartRecycle_AR_IEEE_App_Evaluation.pdf'
shutil.copy2(PAPER/'main.pdf',out)
zip_path=PROJECT/'output/research/SmartRecycle_IEEE_App_Evaluation_Source.zip'
files=[PAPER/'main.tex',PAPER/'README.md',PAPER/'metrics.json',*sorted((PAPER/'images').glob('*'))]
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
    for path in files:z.write(path,Path('paper')/path.relative_to(PAPER))
    z.write(ROOT/'evidence_audit.json','paper/evidence_audit.json')
    z.write(ROOT/'protocol.json','paper/app_evaluation_protocol.json')
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
report={'pages':pages,'figures':figures,'tables':tables,'references':46,'original_reference_entries_preserved':45,
    'all_figures_and_tables_cited_in_running_text':True,'pdf_fonts_embedded':True,
    'no_overfull_boxes_or_undefined_references':True,'app_files_verified_unchanged':94,
    'deliverables':{str(p.relative_to(PROJECT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
                    for p in [out,zip_path]}}
(PROJECT/'output/research/SmartRecycle_App_Paper_Audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
