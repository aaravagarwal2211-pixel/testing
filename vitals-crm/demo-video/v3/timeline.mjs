// Puts the chapters one after another: when each title, view, beat and spoken line starts, in seconds.
export function timeline(plans) {
  const chapters = [], voice = [];
  let t = .4;
  for (const p of plans) {
    const c = { ...p, start: t, views: [] };
    voice.push({ at: t + .75, text: p.line.text, dur: p.line.dur });
    t += .75 + p.line.dur + (p.opening ? .9 : .45);
    c.open = t; // the title starts turning into the corner label here
    for (const v of p.views) {
      const view = { ...v, start: t, beats: [] };
      t += .75;
      for (const b of v.beats) { view.beats.push({ ...b, start: t }); voice.push({ at: t + .05, text: b.say, dur: b.voice }); t += b.dur; }
      t += .3;
      view.end = t;
      c.views.push(view);
    }
    c.end = t;
    t += .15;
    chapters.push(c);
  }
  return { chapters, voice, total: t + 2.2 };
}
