import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const data = name => JSON.parse(readFileSync(new URL("../src/"+name+".json",import.meta.url)));
const {marks, duration} = data("score"), {cards,titles}=data("g3");
const intervals = [...cards,...titles].sort((a,b)=>a.from-b.from);
let last=marks.clap;
for(const h of intervals){
  assert(h.from >= last && h.to > h.from && h.to <= duration,JSON.stringify(h));
  if(h.words) assert(h.to-h.words.at(-1).at >= .165);
  last=h.to;
}
const hooks=[...Object.values(marks),...titles.map(h=>h.from),...cards.map(c=>c.from)].sort((a,b)=>a-b);
const gap=Math.max(...hooks.slice(1).map((t,i)=>t-hooks[i]));
assert(gap<=5);
console.log(titles.length,"titles,",cards.length,"captions. No overlap. Longest gap", gap);
