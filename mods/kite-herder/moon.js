// The moon as the Vietnamese lunar calendar counts it: day 1 is the local day the new moon falls on.
// Meeus, Astronomical Algorithms, ch. 49, to a few minutes. No Herdr imports.

const RAD = Math.PI / 180;
const DAY = 86400000;
const EPOCH = 2451550.09766;
const MONTH = 29.530588861;
const ms = (jd) => (jd - 2440587.5) * DAY;

/** When new moon number k (0 is January 2000) falls, in ms. */
export function newMoon(k) {
  const T = k / 1236.85, T2 = T * T, T3 = T2 * T, T4 = T3 * T;
  const E = 1 - 0.002516 * T - 0.0000074 * T2;
  const s = (deg) => Math.sin(deg * RAD);
  const M = 2.5534 + 29.1053567 * k - 0.0000014 * T2 - 0.00000011 * T3;
  const N = 201.5643 + 385.81693528 * k + 0.0107582 * T2 + 0.00001238 * T3 - 0.000000058 * T4;
  const F = 160.7108 + 390.67050284 * k - 0.0016118 * T2 - 0.00000227 * T3 + 0.000000011 * T4;
  const O = 124.7746 - 1.56375588 * k + 0.0020672 * T2 + 0.00000215 * T3;
  const jde = EPOCH + MONTH * k + 0.00015437 * T2 - 0.00000015 * T3 + 0.00000000073 * T4
    - 0.4072 * s(N) + 0.17241 * E * s(M) + 0.01608 * s(2 * N) + 0.01039 * s(2 * F) + 0.00739 * E * s(N - M) - 0.00514 * E * s(N + M)
    + 0.00208 * E * E * s(2 * M) - 0.00111 * s(N - 2 * F) - 0.00057 * s(N + 2 * F) + 0.00056 * E * s(2 * N + M) - 0.00042 * s(3 * N)
    + 0.00042 * E * s(M + 2 * F) + 0.00038 * E * s(M - 2 * F) - 0.00024 * E * s(2 * N - M) - 0.00017 * s(O);
  return ms(jde) - 70000; // dynamical to clock time, about 70 s these years
}

/** The lunar day (1..30) at a moment. `offset` is the calendar's zone in minutes: Vietnam is UTC+7. */
export function lunarDay(now, offset = 420) {
  const day = (t) => Math.floor((t + offset * 60000) / DAY);
  let k = Math.floor((now / DAY + 2440587.5 - EPOCH) / MONTH) + 1;
  while (day(newMoon(k)) > day(now)) k -= 1;
  return day(now) - day(newMoon(k)) + 1;
}

/** That day in words. */
export const sayLunar = (d) => (d === 1 ? "New moon" : d === 15 ? "Full moon" : `Day ${d} of the lunar month`);
