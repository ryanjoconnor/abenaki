/*
 * Added for this excerpt: this header only.
 *
 * Paper Pass Management's rules for the confirmation screen, copied from Base Lodge's src/lib/pass-rules.ts with every
 * line unchanged. Base Lodge's file was read from the Abenaki site's own src/lib/pass-rules.ts when check-in was ported,
 * and the logic here is the same as the code the club's site runs: a script compared both (excerpts/README.md).
 *
 * What is here: the day's word and colour, how the band breathes without the text ever becoming hard to read, how long
 * a check-in is good for, and the confirmation's code. What is not: anything that touches the database, the pages, or
 * a family's details.
 */

export const DAY_MARKS = [
  { word: "CARVE", bg: "#1F5C3A", ink: "#FFFFFF" },
  { word: "SUMMIT", bg: "#1D4ED8", ink: "#FFFFFF" },
  { word: "GLADE", bg: "#FFD603", ink: "#000000" },
  { word: "CORDUROY", bg: "#5C3A1E", ink: "#FFFFFF" },
  { word: "POWDER", bg: "#E0F2FE", ink: "#000000" },
  { word: "MOGUL", bg: "#6D28D9", ink: "#FFFFFF" },
  { word: "CHAIRLIFT", bg: "#A3E635", ink: "#000000" },
  { word: "TRAIL", bg: "#0F766E", ink: "#FFFFFF" },
  { word: "RIDGE", bg: "#FB923C", ink: "#000000" },
  { word: "SLALOM", bg: "#F472B6", ink: "#000000" },
  { word: "ROPE TOW", bg: "#000000", ink: "#FFD603" },
  { word: "BLUEBIRD", bg: "#38BDF8", ink: "#000000" },
  { word: "WAFFLE HUT", bg: "#C98A2E", ink: "#000000" },
] as const;

export type DayMark = { word: string; bg: string; ink: string };

/** The day's mark. Days since 1970, so consecutive days never share one. */
export function dayMark(day: string): DayMark {
  const n = Math.floor(Date.parse(`${day}T12:00:00Z`) / 86_400_000);
  return DAY_MARKS[((n % DAY_MARKS.length) + DAY_MARKS.length) % DAY_MARKS.length];
}

/**
 * How long a check-in is good for at the desk (Ryan, 7 Nov 2026), counted from the skier's first check-in of the day:
 * "Otherwise, they can present their card later in the day (when there's a staff change) and try to redeem twice."
 * The database's clock decides, never the phone's.
 */
export const PASS_WINDOW_MINUTES = 60;

/** The line under Check in, so the parent hears about the hour before pressing (Ryan, 7 Nov 2026). Abenaki's words. */
export const HOUR_LINE = "Confirmations close one hour after check in. Please pick up your passes before the window closes.";

/** One breath of the band, from the day's colour to white and back. */
export const PULSE_SECONDS = 3;
const PULSE_STEPS = 48;

export type Rgb = [number, number, number];
const rgbOf = (hex: string): Rgb => {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
const toWhite = (c: Rgb, f: number): Rgb => c.map((v) => v + (255 - v) * f) as Rgb;
function luminance([r, g, b]: Rgb): number {
  const lin = (v: number) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}
export function contrast(a: Rgb, b: Rgb): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

export type PulseStep = { at: number; bg: Rgb; ink: Rgb };

/**
 * The band's colour and ink at each step of one pulse, `at` from 0 to 1 (Ryan, 7 Nov 2026: "visually clear that the
 * user is presenting a bonafide check in and not a screen shot"). The ink is the day's own while it reads at 4.5:1
 * against the band over the whole step, and otherwise white or black, whichever reads better; a step ends at the grey
 * where the two tie, so the ink can change there. The band moves on a cosine. The browser blends in sRGB, as this does.
 */
export function pulseSteps(mark: { bg: string; ink: string }): PulseStep[] {
  const bg = rgbOf(mark.bg);
  const whiteness = (at: number) => (1 - Math.cos(2 * Math.PI * at)) / 2;
  const band = (at: number) => toWhite(bg, whiteness(at));
  const times = Array.from({ length: PULSE_STEPS + 1 }, (_, i) => i / PULSE_STEPS);
  const tie = Math.sqrt(1.05 * 0.05) - 0.05;
  if (luminance(bg) < tie) {
    let lo = 0;
    let hi = 0.5;
    for (let k = 0; k < 60; k++) {
      const mid = (lo + hi) / 2;
      if (luminance(band(mid)) < tie) lo = mid;
      else hi = mid;
    }
    times.push(hi, 1 - hi);
    times.sort((a, b) => a - b);
  }
  const own = rgbOf(mark.ink);
  const others: Rgb[] = [
    [255, 255, 255],
    [0, 0, 0],
  ];
  return times.map((at, i) => {
    const from = band(at);
    const to = band(times[Math.min(i + 1, times.length - 1)]);
    const worst = (ink: Rgb) => Math.min(contrast(ink, from), contrast(ink, to));
    const ink = worst(own) >= 4.5 ? own : others.reduce((best, c) => (worst(c) > worst(best) ? c : best));
    return { at, bg: from, ink };
  });
}

/** The keyframes for one day's band, named `pass-bg` and `pass-ink`. */
export function pulseCss(mark: { bg: string; ink: string }): string {
  const steps = pulseSteps(mark);
  const rgb = (c: Rgb) => `rgb(${c.map((v) => Math.round(v)).join(" ")})`;
  const pct = (at: number) => `${+(at * 100).toFixed(3)}%`;
  const frames = (pick: (s: PulseStep) => string) => steps.map((s) => `${pct(s.at)}{${pick(s)}}`).join("");
  return `@keyframes pass-bg{${frames((s) => `background-color:${rgb(s.bg)}`)}}@keyframes pass-ink{${frames((s) => `color:${rgb(s.ink)}`)}}`;
}

/** A confirmation code: six letters and digits with nothing that reads as another (no 0/O, 1/I/L), from bytes the caller supplies. */
const CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
export function codeFrom(bytes: Uint8Array): string {
  return Array.from(bytes.slice(0, 6), (b) => CODE_ALPHABET[b % CODE_ALPHABET.length]).join("");
}
export const CODE_SHAPE = /^[A-HJKMNP-Z2-9]{6}$/;
