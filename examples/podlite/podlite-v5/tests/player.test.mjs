// Run with node --test tests/player.test.mjs. No browser dependencies.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const source = await readFile(new URL("../assets/player.js", import.meta.url));
const { default: render } = await import("data:text/javascript;base64," + source.toString("base64"));

function player(start = 0) {
  const events = [];
  const audio = {
    duration: 60, currentTime: 0, paused: true,
    seekable: { length: 1, start: () => 0, end: () => 60 },
    getAttribute(name) { return this[name]; },
  };
  const mount = () => render({
    parentElement: { querySelector: () => audio },
    data: { url: "https://example.com/demo.mp3", start },
    setTriggerValue: (name, value) => {
      assert.equal(name, "progress");
      events.push(value);
    },
  });
  mount();
  return { audio, events, mount };
}

test("restore once without saving or restarting during reruns", () => {
  const { audio, events, mount } = player(12.5);
  audio.onloadedmetadata();
  assert.equal(audio.currentTime, 12.5);
  audio.onseeked();
  audio.currentTime = 15;
  mount();
  assert.equal(audio.currentTime, 15);
  assert.deepEqual(events, []);
});

test("ignore out-of-range positions and unavailable seeks", () => {
  for (const position of [60, 61, -1]) {
    const { audio } = player(position);
    audio.onloadedmetadata();
    assert.equal(audio.currentTime, 0);
  }
  const { audio } = player(30);
  audio.seekable.length = 0;
  audio.onloadedmetadata();
  assert.equal(audio.currentTime, 0);
});

test("save every ten seconds of playback, on pause and on paused seeks", (t) => {
  let now = 50000;
  t.mock.method(performance, "now", () => now);
  const { audio, events } = player();
  audio.paused = false;
  audio.onplay();
  for (let second = 1; second <= 23; second++) {
    now += 1000;
    audio.currentTime = second;
    audio.ontimeupdate();
  }
  audio.paused = true;
  audio.onpause();
  for (const position of [35, 5]) {
    audio.currentTime = position;
    audio.onseeked();
  }
  assert.deepEqual(events, [10, 20, 23, 35, 5].map(seconds => ({ seconds })));
});

test("completion takes precedence over a final pause", () => {
  const { audio, events } = player();
  audio.ended = true;
  audio.currentTime = audio.duration;
  audio.onpause();
  audio.onended();
  assert.deepEqual(events, [{ ended: true }]);
});
