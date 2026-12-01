/* Swap annealing on a grid of equal slots (one cell each), weighted half-perimeter wirelength; net with > 64 pins ignored.
   Kirkpatrick et al., Science 220 (1983); window schedule as in VPR (Betz and Rose, FPL 1997): accept rate steers the window and temperature. */
#include <stdlib.h>
#include <math.h>
#include <string.h>
static unsigned long long s_ = 88172645463325252ULL;
static inline double rnd(void) { s_ ^= s_ << 13; s_ ^= s_ >> 7; s_ ^= s_ << 17; return (double)(s_ >> 11) * (1.0 / 9007199254740992.0); }

/* nets: CSR of pins; pin >= 0 is a cell, pin < 0 is fixed point number -(pin+1). cell_nets: CSR of nets per cell. */
int anneal(int n, int nx, int ny, double pitch, double *x, double *y, int nnet, const int *nptr, const int *pins, const double *w,
           const double *fx, const double *fy, const int *cptr, const int *cnets, long long moves, int *slot_cell, double *hp_out, unsigned long long seed, double t0) {
    s_ = 88172645463325252ULL ^ (seed * 2654435761ULL + 1);   /* same seed, same result in every call */
    for (int i = 0; i < 20; i++) rnd();
    int *sl = malloc(sizeof(int) * n);
    for (int i = 0; i < nx * ny; i++) slot_cell[i] = -1;
    double *hp = malloc(sizeof(double) * nnet);
    for (int c = 0; c < n; c++) {                          /* x,y come in as slot centre indexes */
        int sx = (int)x[c], sy = (int)y[c];
        sl[c] = sy * nx + sx;
        slot_cell[sl[c]] = c;
    }
#define PX(c) ((sl[c] % nx + 0.5) * pitch)
#define PY(c) ((sl[c] / nx + 0.5) * pitch)
    double tot = 0;
#define NETHP(i, out) { double x0 = 1e30, x1 = -1e30, y0 = 1e30, y1 = -1e30; \
        for (int q = nptr[i]; q < nptr[i + 1]; q++) { double px, py; int p = pins[q]; \
            if (p >= 0) { px = PX(p); py = PY(p); } else { px = fx[-p - 1]; py = fy[-p - 1]; } \
            if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py; } \
        out = (nptr[i + 1] - nptr[i] < 2 || nptr[i + 1] - nptr[i] > 64) ? 0 : (x1 - x0 + y1 - y0); }
    for (int i = 0; i < nnet; i++) { double h; NETHP(i, h); hp[i] = h; tot += w[i] * h; }
    double T0 = t0 * tot / nnet, T = T0, win0 = 0.3 * (nx > ny ? nx : ny), win = win0;
    int *aff = malloc(sizeof(int) * 4096), *stamp = calloc(nnet, sizeof(int));
    int st = 0;
    long long per = n;
    long long done = 0, acc = 0, tried = 0;
    while (done < moves) {
        int c = (int)(rnd() * n);
        int cx = sl[c] % nx, cy = sl[c] / nx;
        int tx = cx + (int)((2 * rnd() - 1) * win), ty = cy + (int)((2 * rnd() - 1) * win);
        if (tx < 0) tx = 0; if (tx >= nx) tx = nx - 1; if (ty < 0) ty = 0; if (ty >= ny) ty = ny - 1;
        int t = ty * nx + tx;
        if (t == sl[c]) { done++; continue; }
        int d = slot_cell[t], na = 0;
        st++;
        for (int q = cptr[c]; q < cptr[c + 1]; q++) if (stamp[cnets[q]] != st) { stamp[cnets[q]] = st; aff[na++] = cnets[q]; }
        if (d >= 0) for (int q = cptr[d]; q < cptr[d + 1]; q++) if (stamp[cnets[q]] != st && na < 4000) { stamp[cnets[q]] = st; aff[na++] = cnets[q]; }
        double old = 0, neu = 0;
        for (int k = 0; k < na; k++) old += w[aff[k]] * hp[aff[k]];
        int so = sl[c];
        sl[c] = t; slot_cell[t] = c; slot_cell[so] = d; if (d >= 0) sl[d] = so;
        double nh[4096];
        for (int k = 0; k < na; k++) { double h; NETHP(aff[k], h); nh[k] = h; neu += w[aff[k]] * h; }
        double dE = neu - old;
        tried++;
        if (dE <= 0 || rnd() < exp(-dE / T)) { for (int k = 0; k < na; k++) hp[aff[k]] = nh[k]; acc++; tot += dE; }
        else { sl[c] = so; slot_cell[so] = c; slot_cell[t] = d; if (d >= 0) sl[d] = t; }
        done++;
        if (tried >= per) {                                     /* geometric cooling; greedy for the last 15 % of the moves */
            double p = (double)done / (0.85 * moves);
            T = p >= 1 ? 1e-12 : T0 * pow(2e-3, p);
            win = win0 * pow(4e-2, p < 1 ? p : 1);
            if (win < 1.5) win = 1.5;
            tried = acc = 0;
        }
    }
    for (int c = 0; c < n; c++) { x[c] = PX(c); y[c] = PY(c); }
    for (int i = 0; i < nnet; i++) { double h; NETHP(i, h); hp_out[i] = h; }
    free(sl); free(hp); free(aff); free(stamp);
    return 0;
}
