"""Finite-distance irradiance on a spherical receiver (normal to each incident pencil).
The shade clips direct light only. Units are the unobstructed flux at observer radius.
"""
import numpy as np
from transport import geometry,normals,RS,R,AU,FILL

def directional(d,cmd,ring,rad,mer,azi):
    result=[]
    for nr,nt,ne in normals(d,cmd,ir=True):
        center = nr[ring]*rad+nt[ring]*mer
        spread = ne[ring]*azi
        for sign in (-1,1):  # A front face emits inward
            result.append(.5*(np.maximum(0.,sign*(center+spread))+np.maximum(0.,sign*(center-spread))))
    return np.array(result)

def observe(d,cmd,s,lat=0.,distance=1.,nz=512,naz=256):
    n = len(cmd)
    lo,_,_,_,_=geometry(d,n)
    ca,sa=np.cos(np.deg2rad(lat)),np.sin(np.deg2rad(lat))
    phi=(np.arange(naz)+.5)*np.pi/naz
    az_x,az_y=ca*np.cos(phi),-ca*np.sin(phi)
    def cosines(z):
        h=np.sqrt(1-z*z)
        return h*az_x+z*sa,h*sa-z*az_x
    # Finite visible solar surface with normalized Lambertian radiance map.
    z=(-1+(np.arange(nz)+.5)*2/nz)[:,None]
    dot,_=cosines(z)
    q=RS/(AU*distance)
    weight=np.maximum(0.,dot-q)/(1+q*q-2*q*dot)**1.5
    direct=np.sum(s['sol']['lum'][((z+1)*n/2).astype(int)]*weight)/weight.sum()
    z=(lo+(np.arange(nz)+.5)*(1-lo)/nz)[:,None]
    ring=np.minimum(n-1,((z-lo)*n/(1-lo)).astype(int))
    dot,mer=cosines(z)
    radius=R/(AU*distance)
    dist=np.sqrt(1+radius**2-2*radius*dot)
    rad=(dot-radius)/dist
    tangent=mer/dist
    east=az_y/dist
    projected=directional(d,cmd,ring,rad,tangent,east)
    sizes=np.repeat([d.aperture-d.vane,d.vane],2)
    packing=FILL*d.occupancy
    raw=packing*np.einsum('i,ijk->jk',sizes,projected)
    # Homogeneous directional occultation as in the inter-ring exchange kernel.
    visibility=np.minimum(1.,abs(rad)/np.maximum(raw,1e-30))
    dir_z=(sa-radius*z)/dist
    exit_z=z-2*rad*dir_z
    exit_ring=np.clip(((exit_z-lo)*n/(1-lo)).astype(int),0,n-1)
    # Chord at exit has same azimuthal angular momentum, reversed radial cosine.
    h2=np.sqrt(np.maximum(1e-14,1-exit_z**2))
    exit_mer=(dir_z+rad*exit_z)/h2
    exit_east=east*np.sqrt(1-z*z)/h2
    at_exit=directional(d,cmd,exit_ring,-rad,exit_mer,exit_east)
    block=np.minimum(1.,packing*np.einsum('i,ijk->jk',sizes,at_exit)/np.maximum(abs(rad),1e-30))
    visibility*=1-np.where((rad<0)&(exit_z>=lo),block,0.)
    # Photosphere can hide far-side cap IR.
    visibility*=~((rad<0)&((1-rad**2)<(RS/R)**2))
    J=s['ir']['J'].reshape(4,n)
    terms=2*(1-lo)*packing*sizes*np.mean(J[:,ring]*projected*visibility/dist**2,axis=(1,2))
    return dict(latitude_deg=lat,radius_AU=distance,direct_over_bare=direct,
                cap_ir_over_bare=terms.sum(),ir_by_class_face=terms.tolist(),
                block_direct_fraction=(direct+terms.sum()-1)/direct)

