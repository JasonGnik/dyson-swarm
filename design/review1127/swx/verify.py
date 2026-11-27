"""Read-only cross-study acceptance checks. Run the seven studies first."""
import hashlib
import json
import math
import re
from pathlib import Path

from common import HERE, SWARM


def main():
    studies={}
    pins={}
    for name in ['collector','redesign','steering','fleet','energy','industry','bom']:
        result=json.loads((HERE/f'{name}.json').read_text())
        for relative,digest in result['input_sha256'].items():
            if relative in pins:assert pins[relative]==digest,relative
            pins[relative]=digest
        studies[name]=result
    for relative,expected in pins.items():
        actual=hashlib.sha256((SWARM/relative).read_bytes()).hexdigest()
        assert expected==actual, f'Inputs changed after run: {relative}'
    flight=studies['steering']
    for article,model in [('standard','current'),('localized','localized')]:
        available=studies['collector']['flight'][article]['dv_m_s']
        assert flight[model]['worn']['budget_m_s']<available<flight[model]['aged_wings_nominal_vanes']['budget_m_s']
        assert flight[model]['aged_wings_retuned_new_slot']['budget_m_s']<available
    for era in ['current','legacy']:
        dense=studies['fleet'][era]
        combined_se=math.hypot(dense['sampling_se'],dense['owner_SE'])
        assert abs(dense['first_light']-dense['owner_first_light'])<3*combined_se
    areas=studies['collector']
    assert areas['tiles_for_100kW']['False']<areas['area_planform_for_310K_m2']<156
    trial=studies['redesign']
    assert trial['cases']['nine_endpoint_modules_aged_full_burn_pre_exchange']['rail_W']<97000
    assert trial['unqualified_18p5pct_test']['rail_W']>=99999
    assert studies['energy']['laser']['max_EROI']<1
    region=studies['industry']['growth']['regional']
    assert region['studied_port']['peak_year']==2410 and abs(region['studied_port']['peak_live']/1e6-26.416)<.001
    assert studies['bom']['rows']=={'weighed line':9786,'unpriced hardware':26,'zero procurement':5}
    report=HERE.parent/'SWX.md'
    body=report.read_text()
    assert re.findall(r'^## (.+)',body,re.M)==['CONFIRMED','CHANGED','ERRORS FOUND','OPEN','SOURCES']
    for url in re.findall(r'\]\(([^)]+)\)',body):
        if not url.startswith('https://'):assert (report.parent/url).exists(),url
    print(f'Seven studies passed cross-checks. Verified {len(pins)} distinct input hashes and all report file links.')

if __name__=='__main__':main()
