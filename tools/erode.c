// Landscape erosion for bake_land.py. gcc -O3 -march=native -ffast-math -shared -fPIC erode.c -o erode.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float z; int i; } H; static H *hp; static int hn;
static void push(float z, int i) { int k = hn++; while (k) { int p = (k - 1) >> 1; if (hp[p].z <= z) break; hp[k] = hp[p]; k = p; } hp[k].z = z; hp[k].i = i; }
static H pop() { H r = hp[0], l = hp[--hn]; int k = 0; for (;;) { int c = 2 * k + 1; if (c >= hn) break; if (c + 1 < hn && hp[c + 1].z < hp[c].z) c++; if (hp[c].z >= l.z) break; hp[k] = hp[c]; k = c; } hp[k] = l; return r; }
static const int DX[8] = {1,-1,0,0,1,1,-1,-1}, DY[8] = {0,0,1,-1,1,-1,1,-1};
// stream power incision along flood-filled drainage, then slope failure above the talus angle. fix: 1 keeps the cell (road, sea). A returns drained area in cells
void spl(float *z, const float *U, const unsigned char *fix, const float *tal, float *A, int n, float dx, int its, float K, float m) {
  int N = n * n; int *rc = malloc(4L * N), *ord = malloc(4L * N); unsigned char *cl = malloc(N); hp = malloc(sizeof(H) * (long)N); float *f = malloc(4L * N);
  for (int t = 0; t < its; t++) {
    for (int i = 0; i < N; i++) if (!fix[i]) z[i] += U[i];
    memset(cl, 0, N); hn = 0; int c = 0; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { int i = y * n + x; if (fix[i] || !x || !y || x == n - 1 || y == n - 1) { cl[i] = 1; f[i] = z[i]; rc[i] = i; push(z[i], i); } }
    while (hn) { H h = pop(); int i = h.i, x = i % n, y = i / n; ord[c++] = i; for (int k = 0; k < 8; k++) { int a = x + DX[k], b = y + DY[k]; if (a < 0 || b < 0 || a >= n || b >= n) continue; int j = b * n + a; if (cl[j]) continue; cl[j] = 1; rc[j] = i; f[j] = z[j] > h.z ? z[j] : h.z + 1e-3f; push(f[j], j); } }
    for (int y = 1; y < n - 1; y++) for (int x = 1; x < n - 1; x++) { int i = y * n + x; if (rc[i] == i) continue; float bs = 0; for (int k = 0; k < 8; k++) { int j = i + DY[k] * n + DX[k]; float s = (f[i] - f[j]) * (k < 4 ? 1.f : .7071f); if (s > bs) { bs = s; rc[i] = j; } } }
    for (int i = 0; i < N; i++) A[i] = 1; for (int k = c - 1; k >= 0; k--) { int i = ord[k]; if (rc[i] != i) A[rc[i]] += A[i]; }
    for (int k = 0; k < c; k++) { int i = ord[k], r = rc[i]; if (r == i || fix[i]) continue; float d = (abs(i % n - r % n) + abs(i / n - r / n) == 2 ? 1.4142f : 1.f) * dx, F = K * powf(A[i] * dx * dx, m) / d; float v = (z[i] + F * z[r]) / (1 + F); if (z[i] > z[r]) z[i] = v; float mx = z[r] + tal[i] * d; if (z[i] > mx) z[i] += (mx - z[i]) * .5f; }
  }
  free(rc); free(ord); free(cl); free(hp); free(f);
}
// water droplets: fine gullies and fans. w: 0..1 how much a cell may change. S collects sediment left behind
void rain(float *z, const float *w, float *S, int n, int drops, int life, unsigned seed, float cell) {
  for (int d = 0; d < drops; d++) { seed = seed * 1664525u + 1013904223u; float x = (seed >> 8) / 16777216.f * (n - 3) + 1; seed = seed * 1664525u + 1013904223u; float y = (seed >> 8) / 16777216.f * (n - 3) + 1, vx = 0, vy = 0, v = 1, q = 1, s = 0;
    for (int l = 0; l < life; l++) { int i = x, j = y; float a = x - i, b = y - j; int o = j * n + i; float h0 = z[o], h1 = z[o + 1], h2 = z[o + n], h3 = z[o + n + 1]; float gx = (h1 - h0) * (1 - b) + (h3 - h2) * b, gy = (h2 - h0) * (1 - a) + (h3 - h1) * a, h = h0 * (1 - a) * (1 - b) + h1 * a * (1 - b) + h2 * (1 - a) * b + h3 * a * b;
      vx = vx * .1f - gx * .9f; vy = vy * .1f - gy * .9f; float L = sqrtf(vx * vx + vy * vy); if (L < 1e-5f) break; vx /= L; vy /= L; x += vx; y += vy; if (x < 1 || y < 1 || x > n - 3 || y > n - 3) break; int i2 = x, j2 = y; float a2 = x - i2, b2 = y - j2; int o2 = j2 * n + i2; float hn2 = z[o2] * (1 - a2) * (1 - b2) + z[o2 + 1] * a2 * (1 - b2) + z[o2 + n] * (1 - a2) * b2 + z[o2 + n + 1] * a2 * b2, dh = hn2 - h;
      float cap = fmaxf(-dh / cell, .008f) * v * q * cell * 1.4f, e; if (s > cap || dh > 0) { e = dh > 0 ? fminf(dh, s) : (s - cap) * .12f; s -= e; } else { e = -fminf((cap - s) * .28f, -dh); s -= e; }
      float W[4] = {(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b}; int O[4] = {o, o + 1, o + n, o + n + 1}; for (int k = 0; k < 4; k++) { z[O[k]] += e * W[k] * w[O[k]]; if (e > 0) S[O[k]] += e * W[k] * w[O[k]]; }
      v = sqrtf(fmaxf(.05f, v * v - dh / cell * 1.6f)); if (v > 4) v = 4; q *= .985f; } }
}
