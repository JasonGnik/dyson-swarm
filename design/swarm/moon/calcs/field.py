"""Mutual shadows of vertical, azimuth-tracking rectangles on a flat lunar ridge."""
import math

import numpy as np


def evaluate(pitch=18, step_deg=5, width_samples=16, stagger=False, seed=42):
    # Eight electrical strings of ten towers. Dimensions are metres in local east/north.
    centers = np.array([(side*(22+i*pitch), row) for side in (-1,1) for row in (-58,-30,30,58)
                        for i in range(10)])
    if stagger:
        # Deterministic survey targets within +/-6 m of each row; fixed for reproducibility.
        centers = centers + np.random.default_rng(seed).uniform(-6,6,centers.shape)
    row_routes = [float(np.linalg.norm(row[0]) + np.linalg.norm(np.diff(row,axis=0),axis=1).sum())
                  for row in centers.reshape(8,10,2)]
    corners = centers[:,None,:] - centers[None,:,:]
    width, height = 5, 3
    samples = ((np.arange(width_samples)+0.5)/width_samples-0.5)*width
    all_cases = {}
    for elevation in (0.5,1.5,3.0):
        sunlit = []
        for az in np.radians(np.arange(0,360,step_deg)):
            toward = corners @ np.array([math.sin(az), math.cos(az)])
            cross = corners @ np.array([math.cos(az), -math.sin(az)])
            # All obstacle tops have equal height. At each lateral sample the nearest
            # front panel produces the tallest shadow, so overlapping masks count once.
            masks = (toward[:,:,None]>1e-7) & (abs(cross[:,:,None]-samples)<width/2)
            nearest = np.min(np.where(masks,toward[:,:,None],np.inf),axis=1)
            lit = np.minimum(1, nearest*math.tan(math.radians(elevation))/height)
            sunlit.append(float(lit.mean()))
        all_cases[str(elevation)] = {"azimuth_mean": float(np.mean(sunlit)), "minimum": min(sunlit), "azimuth_samples": sunlit}
    return {"model":"flat ground, all wings vertical; sampled azimuth uniform; panel shadows only",
            "stagger":stagger, "feeder_path_m":row_routes, "tower_centers_m":centers.tolist(), "pitch_m":pitch, "step_deg":step_deg, "strips_per_wing":width_samples,
            "cases_by_elevation_deg":all_cases, "mean_equal_elevation_weights":sum(x["azimuth_mean"] for x in all_cases.values())/3}
