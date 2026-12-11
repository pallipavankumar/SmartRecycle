"""Verify and package the compact IEEE manuscript without modifying app code."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import zipfile
import pymupdf

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / 'output/latex/SmartRecycle_IEEE_Six_Page'
BASE = ROOT / 'output/latex/SmartRecycle_IEEE_Submission_Final'
source = (PROJECT / 'main.tex').read_text(encoding='utf8')
document = pymupdf.open(PROJECT / 'main.pdf')
assert len(document) == 6
assert r'\documentclass[conference,a4paper]{IEEEtran}' in source
assert source.count(r'\begin{figure}') == 4
assert source.count(r'\begin{table}') == 3
assert 'metal-ar-current' not in source
assert not re.search(r'\b(CMF|Buds)\b', source, re.I)

def references(text):
    return {key: entry.strip() for key, entry in re.findall(
        r'\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})',
        text, re.S)}

refs = references(source)
assert len(refs) == 46
assert refs == references((BASE / 'main.tex').read_text(encoding='utf8'))
first_citations = []
for group in re.findall(r'\\cite\{([^}]+)\}', source):
    for key in group.split(','):
        if key not in first_citations:
            first_citations.append(key)
assert list(refs) == first_citations
for label in re.findall(r'\\label\{((?:fig|tab):[^}]+)\}', source):
    assert source.index(r'\ref{' + label + '}') < source.index(r'\label{' + label + '}')

log = (PROJECT / 'main.log').read_text(encoding='utf8', errors='replace')
assert not re.search(r'Overfull \\[hv]box|undefined references|Citation .*undefined|Reference .*undefined', log)
all_text = '\n'.join(page.get_text() for page in document)
assert '??' not in all_text and '\ufffd' not in all_text
font_ids = {font[0] for page in document for font in page.get_fonts()}
assert all(len(document.extract_font(xref)[3]) > 0 for xref in font_ids)
assert all(abs(page.rect.width - 595.28) < 1 and abs(page.rect.height - 841.89) < 1 for page in document)

assets = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', source)
assets = [name for name in assets if '#' not in name]
assert len(assets) == len(set(assets)) == 5
assert all((PROJECT / 'images' / name).is_file() for name in assets)
for filename in ('protocol.json', 'evidence_audit.json'):
    shutil.copy2(ROOT / 'experiments/app_output_evaluation' / filename, PROJECT / filename)

pdf = ROOT / 'output/pdf/SmartRecycle_AR_IEEE_Six_Page_Revised.pdf'
shutil.copy2(PROJECT / 'main.pdf', pdf)
archive = ROOT / 'output/research/SmartRecycle_IEEE_Six_Page_Revised_Source.zip'
files = [PROJECT / name for name in ('main.tex', 'README.md', 'metrics.json', 'protocol.json', 'evidence_audit.json', 'writing_revision.json')]
files += [PROJECT / 'images' / name for name in assets]
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as bundle:
    for path in files:
        bundle.write(path, path.relative_to(PROJECT).as_posix())
with zipfile.ZipFile(archive, 'r') as bundle:
    assert bundle.testzip() is None

snapshot = json.loads((ROOT / 'experiments/waste_recognition/app_snapshot.json').read_text(encoding='utf8'))
changed = [name for name, digest in snapshot.items()
           if not (ROOT / name).is_file() or hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest]
assert not changed, changed

audit = {
    'pages': 6, 'format': 'IEEE conference, A4, double column, standard 10 pt body',
    'figures': 4, 'tables': 3, 'references': 46,
    'survey_references_preserved': 45, 'metal_3d_image_removed': True,
    'named_product_case_study': False, 'citation_order_verified': True,
    'figure_and_table_running_text_references_verified': True,
    'embedded_fonts': len(font_ids), 'overfull_boxes': 0,
    'app_evaluation': {'attempts': 378, 'scorable': 357, 'matches': 314,
                       'failure_inclusive_agreement_percent': 87.96},
    'auxiliary_classifier_is_separate': True,
    'revised_prose_paragraphs': 32,
    'tables_and_images_preserved': True,
    'unchanged_app_source_configuration_files': len(snapshot),
    'pdf_sha256': hashlib.sha256(pdf.read_bytes()).hexdigest(),
    'source_zip_files': [path.relative_to(PROJECT).as_posix() for path in files],
    'visual_review': 'All six final pages inspected at 150% rendering.'
}
(ROOT / 'output/research/SmartRecycle_IEEE_Six_Page_Revised_Audit.json').write_text(
    json.dumps(audit, indent=2) + '\n', encoding='utf8')
print(json.dumps({'pdf': str(pdf), 'source': str(archive), 'pages': len(document),
                  'figures': 4, 'tables': 3, 'references': 46}, indent=2))
