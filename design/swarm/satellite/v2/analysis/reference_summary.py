"""Record the current shared-workspace suites independently of collector-specific acceptance."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parents[1];design=BASE.parents[2]
def read(p):return json.loads(p.read_text())
def main():
    engine=read(BASE/'.work/engine/results.json');swarm=read(BASE/'.work/swarm/results.json')
    old=read(design/'swarm/evals/results.json')
    was={(r['subsystem'],r['check']):r['status'] for r in old['checks']}
    data=dict(engine=dict(counts=engine['summary'],failures=[r for r in engine['checks'] if r['status']=='FAIL']),
              swarm=dict(counts=swarm['totals'],execution_errors=swarm['execution_errors'],differences_from_frozen=[r for r in swarm['checks'] if r['status']!=was.get((r['subsystem'],r['check']))]),
              floors='Third ROUND1 gate: engine 87/0/8/18; swarm 178/0/101/19 (PASS/FAIL/WARN/KNOWN_LIMIT).',
              disposition='Shared release gate open. Current engine suite includes checks for missing cap-v5 panel register, integrated analysis and plates. A live logistics source URL replay differs in the swarm suite.')
    (BASE/'out/reference_evals.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
