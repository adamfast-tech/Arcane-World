// Outils communs : bruit, hasard, vecteurs, quaternions.
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const mix = (a, b, t) => a + (b - a) * t;
export const lisse = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const TAU = Math.PI * 2, RAD = Math.PI / 180;
export const angleDiff = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
export const vers = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
export const versAngle = (a, b, k, dt) => a + angleDiff(a, b) * (1 - Math.exp(-k * dt));
export function hasard(graine) { let s = graine >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const alea = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const choix = t => t[Math.random() * t.length | 0];
export function hache(i, j, s = 0) { let n = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(s, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; }
export function bruit(x, y, s = 0) { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = hache(i, j, s), b = hache(i + 1, j, s), c = hache(i, j + 1, s), d = hache(i + 1, j + 1, s); return (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) * 2 - 1; }
export function fbm(x, y, o = 4, s = 0) { let r = 0, a = .5; for (let i = 0; i < o; i++) { r += a * bruit(x, y, s + i); x = x * 2.03 + 17.1; y = y * 2.03 - 9.7; a *= .5; } return r; }
export function crete(x, y, o = 4, s = 0) { let r = 0, a = .5, p = 1; for (let i = 0; i < o; i++) { let n = 1 - Math.abs(bruit(x, y, s + i)); n *= n; r += a * n * p; p = n; x = x * 2.07 + 11; y = y * 2.07 - 5; a *= .5; } return r; }
export const hex = h => [(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255];

// quaternions [x,y,z,w] dans des tableaux
export function qEuler(o, i, rx, ry, rz) { // ordre Y·X·Z
  const c1 = Math.cos(rx / 2), s1 = Math.sin(rx / 2), c2 = Math.cos(ry / 2), s2 = Math.sin(ry / 2), c3 = Math.cos(rz / 2), s3 = Math.sin(rz / 2);
  o[i] = s1 * c2 * c3 + c1 * s2 * s3; o[i + 1] = c1 * s2 * c3 - s1 * c2 * s3; o[i + 2] = c1 * c2 * s3 - s1 * s2 * c3; o[i + 3] = c1 * c2 * c3 + s1 * s2 * s3;
}
export function qMul(o, i, a, ia, b, ib) { const ax = a[ia], ay = a[ia + 1], az = a[ia + 2], aw = a[ia + 3], bx = b[ib], by = b[ib + 1], bz = b[ib + 2], bw = b[ib + 3]; o[i] = ax * bw + aw * bx + ay * bz - az * by; o[i + 1] = ay * bw + aw * by + az * bx - ax * bz; o[i + 2] = az * bw + aw * bz + ax * by - ay * bx; o[i + 3] = aw * bw - ax * bx - ay * by - az * bz; }
export function qEntre(o, i, a, b) { // rotation de a vers b (unitaires)
  const d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; let x = a[1] * b[2] - a[2] * b[1], y = a[2] * b[0] - a[0] * b[2], z = a[0] * b[1] - a[1] * b[0], w = 1 + d;
  if (w < 1e-4) { x = 0; y = 1; z = 0; w = 0; if (Math.abs(a[1]) > .9) { x = 1; y = 0; } } const l = Math.hypot(x, y, z, w); o[i] = x / l; o[i + 1] = y / l; o[i + 2] = z / l; o[i + 3] = w / l;
}
export function qVec(q, i, v, r) { const x = q[i], y = q[i + 1], z = q[i + 2], w = q[i + 3], a = v[0], b = v[1], c = v[2], tx = 2 * (y * c - z * b), ty = 2 * (z * a - x * c), tz = 2 * (x * b - y * a); r[0] = a + w * tx + y * tz - z * ty; r[1] = b + w * ty + z * tx - x * tz; r[2] = c + w * tz + x * ty - y * tx; return r; }
export const norme = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; v[0] /= l; v[1] /= l; v[2] /= l; return v; };
