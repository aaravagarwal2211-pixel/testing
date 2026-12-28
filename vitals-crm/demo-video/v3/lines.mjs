// Writes the lines to speak:  node lines.mjs > lines.json
import { chapters } from './story.mjs';
console.log(JSON.stringify(chapters.flatMap(c => [c.line, ...c.views.flatMap(v => v.beats.map(b => b[0]))])));
