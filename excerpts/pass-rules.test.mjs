// Tests for pass-rules.ts, written for this repo. From the top of the repo: node --test excerpts/*.test.mjs
// Each test says, in a GUARDS line, the failure it exists to catch.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CODE_SHAPE, codeFrom, contrast, DAY_MARKS, dayMark, PASS_WINDOW_MINUTES, PULSE_SECONDS, pulseCss, pulseSteps } from "./pass-rules.ts";

const day = (n) => new Date(Date.UTC(2027, 0, 1 + n)).toISOString().slice(0, 10);
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

test("consecutive days never share a mark", () => {
  // GUARDS: yesterday's screenshot passing today because the word and colour came round again.
  for (let n = 0; n < 800; n++) assert.notEqual(dayMark(day(n)).word, dayMark(day(n + 1)).word, day(n));
  assert.notEqual(dayMark("2026-12-31").word, dayMark("2027-01-01").word);
});

test("a Saturday's word does not come back for thirteen weeks", () => {
  // GUARDS: last Saturday's screenshot passing this Saturday, as it would with one mark per weekday.
  for (let k = 1; k < 13; k++) assert.notEqual(dayMark(day(7 * k)).word, dayMark(day(0)).word, `week ${k}`);
  assert.equal(dayMark(day(7 * 13)).word, dayMark(day(0)).word);
});

test("the day this repo's pictures draw is a SUMMIT day", () => {
  // GUARDS: the README's pictures showing a word the site would not show on the date they show.
  assert.equal(dayMark("2027-01-09").word, "SUMMIT");
});

test("thirteen marks, each its own word and colour, and none of them red", () => {
  // GUARDS: a red day ("red reads as wrong or an error", 3 Nov 2026), or two days the desk could confuse.
  assert.equal(DAY_MARKS.length, 13);
  assert.equal(new Set(DAY_MARKS.map((m) => m.word)).size, 13);
  assert.equal(new Set(DAY_MARKS.map((m) => m.bg)).size, 13);
  for (const m of DAY_MARKS) {
    const [r, g, b] = rgb(m.bg).map((v) => v / 255);
    const max = Math.max(r, g, b), d = max - Math.min(r, g, b);
    if (d < 0.2) continue; // black and near-greys carry no hue
    const hue = max === r ? (60 * ((g - b) / d) + 360) % 360 : max === g ? 60 * ((b - r) / d) + 120 : 60 * ((r - g) / d) + 240;
    assert.ok(hue > 15 && hue < 340, `${m.word} reads as red (hue ${hue.toFixed(0)})`);
  }
});

test("each word reads at 4.5 to 1 on its own colour", () => {
  // GUARDS: a new mark whose word cannot be read on its own band, before the pulse even starts.
  for (const m of DAY_MARKS) assert.ok(contrast(rgb(m.ink), rgb(m.bg)) >= 4.5, m.word);
});

test("the text stays readable at every moment of the pulse, as the browser draws it", () => {
  // GUARDS: white text vanishing as the band fades to white, which is what a plain fade would do.
  // Reads the keyframes the page is given, then blends between them as a browser does, the text colour held.
  const frames = (css, name, prop) =>
    [...css.match(new RegExp(`@keyframes ${name}\\{(.*?)\\}\\}`))[1].matchAll(new RegExp(`([\\d.]+)%\\{${prop}:rgb\\((\\d+) (\\d+) (\\d+)\\)`, "g"))]
      .map((x) => ({ at: +x[1] / 100, c: [+x[2], +x[3], +x[4]] }));
  for (const m of DAY_MARKS) {
    const css = pulseCss(m);
    const bg = frames(css, "pass-bg", "background-color");
    const ink = frames(css, "pass-ink", "color");
    assert.equal(bg.length, ink.length);
    for (let i = 0; i < bg.length - 1; i++) {
      for (let f = 0; f <= 1.0001; f += 0.05) {
        const band = bg[i].c.map((v, k) => v + (bg[i + 1].c[k] - v) * f);
        const ratio = contrast(ink[i].c, band);
        assert.ok(ratio >= 4.5, `${m.word} at ${(bg[i].at * 100).toFixed(1)}%: ${ratio.toFixed(2)} to 1`);
      }
    }
  }
});

test("one breath starts and ends on the day's colour and passes through white", () => {
  // GUARDS: a band that jumps where the animation loops, or one that barely changes, which a screenshot could pass for.
  for (const m of DAY_MARKS) {
    const steps = pulseSteps(m);
    assert.deepEqual(steps[0].bg.map(Math.round), rgb(m.bg), m.word);
    assert.deepEqual(steps.at(-1).bg.map(Math.round), rgb(m.bg), m.word);
    assert.deepEqual(steps.find((s) => s.at === 0.5).bg.map(Math.round), [255, 255, 255], m.word);
  }
});

test("on a dark day the text changes colour mid-breath, and on a light day it never has to", () => {
  // GUARDS: losing the switch from white to black, the one step that keeps a dark band readable as it whitens.
  const inks = (word) => new Set(pulseSteps(DAY_MARKS.find((m) => m.word === word)).map((s) => s.ink.join(" ")));
  assert.deepEqual([...inks("SUMMIT")].sort(), ["0 0 0", "255 255 255"]);
  assert.deepEqual([...inks("GLADE")], ["0 0 0"]);
});

test("the keyframes carry the names and timing the page uses", () => {
  // GUARDS: a renamed animation, which leaves the band standing still with no error anywhere.
  const css = pulseCss(DAY_MARKS[0]);
  assert.match(css, /^@keyframes pass-bg\{0%\{background-color:rgb\(31 92 58\)\}/);
  assert.match(css, /100%\{background-color:rgb\(31 92 58\)\}\}@keyframes pass-ink\{0%\{color:rgb\(255 255 255\)\}/);
  assert.equal(PULSE_SECONDS, 3);
});

test("a check-in is good for one hour", () => {
  // GUARDS: the hour quietly growing, so the same screen could be shown again after a change of staff.
  assert.equal(PASS_WINDOW_MINUTES, 60);
});

test("a code is six characters, none of which reads as another", () => {
  // GUARDS: a code the desk misreads (0 for O, 1 for I or L) when it looks a check-in up.
  for (let b = 0; b < 256; b++) {
    const code = codeFrom(new Uint8Array([b, 255 - b, (b * 7) % 256, (b * 13) % 256, (b * 29) % 256, (b * 61) % 256]));
    assert.match(code, CODE_SHAPE);
    assert.doesNotMatch(code, /[01OIL]/);
  }
  for (const bad of ["K7M2QO", "k7m2qx", "K7M2Q", "K7M2QXA", "K7M2Q1", "K7M2QL"]) assert.doesNotMatch(bad, CODE_SHAPE);
  assert.match("K7M2QX", CODE_SHAPE);
});
