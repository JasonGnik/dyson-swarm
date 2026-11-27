// Independent massless particles: WHFast Kepler drift with external half kicks.
#include <math.h>
#include <stddef.h>
#include "rebound_particle.h"

extern void reb_integrator_whfast_kepler_solver(
    struct reb_particle*, double, double, const struct reb_simulation*);

static double radius(struct reb_particle p) {
    return sqrt(p.x*p.x + p.y*p.y + p.z*p.z);
}

static double rv(struct reb_particle p) {
    return p.x*p.vx + p.y*p.vy + p.z*p.vz;
}

static double energy(struct reb_particle p, double mu) {
    return 0.5*(p.vx*p.vx + p.vy*p.vy + p.vz*p.vz) - mu/radius(p);
}

static void kick(struct reb_particle *p, const double *force, const double *pole,
                 double tide, double h, double sign) {
    double z = p->x*pole[0] + p->y*pole[1] + p->z*pole[2];
    p->vx += h*(sign*force[0] - tide*z*pole[0]);
    p->vy += h*(sign*force[1] - tide*z*pole[1]);
    p->vz += h*(sign*force[2] - tide*z*pole[2]);
}

void ensemble(int n, const double *initial, double *result, double mu,
              double h, int steps, int burn, int reverse, int ramp,
              const double *force, const double *pole, double tide,
              double escape_radius) {
    #pragma omp parallel for schedule(static)
    for (int i=0; i<n; ++i) {
        const double *x = initial + 6*i;
        double *out = result + 13*i;
        struct reb_particle p = {.x=x[0], .y=x[1], .z=x[2],
                                 .vx=x[3], .vy=x[4], .vz=x[5]};
        for (int k=0; k<steps; ++k) {
            double elapsed = k*h;
            double sign = k >= burn ? 0 : (reverse && k >= burn/2 ? -1 : 1);
            if (ramp && k < burn) {
                double f = fmin(1., fmin(k+.5, burn-k-.5)/ramp);
                sign *= 0.5*(1.-cos(M_PI*f));
            }
            kick(&p, force, pole, tide, h/2, sign);
            struct reb_particle before = p;
            double inbound = rv(p);
            reb_integrator_whfast_kepler_solver(&p, mu, h, NULL);
            if (inbound < 0 && rv(p) >= 0 && out[2] < 0) {
                // On this exact Kepler arc, q=h_ang^2 / [mu(1+e)].
                double hx=p.y*p.vz-p.z*p.vy, hy=p.z*p.vx-p.x*p.vz;
                double hz=p.x*p.vy-p.y*p.vx;
                double h2=hx*hx+hy*hy+hz*hz;
                double e=sqrt(fmax(0.,1.+2.*energy(p,mu)*h2/(mu*mu)));
                double q=h2/(mu*(1.+e));
                if (q < 15) {
                    double lo=0, hi=h;
                    for (int j=0; j<18; ++j) {
                        double mid=(lo+hi)/2;
                        struct reb_particle probe=before;
                        reb_integrator_whfast_kepler_solver(&probe,mu,mid,NULL);
                        if (rv(probe)<0) lo=mid;
                        else hi=mid;
                    }
                    double t=elapsed+(lo+hi)/2;
                    if (out[0]<0) {out[0]=t; out[3]=q;}
                    if (q<5 && out[1]<0) {out[1]=t; out[4]=q;}
                    if (q<1) {out[2]=t; out[5]=q;}
                }
            }
            kick(&p, force, pole, tide, h/2, sign);
            if (k+1==burn) {
                out[6]=energy(p,mu);
                out[7]=(radius(p)>escape_radius && rv(p)>0);
            }
        }
        out[8]=energy(p,mu);
        out[9]=radius(p);
        out[10]=rv(p);
        out[11]=p.x*force[0]+p.y*force[1]+p.z*force[2];
        out[12]=p.vx*force[0]+p.vy*force[1]+p.vz*force[2];
    }
}

// Trace a sampled perihelion back to the initial cloud. Velocity is reversed
// on entry, so the Kepler drift and kicks still use positive time steps.
void backward(int n, const double *initial, const double *times, double *result,
              double mu, double h, double burn, const double *force,
              const double *pole, double tide) {
    #pragma omp parallel for schedule(static)
    for (int i=0; i<n; ++i) {
        const double *x = initial + 6*i;
        double *out = result + 3*i;
        struct reb_particle p = {.x=x[0], .y=x[1], .z=x[2],
                                 .vx=-x[3], .vy=-x[4], .vz=-x[5]};
        double time = times[i];
        out[2] = INFINITY;
        while (time>0) {
            double sign = time>burn ? 0 : 1;
            double dt = fmin(h, time-(sign ? 0 : burn));
            kick(&p,force,pole,tide,dt/2,sign);
            double inbound = rv(p);
            reb_integrator_whfast_kepler_solver(&p,mu,dt,NULL);
            // The starting point is a turning point and must be excluded.
            if (time<times[i] && inbound<0 && rv(p)>=0) {
                double hx=p.y*p.vz-p.z*p.vy, hy=p.z*p.vx-p.x*p.vz;
                double hz=p.x*p.vy-p.y*p.vx;
                double h2=hx*hx+hy*hy+hz*hz;
                double e=sqrt(fmax(0.,1.+2.*energy(p,mu)*h2/(mu*mu)));
                out[2]=fmin(out[2],h2/(mu*(1.+e)));
                if (out[2]<1) break;  // No target can be a first passage.
            }
            kick(&p,force,pole,tide,dt/2,sign);
            time-=dt;
            // A backwards orbit that gets very tightly bound cannot enter
            // the sampled reservoir at these weak forcing amplitudes.
            if (energy(p,mu)<-mu/(2*2000.)) break;
        }
        out[0] = time>0 ? 0 : -mu/(2*energy(p,mu));
        double hx=p.y*p.vz-p.z*p.vy, hy=p.z*p.vx-p.x*p.vz;
        double hz=p.x*p.vy-p.y*p.vx;
        double h2=hx*hx+hy*hy+hz*hz;
        double e=sqrt(fmax(0.,1.+2.*energy(p,mu)*h2/(mu*mu)));
        out[1]=h2/(mu*(1.+e));
    }
}
