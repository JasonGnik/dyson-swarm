"""Re-use the ARCH scattering kernel read-only. Fixed historic belt occupancy for this comparison."""
from r2_physics import *
from r2_publish import read,put
from scipy.optimize import brentq
def run():
    sys.path.insert(0,str(ROOT.parent/'architecture/calcs'))
    from photon_transport import simulate, CAP
    import element as legacy
    old=read(ROOT.parent/'architecture/round1/architecture.json')['thermal']['radial_layers']
    rad=np.array([x['r_AU'] for x in old]);limits=np.r_[C.R_sun.to('au').m,CAP['radius_AU'],rad]
    lat=math.sin(math.radians(12));tau=.5/2**2*math.log(.94/.82)
    cases={}
    for label,a in [('v1_11_8',.453),('v1_9_10',.5325),('wired_Si',.14),('wired_aged',.17)]:
        n=640000
        _,_,light,other,_=simulate(n,19242,limits,-math.expm1(-tau/lat/8),lat,CAP['active_area_fraction'],
            math.cos(math.radians(CAP['rim_deg'])),.001*math.hypot(CAP['slope_sigma_mrad'],CAP['pointing_sigma_mrad']),a,True,.5,0.)
        out=[]
        for x,l,o in zip(old,light,other):
            # Same projected opacity and different counts for scaled area. Both populations have equal optical depth.
            normal=x['element_equivalents']*10000
            direct=l*C.L_sun.to('W').m/normal; sec=o*C.L_sun.to('W').m/normal
            opts=[]
            for aged in (False,True):
                b=thermo('Si',env(x['r_AU'],direct/(S1/x['r_AU']**2),(sec*.5,sec*.5),(sec*.5,sec*.5),aged),age=8,stowed=7.23)
                opts.append({'aged':aged,'load_W':b['eligible_load_W'],'junction_K':b['junction_K'],'PV_K':b['PV_K'],'endpoint_K':b['endpoint_fin_K']})
            out.append(dict(radius_AU=x['r_AU'],population_weight=x['element_equivalents'],direct_W_m2=direct,secondary_two_face_sum_W_m2=sec,load_tests_on_wired=opts))
        if label.startswith('v1'):
            w=11 if label=='v1_11_8' else 9
            lay=legacy.make_layout(20,10,w)
            for x in out:
                flux=x['direct_W_m2'];sec=x['secondary_two_face_sum_W_m2']
                def output(aged):
                    ret=legacy.operate(lay,x['radius_AU'],solar=flux*x['radius_AU']**2/S1,
                       rad_alpha=(.16 if aged else .105)+sec/flux,eps=.78 if aged else .86,sky_loss=.15 if aged else 0)
                    return ret['P_beamed_W'] if ret['feasible'] else 0.
                x['legacy_aperture_W']=[output(False),output(True)]
        cases[label]=dict(albedo=a,photons=n,layers=out,mean_wired_W=[float(np.average([x['load_tests_on_wired'][i]['load_W'] for x in out],weights=[x['population_weight'] for x in out])) for i in (0,1)],
            minimum_wired_W=[min(x['load_tests_on_wired'][i]['load_W'] for x in out) for i in (0,1)])
        if label.startswith('v1'):
            cases[label]['own_legacy_aperture_weighted_mean_W']=[float(np.average([x['legacy_aperture_W'][i] for x in out],weights=[x['population_weight'] for x in out])) for i in (0,1)]
            cases[label]['own_legacy_aperture_min_W']=[min(x['legacy_aperture_W'][i] for x in out) for i in (0,1)]
    put('belt_fields',dict(method='ARCH legacy MC, matched shell opacity, thermalized mixed secondary split equally between faces; all hardware fixed. Conditional fields, directional sky and fragment stability remain unresolved.',cases=cases))
if __name__=='__main__':run()
