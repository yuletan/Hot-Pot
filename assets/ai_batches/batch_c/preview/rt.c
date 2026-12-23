/* Tiny CPU ray tracer for preview sheets: ortho camera, soft key shadow, AO, studio env, wire overlay. */
#include <math.h>
#include <stdlib.h>
#include <stdint.h>

typedef struct { float x, y, z; } V;
static inline V v(float x, float y, float z) { V r = {x, y, z}; return r; }
static inline V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V sub(V a, V b) { return v(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V mul(V a, float s) { return v(a.x * s, a.y * s, a.z * s); }
static inline V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return v(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline V norm(V a) { float l = sqrtf(dot(a, a)) + 1e-12f; return mul(a, 1 / l); }
static inline V mixv(V a, V b, float t) { return add(mul(a, 1 - t), mul(b, t)); }

typedef struct { float lo[3], hi[3]; int left, start, count; } Node;
static const float *T;
static Node *nodes;
static int *order, nnodes;
static float *cent;
static int sort_axis;

static int cmp(const void *a, const void *b) {
    float x = cent[*(const int *)a * 3 + sort_axis], y = cent[*(const int *)b * 3 + sort_axis];
    return (x > y) - (x < y);
}

static void build(int ni, int start, int count) {
    Node *n = &nodes[ni];
    for (int k = 0; k < 3; k++) { n->lo[k] = 1e30f; n->hi[k] = -1e30f; }
    float clo[3] = {1e30f, 1e30f, 1e30f}, chi[3] = {-1e30f, -1e30f, -1e30f};
    for (int i = start; i < start + count; i++) {
        const float *t = T + order[i] * 9;
        for (int j = 0; j < 9; j++) {
            int k = j % 3;
            if (t[j] < n->lo[k]) n->lo[k] = t[j];
            if (t[j] > n->hi[k]) n->hi[k] = t[j];
        }
        for (int k = 0; k < 3; k++) {
            float c = cent[order[i] * 3 + k];
            if (c < clo[k]) clo[k] = c;
            if (c > chi[k]) chi[k] = c;
        }
    }
    n->start = start; n->count = count; n->left = -1;
    if (count <= 4) return;
    sort_axis = 0;
    if (chi[1] - clo[1] > chi[sort_axis] - clo[sort_axis]) sort_axis = 1;
    if (chi[2] - clo[2] > chi[sort_axis] - clo[sort_axis]) sort_axis = 2;
    qsort(order + start, count, sizeof(int), cmp);
    int left = nnodes;
    nnodes += 2;
    n->left = left;
    build(left, start, count / 2);
    build(left + 1, start + count / 2, count - count / 2);
}

static int trace(V o, V d, float tmax, int any, float *th, float *uh, float *vh) {
    int stack[96], sp = 0, hit = -1;
    float inv[3] = {1 / (fabsf(d.x) < 1e-9f ? 1e-9f : d.x), 1 / (fabsf(d.y) < 1e-9f ? 1e-9f : d.y),
                    1 / (fabsf(d.z) < 1e-9f ? 1e-9f : d.z)};
    float org[3] = {o.x, o.y, o.z};
    stack[sp++] = 0;
    while (sp) {
        Node *n = &nodes[stack[--sp]];
        float t0 = 0, t1 = tmax;
        for (int k = 0; k < 3; k++) {
            float a = (n->lo[k] - org[k]) * inv[k], b = (n->hi[k] - org[k]) * inv[k];
            if (a > b) { float c = a; a = b; b = c; }
            if (a > t0) t0 = a;
            if (b < t1) t1 = b;
        }
        if (t0 > t1 + 1e-5f) continue;
        if (n->left >= 0) { stack[sp++] = n->left; stack[sp++] = n->left + 1; continue; }
        for (int i = n->start; i < n->start + n->count; i++) {
            const float *t = T + order[i] * 9;
            V a = v(t[0], t[1], t[2]), e1 = sub(v(t[3], t[4], t[5]), a), e2 = sub(v(t[6], t[7], t[8]), a);
            V p = cross(d, e2);
            float det = dot(e1, p);
            if (fabsf(det) < 1e-10f) continue;
            float f = 1 / det;
            V s = sub(o, a);
            float u = f * dot(s, p);
            if (u < -1e-5f || u > 1.00001f) continue;
            V q = cross(s, e1);
            float w = f * dot(d, q);
            if (w < -1e-5f || u + w > 1.00001f) continue;
            float tt = f * dot(e2, q);
            if (tt > 1e-3f && tt < tmax) {
                tmax = tt; hit = order[i]; *th = tt; *uh = u; *vh = w;
                if (any) return hit;
            }
        }
    }
    return hit;
}

static uint32_t rs = 1234567u;
static inline float rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return (rs >> 8) * (1.0f / 16777216.0f); }

static V hemi(V n) {
    float r1 = rnd() * 6.2831853f, r2 = rnd(), r = sqrtf(r2);
    V a = fabsf(n.x) < 0.9f ? v(1, 0, 0) : v(0, 1, 0);
    V t = norm(cross(a, n)), b = cross(n, t);
    return norm(add(add(mul(t, r * cosf(r1)), mul(b, r * sinf(r1))), mul(n, sqrtf(1 - r2))));
}

static V softbox1, softbox2;
static V env(V r, float rough) {
    float z = r.z;
    V c = z > 0 ? mixv(v(.55f, .50f, .46f), v(.95f, .96f, 1.0f), z) : mixv(v(.55f, .50f, .46f), v(.36f, .30f, .25f), -z * 2 > 1 ? 1 : -z * 2);
    float k = 1 - rough;
    float a = dot(r, softbox1), b = dot(r, softbox2);
    if (a > .86f) c = add(c, mul(v(1, .96f, .9f), 2.2f * k * (a - .86f) / .14f));
    if (b > .9f) c = add(c, mul(v(.85f, .9f, 1), 1.6f * k * (b - .9f) / .1f));
    return mixv(c, v(.6f, .57f, .54f), rough * .7f);
}

static float segd(float px, float py, float ax, float ay, float bx, float by) {
    float dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy + 1e-9f;
    float t = ((px - ax) * dx + (py - ay) * dy) / l;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    dx = px - ax - t * dx; dy = py - ay - t * dy;
    return sqrtf(dx * dx + dy * dy);
}

void render(int n, const float *tri, const float *nrm, const float *mat, const float *cam, int W, int H, int sq,
            float *solid, float *wire) {
    T = tri;
    nodes = malloc(sizeof(Node) * (2 * n + 2));
    order = malloc(sizeof(int) * n);
    cent = malloc(sizeof(float) * 3 * n);
    for (int i = 0; i < n; i++) {
        order[i] = i;
        for (int k = 0; k < 3; k++) cent[i * 3 + k] = (tri[i * 9 + k] + tri[i * 9 + 3 + k] + tri[i * 9 + 6 + k]) / 3;
    }
    nnodes = 1;
    build(0, 0, n);
    V C = v(cam[0], cam[1], cam[2]), R = v(cam[3], cam[4], cam[5]), U = v(cam[6], cam[7], cam[8]), D = v(cam[9], cam[10], cam[11]);
    float hw = cam[12], hh = cam[13];
    V back = mul(D, -1), Z = v(0, 0, 1);
    V key = norm(add(add(mul(back, .45f), mul(R, -.65f)), mul(Z, .95f)));
    V fill = norm(add(add(mul(back, .8f), mul(R, .75f)), mul(Z, .2f)));
    V rim = norm(add(add(mul(back, -.7f), mul(R, .35f)), mul(Z, .6f)));
    softbox1 = key; softbox2 = norm(add(add(mul(back, .2f), mul(R, .9f)), mul(Z, .45f)));
    float inv = 1.0f / (sq * sq);
    rs = 1234567u;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float acc[4] = {0, 0, 0, 0}, accw[4] = {0, 0, 0, 0};
            for (int s = 0; s < sq * sq; s++) {
                float px = x + (s % sq + rnd()) / sq, py = y + (s / sq + rnd()) / sq;
                float sx = (px / W * 2 - 1) * hw, sy = (1 - py / H * 2) * hh;
                V o = add(add(add(C, mul(R, sx)), mul(U, sy)), mul(D, -60));
                float t = 0, bu = 0, bv = 0;
                int h = trace(o, D, 1e9f, 0, &t, &bu, &bv);
                float tg = D.z < -1e-4f ? -o.z / D.z : -1;
                if (h < 0) {
                    if (tg > 0) {
                        V p = add(o, mul(D, tg));
                        p.z = 0.002f;
                        float a = 0, b, c, dd;
                        V l = norm(add(key, mul(v(rnd() - .5f, rnd() - .5f, rnd() - .5f), .35f)));
                        if (trace(p, l, 1e9f, 1, &b, &c, &dd) >= 0) a += .22f;
                        if (trace(p, hemi(Z), 1.6f, 1, &b, &c, &dd) >= 0) a += .38f;
                        acc[3] += a; accw[3] += a;
                    }
                    continue;
                }
                const float *m = mat + h * 8, *nn = nrm + h * 9, *tv = tri + h * 9;
                V N = norm(add(add(mul(v(nn[0], nn[1], nn[2]), 1 - bu - bv), mul(v(nn[3], nn[4], nn[5]), bu)), mul(v(nn[6], nn[7], nn[8]), bv)));
                V a0 = v(tv[0], tv[1], tv[2]);
                V Ng = norm(cross(sub(v(tv[3], tv[4], tv[5]), a0), sub(v(tv[6], tv[7], tv[8]), a0)));
                if (dot(Ng, D) > 0) { Ng = mul(Ng, -1); N = mul(N, -1); }
                V p = add(add(o, mul(D, t)), mul(Ng, 0.004f));
                V base = v(m[0], m[1], m[2]);
                float rough = m[3], metal = m[4];
                V emit = v(m[5], m[6], m[7]);
                V F0 = mixv(v(.04f, .04f, .04f), base, metal);
                V diff = mul(base, 1 - metal);
                V Vw = back;
                V col = v(0, 0, 0);
                V lights[3] = {key, fill, rim};
                V lcol[3] = {{.84f, .79f, .73f}, {.24f, .26f, .29f}, {.34f, .32f, .30f}};
                for (int li = 0; li < 3; li++) {
                    V L = lights[li];
                    float ndl = dot(N, L);
                    if (ndl <= 0) continue;
                    if (li == 0) {
                        float a, b, c;
                        V l = norm(add(L, mul(v(rnd() - .5f, rnd() - .5f, rnd() - .5f), .25f)));
                        if (trace(p, l, 1e9f, 1, &a, &b, &c) >= 0) continue;
                    }
                    V Hh = norm(add(L, Vw));
                    float ndh = dot(N, Hh), vdh = dot(Vw, Hh);
                    if (ndh < 0) ndh = 0;
                    float al = rough * rough + .02f, a2 = al * al, den = ndh * ndh * (a2 - 1) + 1;
                    float Dg = a2 / (den * den);
                    if (Dg > 40) Dg = 40;
                    float fr = powf(1 - (vdh < 0 ? 0 : vdh), 5);
                    V F = add(F0, mul(sub(v(1, 1, 1), F0), fr));
                    col = add(col, mul(had(add(diff, mul(F, Dg * .06f)), lcol[li]), ndl * .92f));
                }
                float ao = 0;
                for (int k = 0; k < 2; k++) {
                    float a, b, c;
                    if (trace(p, hemi(N), 1.1f, 1, &a, &b, &c) < 0) ao += .5f;
                }
                if (p.z < .7f) ao *= .65f + .35f * (p.z / .7f < 0 ? 0 : p.z / .7f);
                V amb = mixv(v(.26f, .22f, .19f), v(.38f, .39f, .42f), N.z * .5f + .5f);
                col = add(col, mul(had(diff, amb), .25f + .75f * ao));
                float ndv = dot(N, Vw);
                if (ndv < 0) ndv = 0;
                V Rr = norm(sub(mul(N, 2 * ndv), Vw));
                V Fe = add(F0, mul(sub(v(1, 1, 1), F0), powf(1 - ndv, 5) * (1 - rough)));
                col = add(col, mul(had(env(Rr, rough), Fe), (metal > .5f ? .8f : .75f * (1 - rough * .8f)) * (.35f + .65f * ao)));
                col = add(col, emit);
                acc[0] += col.x; acc[1] += col.y; acc[2] += col.z; acc[3] += 1;
                float e[6];
                for (int k = 0; k < 3; k++) {
                    V q = sub(v(tv[k * 3], tv[k * 3 + 1], tv[k * 3 + 2]), C);
                    e[k * 2] = (dot(q, R) / hw + 1) * .5f * W;
                    e[k * 2 + 1] = (1 - dot(q, U) / hh) * .5f * H;
                }
                float d0 = segd(px, py, e[0], e[1], e[2], e[3]), d1 = segd(px, py, e[2], e[3], e[4], e[5]),
                      d2 = segd(px, py, e[4], e[5], e[0], e[1]);
                float md = d0 < d1 ? d0 : d1;
                md = md < d2 ? md : d2;
                V w = mixv(col, v(.62f, .60f, .58f), .42f);
                if (md < .55f) w = v(.012f, .008f, .008f);
                accw[0] += w.x; accw[1] += w.y; accw[2] += w.z; accw[3] += 1;
            }
            for (int k = 0; k < 4; k++) {
                solid[(y * W + x) * 4 + k] = acc[k] * inv;
                wire[(y * W + x) * 4 + k] = accw[k] * inv;
            }
        }
    free(nodes); free(order); free(cent);
}
