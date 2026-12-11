"""Resume unattempted images with serial requests and bounded outage backoff."""
from pathlib import Path
import json
import subprocess
import sys
import time
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parent
events=ROOT/'execution_events.json'
history=json.loads(events.read_text()) if events.exists() else []
history.append({'event':'Return to serial requests after two concurrent batches each hit a Gemini 503. All results/failures retained; no model, prompt, label or scoring changes.',
                'at':datetime.now(timezone.utc).isoformat(),'workers':1})
events.write_text(json.dumps(history,indent=2))
outage_streak=0
while True:
    before=list((ROOT/'responses').glob('*.json'))
    subprocess.run([sys.executable,'-u',str(ROOT/'evaluate_app.py'),'run','--workers','1'],check=True)
    result=json.loads((ROOT/'results.json').read_text())
    if result['complete']:
        subprocess.run([sys.executable,str(ROOT/'plot_app_results.py')],check=True)
        print('All 378 app-output comparisons complete; final plots generated.',flush=True)
        break
    after=list((ROOT/'responses').glob('*.json'))
    old={p.name for p in before}
    added=[json.loads(p.read_text(encoding='utf8')) for p in after if p.name not in old]
    successes=sum(r['status']=='ok' for r in added)
    outage_streak=outage_streak+1 if successes<3 else 0
    history=json.loads(events.read_text())
    history.append({'event':'Outage-limited serial batch','at':datetime.now(timezone.utc).isoformat(),
                    'new_records':len(added),'new_valid_outputs':successes,'pending':result['pending'],'consecutive_low_progress_outages':outage_streak})
    events.write_text(json.dumps(history,indent=2))
    if outage_streak>=3:
        print('Repeated provider outages: stopped after three low-progress serial batches. Remaining data are pending; no final accuracy claim or plots.',flush=True)
        break
    print('Waiting 45 seconds after provider outage before resuming unattempted images.',flush=True)
    time.sleep(45)
