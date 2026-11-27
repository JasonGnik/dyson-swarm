"""Round 2 release entry point. Pass --frozen to reuse the recorded peer JSON inputs."""
import argparse
from r2_publish import ROOT,OUT,basic,capture,read
from r2_selection import run as select
from r2_field import run as fields
from r2_wireless import run as wireless
from r2_trades import start as trade
from r2_verify import verify
from r2_handoff import generate
def main(frozen=False):
    peers={p.stem:read(p) for p in (ROOT/'notes/peer_inputs').glob('*.json')} if frozen else capture()
    chosen=select(peers)
    if chosen['option'].startswith('Near-Earth'):
        basic(chosen['tech'],1.)
    else:
        raise ValueError('Preferred route changed. Review operating environment and orbit qualification before interface release.')
    basic('Si',.65,'industrial_generator')
    trade(peers);fields();wireless(peers);verify(peers);generate(peers)
    assert all(read(p)['revision']=='r2' for p in OUT.glob('*.json') if not p.stem.startswith('industrial_'))
    return chosen
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frozen',action='store_true')
    main(parser.parse_args().frozen)
