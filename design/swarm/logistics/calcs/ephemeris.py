"""Generate portable DE440s heliocentric Hermite knots. Supply the JPL kernel path."""
import sys
from pathlib import Path
import hashlib
import numpy as np
from jplephem.spk import SPK

if __name__ == "__main__":
    path=Path(sys.argv[1])
    kernel=SPK.open(str(path))
    jd=np.arange(2463960.5,2487500.5,2.) # 2034 to 2099, TDB
    def state(segment):
        r,v=segment.compute_and_differentiate(jd)
        return np.vstack([r,v/86400]).T
    sun=state(kernel[0,10])
    data={name:state(kernel[0,body])-sun for name,body in [('mercury',1),('venus',2),('earth',3)]}
    data['earth']+=state(kernel[3,399])
    np.savez_compressed(Path(__file__).with_name('de440s_knots.npz'),jd=jd,kernel_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**data)
