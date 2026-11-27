"""Regenerate the current logistics release."""
import os
import sys
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
from round2 import run,finish
if __name__=='__main__':
    b=finish(*run())
    from render_tables import write
    write(b)
    print(b['generation'],b['campaign_launches'],b['checks'])
