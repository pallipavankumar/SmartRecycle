"""Verify and publish the generalized IEEE manuscript and editable source."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import zipfile
import pymupdf

ROOT=Path(__file__).resolve().parent;PROJECT=ROOT.parents[1]
PAPER=PROJECT/'output/latex/SmartRecycle_IEEE_Submission_Final'
source=(PAPER/'main.tex').read_text(encoding='utf8')
base=(PROJECT/'output/latex/SmartRecycle_IEEE_App_Evaluation/main.tex').read_text(encoding='utf8')
entries=lambda s:dict(re.findall(r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',s,re.S))
assert entries(source)==entries(base) and len(entries(source))==46
assert not re.search(r'\bCMF\b|\bBuds\b|charging case|lens\\_unit|fig:cmf',source,re.I)
assert source.count(r'\begin{figure}')==8 and source.count(r'\begin{table}')==8
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}',source):
    assert source.index(r'\ref{'+label+'}')<source.index(r'\label{'+label+'}'),label
log=(PAPER/'main.log').read_text(encoding='utf8',errors='replace')
assert not re.search(r'Overfull|LaTeX Warning:.*undefined|Undefined control sequence',log)
metrics=json.loads((PAPER/'metrics.json').read_text());assert metrics['scorable_correct']==314 and metrics['scorable_attempted']==357
snapshot=json.loads((PROJECT/'experiments/waste_recognition/app_snapshot.json').read_text())
assert len(snapshot)==94 and all(hashlib.sha256((PROJECT/p).read_bytes()).hexdigest()==h for p,h in snapshot.items())
doc=pymupdf.open(PAPER/'main.pdf');assert len(doc)==12
text='\n'.join(p.get_text() for p in doc)
assert not re.search(r'\bCMF\b|\bBuds\b|charging case',text,re.I)
assert '\ufffd' not in text and '??' not in text
for v in ['87.96','90.49','0.930','91.98','1764','379','378']:assert v in text,v
for n in range(1,9):assert f'Fig. {n}.' in text
for p in doc:assert abs(p.rect.width-595.276)<1 and abs(p.rect.height-841.89)<1
font_ids={f[0] for p in doc for f in p.get_fonts()};assert all(doc.extract_font(x)[3] for x in font_ids)
doc.close()
final=PROJECT/'output/pdf/SmartRecycle_AR_IEEE_Submission_Final.pdf';shutil.copy2(PAPER/'main.pdf',final)
names=set(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',source))|set(re.findall(r'\\screenpanel\{([^}]+)\}',source))
images=[PAPER/'images'/name for name in sorted(names) if name!='#1']
assert all(p.is_file() and 'cmf' not in p.name.lower() for p in images)
archive=PROJECT/'output/research/SmartRecycle_IEEE_Submission_Final_Source.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in [PAPER/'main.tex',PAPER/'README.md',PAPER/'metrics.json',*images]:z.write(p,Path('paper')/p.relative_to(PAPER))
    z.write(ROOT/'protocol.json','paper/app_evaluation_protocol.json')
    z.write(ROOT/'evidence_audit.json','paper/evaluation_evidence_audit.json')
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
audit={'pages':12,'format':'IEEE conference double-column, A4','figures':8,'tables':8,'references':46,
    'original_literature_survey_records_preserved':45,'product_specific_case_study_removed':True,
    'figures_tables_cited_before_labels':True,'undefined_references':False,'overfull_boxes':False,
    'all_fonts_embedded':True,'app_files_verified_unchanged':94,
    'deliverables':{str(p.relative_to(PROJECT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [final,archive]}}
(PROJECT/'output/research/SmartRecycle_IEEE_Submission_Final_Audit.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(audit,indent=2))
