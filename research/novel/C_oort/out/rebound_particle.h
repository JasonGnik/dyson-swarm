struct reb_simulation;
#define REB_PAD(s)
struct reb_particle {
    double x;                   // Cartesian coordinates
    double y;
    double z;
    double vx;
    double vy;
    double vz;
    double ax;
    double ay;
    double az;
    double m;                   // Mass in code units
    double r;                   // Physical radius in code units
    const char* name;           // Pointer to a NULL terminated string with the particle's name. Memory owned by simulation.
    REB_PAD(4)
    void* ap;                   // This pointer allows REBOUNDx to add additional properties to the particle.
    REB_PAD(4)
    struct reb_simulation* sim; // Pointer to the parent simulation.
    REB_PAD(4)
};
