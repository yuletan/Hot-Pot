// Small deferred software rasteriser used by render_map_1080p.py
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
struct V3 { float x, y, z; };
static inline V3 sub(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline V3 norm(V3 a) { float l = std::sqrt(dot(a, a)); return l > 0 ? V3{a.x / l, a.y / l, a.z / l} : a; }

// cam: eye, right, up, forward (12 floats). ortho: focal = pixels per stud.
extern "C" void raster(int n, const float* P, const float* UV, const float* cam, int ortho, float focal, int W, int H,
                       float nearz, float* depth, int* tri, float* wp, float* uv, float* edge) {
  V3 eye{cam[0], cam[1], cam[2]}, R{cam[3], cam[4], cam[5]}, U{cam[6], cam[7], cam[8]}, F{cam[9], cam[10], cam[11]};
  struct A { float x, y, z, w[3], u[2]; };
  for (int t = 0; t < n; ++t) {
    A in[3];
    for (int k = 0; k < 3; ++k) {
      V3 p{P[t * 9 + k * 3], P[t * 9 + k * 3 + 1], P[t * 9 + k * 3 + 2]}, d = sub(p, eye);
      in[k] = {dot(d, R), dot(d, U), dot(d, F), {p.x, p.y, p.z}, {UV[t * 6 + k * 2], UV[t * 6 + k * 2 + 1]}};
    }
    A poly[6]; int m = 0;
    for (int k = 0; k < 3; ++k) {
      const A &a = in[k], &b = in[(k + 1) % 3];
      bool ia = a.z > nearz, ib = b.z > nearz;
      if (ia) poly[m++] = a;
      if (ia != ib) {
        float s = (nearz - a.z) / (b.z - a.z); A c;
        c.x = a.x + (b.x - a.x) * s; c.y = a.y + (b.y - a.y) * s; c.z = nearz;
        for (int i = 0; i < 3; ++i) c.w[i] = a.w[i] + (b.w[i] - a.w[i]) * s;
        for (int i = 0; i < 2; ++i) c.u[i] = a.u[i] + (b.u[i] - a.u[i]) * s;
        poly[m++] = c;
      }
    }
    if (m < 3) continue;
    float sx[6], sy[6], iz[6];
    for (int k = 0; k < m; ++k) {
      float s = ortho ? focal : focal / poly[k].z;
      sx[k] = W * 0.5f + poly[k].x * s; sy[k] = H * 0.5f - poly[k].y * s;
      iz[k] = ortho ? 1.f : 1.f / poly[k].z;
    }
    bool whole = in[0].z > nearz && in[1].z > nearz && in[2].z > nearz;
    for (int f = 1; f + 1 < m; ++f) {
      int id[3] = {0, f, f + 1};
      float x0 = sx[0], y0 = sy[0], x1 = sx[f], y1 = sy[f], x2 = sx[f + 1], y2 = sy[f + 1];
      float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
      if (std::fabs(area) < 1e-9f) continue;
      int minx = std::max(0, (int)std::floor(std::min({x0, x1, x2}))), maxx = std::min(W - 1, (int)std::ceil(std::max({x0, x1, x2})));
      int miny = std::max(0, (int)std::floor(std::min({y0, y1, y2}))), maxy = std::min(H - 1, (int)std::ceil(std::max({y0, y1, y2})));
      for (int y = miny; y <= maxy; ++y) {
        float py = y + 0.5f;
        for (int x = minx; x <= maxx; ++x) {
          float px = x + 0.5f;
          float l0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area;
          float l1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area;
          float l2 = 1.f - l0 - l1;
          if (l0 < -1e-5f || l1 < -1e-5f || l2 < -1e-5f) continue;
          float b0 = l0 * iz[id[0]], b1 = l1 * iz[id[1]], b2 = l2 * iz[id[2]], s = b0 + b1 + b2;
          float z = ortho ? l0 * poly[id[0]].z + l1 * poly[id[1]].z + l2 * poly[id[2]].z : 1.f / s;
          int i = y * W + x;
          if (z >= depth[i]) continue;
          depth[i] = z; tri[i] = t;
          b0 /= s; b1 /= s; b2 /= s;
          for (int c = 0; c < 3; ++c) wp[i * 3 + c] = b0 * poly[id[0]].w[c] + b1 * poly[id[1]].w[c] + b2 * poly[id[2]].w[c];
          for (int c = 0; c < 2; ++c) uv[i * 2 + c] = b0 * poly[id[0]].u[c] + b1 * poly[id[1]].u[c] + b2 * poly[id[2]].u[c];
          if (edge) {
            float e = 1e9f;
            if (whole) for (int k = 0; k < 3; ++k) {
              float ax = sx[k], ay = sy[k], bx = sx[(k + 1) % 3], by = sy[(k + 1) % 3];
              float len = std::hypot(bx - ax, by - ay);
              if (len > 1e-6f) e = std::min(e, std::fabs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / len);
            }
            edge[i] = e;
          }
        }
      }
    }
  }
}

// lights: x y z radius r g b (7 floats). sun: dir(3) colour(3); sh_cam as in raster (ortho).
extern "C" void shade(int W, int H, const float* depth, const int* tri, const float* wp, const float* uv,
                      const float* normals, const int* mats, const float* atlas, const float* cam, int ortho, float focal,
                      const float* sun, const float* sh_depth, int sh_size, const float* sh_cam, float sh_focal,
                      int nl, const float* lights, const float* amb, float* out, float* glow) {
  V3 eye{cam[0], cam[1], cam[2]}, R{cam[3], cam[4], cam[5]}, U{cam[6], cam[7], cam[8]}, F{cam[9], cam[10], cam[11]};
  const float CELL = 10.f; const int GX = 36, GZ = 28;
  std::vector<std::vector<int>> grid(GX * GZ);
  for (int l = 0; l < nl; ++l) {
    const float* L = lights + l * 7;
    for (int gz = 0; gz < GZ; ++gz) for (int gx = 0; gx < GX; ++gx) {
      float x0 = -180 + gx * CELL, z0 = -140 + gz * CELL;
      float dx = std::max({x0 - L[0], 0.f, L[0] - x0 - CELL}), dz = std::max({z0 - L[2], 0.f, L[2] - z0 - CELL});
      if (dx * dx + dz * dz < L[3] * L[3]) grid[gz * GX + gx].push_back(l);
    }
  }
  V3 sd = norm({sun[0], sun[1], sun[2]});
  V3 se{sh_cam[0], sh_cam[1], sh_cam[2]}, sr{sh_cam[3], sh_cam[4], sh_cam[5]}, su{sh_cam[6], sh_cam[7], sh_cam[8]}, sf{sh_cam[9], sh_cam[10], sh_cam[11]};
  static const float K[14][2] = {{.25f,0},{-.3f,.2f},{.1f,-.45f},{.35f,.4f},{-.55f,-.15f},{.65f,-.2f},{-.2f,.7f},
                                 {-.4f,-.65f},{.45f,-.7f},{.8f,.35f},{-.85f,.3f},{.15f,.95f},{-.1f,-1.f},{1.f,-.05f}};
  for (int y = 0; y < H; ++y) for (int x = 0; x < W; ++x) {
    int i = y * W + x, t = tri[i];
    glow[i * 3] = glow[i * 3 + 1] = glow[i * 3 + 2] = 0;
    if (t < 0) continue;
    V3 p{wp[i * 3], wp[i * 3 + 1], wp[i * 3 + 2]}, n{normals[t * 3], normals[t * 3 + 1], normals[t * 3 + 2]};
    int tx = std::min(1023, std::max(0, (int)(uv[i * 2] * 1024))), ty = std::min(1023, std::max(0, (int)(uv[i * 2 + 1] * 1024)));
    const float* al = atlas + (ty * 1024 + tx) * 3;
    V3 view = norm(ortho ? V3{-F.x, -F.y, -F.z} : sub(eye, p));
    if (mats[t] == 1) {
      for (int c = 0; c < 3; ++c) { out[i * 3 + c] = al[c] * 1.35f; glow[i * 3 + c] = al[c]; }
      continue;
    }
    float ndl = std::max(0.f, dot(n, sd)), lit = 0;
    if (ndl > 0) {
      V3 q = sub(V3{p.x + n.x * .12f, p.y + n.y * .12f, p.z + n.z * .12f}, se);
      float u = sh_size * .5f + dot(q, sr) * sh_focal, v = sh_size * .5f - dot(q, su) * sh_focal, d = dot(q, sf);
      for (int oy = -1; oy <= 1; ++oy) for (int ox = -1; ox <= 1; ++ox) {
        int ix = (int)(u + ox), iy = (int)(v + oy);
        if (ix < 0 || iy < 0 || ix >= sh_size || iy >= sh_size || d - .18f <= sh_depth[iy * sh_size + ix]) lit += 1.f / 9;
      }
    }
    // screen-space ambient occlusion
    float occ = 0, rad = 1.8f, z = depth[i];
    float pr = std::min(60.f, rad * (ortho ? focal : focal / z));
    for (int k = 0; k < 14; ++k) {
      int ix = x + (int)std::lround(K[k][0] * pr), iy = y + (int)std::lround(K[k][1] * pr);
      if (ix < 0 || iy < 0 || ix >= W || iy >= H || tri[iy * W + ix] < 0) continue;
      int j = iy * W + ix;
      V3 d{wp[j * 3] - p.x, wp[j * 3 + 1] - p.y, wp[j * 3 + 2] - p.z};
      float l = std::sqrt(dot(d, d));
      if (l > .05f && l < rad * 1.6f) occ += std::max(0.f, dot(n, d) / l - .12f) * (1 - l / (rad * 1.6f));
    }
    float ao = std::max(.45f, 1.f - occ * .22f);
    float hemi = n.y * .5f + .5f;
    V3 light{0, 0, 0};
    light.x = (amb[3] + (amb[0] - amb[3]) * hemi) * ao + sun[3] * ndl * lit;
    light.y = (amb[4] + (amb[1] - amb[4]) * hemi) * ao + sun[4] * ndl * lit;
    light.z = (amb[5] + (amb[2] - amb[5]) * hemi) * ao + sun[5] * ndl * lit;
    int gx = (int)((p.x + 180) / CELL), gz = (int)((p.z + 140) / CELL);
    if (gx >= 0 && gx < GX && gz >= 0 && gz < GZ) for (int l : grid[gz * GX + gx]) {
      const float* L = lights + l * 7;
      V3 d{L[0] - p.x, L[1] - p.y, L[2] - p.z};
      float d2 = dot(d, d), r2 = L[3] * L[3];
      if (d2 >= r2) continue;
      float a = (1 - d2 / r2); a *= a * std::max(0.f, (dot(n, d) / std::sqrt(d2 + 1e-6f)) * .75f + .25f) * ao;
      light.x += L[4] * a; light.y += L[5] * a; light.z += L[6] * a;
    }
    out[i * 3] = al[0] * light.x; out[i * 3 + 1] = al[1] * light.y; out[i * 3 + 2] = al[2] * light.z;
    if (mats[t] == 2) {
      V3 h = norm({sd.x + view.x, sd.y + view.y, sd.z + view.z});
      float spec = std::pow(std::max(0.f, dot(n, h)), 90.f) * lit * .6f;
      float fr = std::pow(1 - std::max(0.f, dot(n, view)), 3.f) * .22f + .015f;
      out[i * 3] += spec * sun[3] + fr * amb[0]; out[i * 3 + 1] += spec * sun[4] + fr * amb[1]; out[i * 3 + 2] += spec * sun[5] + fr * amb[2];
    }
  }
}
