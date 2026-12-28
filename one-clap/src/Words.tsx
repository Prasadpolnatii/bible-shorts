import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import g3 from "./g3.json";
import { inter, montserrat, oswald } from "./fonts";


import { clamp, during, easeOut, lerp, M, ramp, useTime } from "./time";
import widths from "./widths.json";

const GOLD = "#F5C736";
const IVORY = "#fff3df";
const SHADOW = "0 4px 20px rgba(0,0,0,.85), 0 2px 5px rgba(0,0,0,.75), 0 0 54px rgba(0,0,0,.55)";

/** One row of a title. `at`: when it is written (default: with the hook). */
type Row = { text: string; gold?: boolean; size?: number; at?: number };
type HookSpec = { from: number; to: number; top: number; rows: Row[]; sub: string; subAt?: number };
export const HOOKS: HookSpec[] = g3.titles;
const colourTitles: HookSpec[] = [
  ...HOOKS.filter((h) => !["LIKE", "SHARE", "SUBSCRIBE"].includes(h.rows[0].text)),
  { from: 75.36, to: 77.77, top: 810, sub: "", rows: [{ text: "SUBSCRIBE", gold: true, size: 153 }] },
];
const useTitles = () => useVideoConfig().id === "ColourWords" ? colourTitles : HOOKS;
const wide = (c: string) => ((widths as Record<string, number>)[c] ?? 0.7) - 0.012;
const widthOf = (r: Row) => { const sum = [...r.text].reduce((a, c) => a + wide(c), 0), size = Math.min(r.size ?? 170, 838 / sum); return { size, width: sum * size }; };

/** One row: a finger of light writes it; where it has just been, the letters still glow. */
const Line: React.FC<{ row: Row; t: number; hook: HookSpec }> = ({ row, t, hook }) => {
  const at = row.at ?? hook.from, { size } = widthOf(row), k = 1.25 * easeOut(t, at - 0.02, at + Math.min(.34,(hook.to-at)*.28), 1.8), out = ramp(t, hook.to - 0.18, hook.to - 0.01), hot = Math.exp(-Math.max(0, t - at) * 4.2) * ramp(t, at - 0.02, at + 0.05);
  const face = row.gold ? "linear-gradient(176deg, #fff1b8 6%, #f7cd49 46%, #d3930f 94%)" : "linear-gradient(176deg, #ffffff 10%, #f7f2e8 52%, #d3c6ad 94%)", mask = `linear-gradient(97deg, #000 ${(k * 100 - 12).toFixed(1)}%, transparent ${(k * 100).toFixed(1)}%)`;
  const text: React.CSSProperties = { whiteSpace: "pre", fontFamily: montserrat, fontWeight: 900, fontSize: size, lineHeight: 1.06, height: size * 0.98, letterSpacing: size * -0.012 };
  return (
    <div style={{ position: "relative", opacity: 1 - out, translate: `0 ${-14 * out}px`, filter: "drop-shadow(0 0 1px rgba(60,36,4,.8)) drop-shadow(0 3px 0 rgba(50,30,4,.55)) drop-shadow(0 7px 10px rgba(0,0,0,.62)) drop-shadow(0 0 30px rgba(0,0,0,.5))", maskImage: mask, WebkitMaskImage: mask }}>
      <div style={{ ...text, background: face, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{row.text}</div>
      <div style={{ ...text, position: "absolute", left: 0, top: 0, color: "#fff8e0", opacity: hot, textShadow: "0 0 18px #ffd765, 0 0 44px #ffae2b, 0 0 90px rgba(255,150,20,.8)" }}>{row.text}</div>
    </div>
  );
};

/** The line a finger draws under a title. */
const Stroke: React.FC<{ width: number; drawn: number; gone: number }> = ({ width, drawn, gone }) => (
  <svg width={width} height={26} viewBox={`0 0 ${width} 26`} style={{ marginTop: 2, overflow: "visible", opacity: 1 - gone, filter: "drop-shadow(0 3px 5px rgba(0,0,0,.6))" }}>
    <path d={`M 4 14 C ${width * 0.25} 5, ${width * 0.42} 19, ${width * 0.62} 11 S ${width * 0.9} 9, ${width - 4} 15`} fill="none" stroke="#7c4f06" strokeWidth={11} strokeLinecap="round" pathLength={1} strokeDasharray={`${drawn} 2`} opacity={0.7} />
    <path d={`M 4 12 C ${width * 0.25} 3, ${width * 0.42} 17, ${width * 0.62} 9 S ${width * 0.9} 7, ${width - 4} 13`} fill="none" stroke="#f7c948" strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={`${drawn} 2`} />
  </svg>
);

const Hook: React.FC = () => {
  const t = useTime(), h = useTitles().find((x) => t >= x.from && t < x.to);
  if (!h) return null;
  const sub = h.subAt ?? h.from + .035, last = h.rows[h.rows.length - 1], at = last.at ?? h.from;
  return (
    <div style={{ position: "absolute", top: h.top, left: 0, right: h.top === 810 ? 0 : 70, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      {h.rows.map((r) => <Line key={r.text} row={r} t={t} hook={h} />)}
      <Stroke width={widthOf(last).width * 0.97} drawn={easeOut(t, at + 0.1, at + 0.6, 1.6)} gone={ramp(t, h.to - 0.18, h.to - 0.01)} />
      {h.sub ? <div style={{ fontFamily: inter, fontWeight: 750, fontSize: 49, marginTop: 2, color: IVORY, textShadow: SHADOW, whiteSpace: "nowrap", opacity: ramp(t, sub, sub + 0.085) * (1 - ramp(t, h.to - 0.16, h.to - 0.02)) }}>{h.sub}</div> : null}
    </div>
  );
};

const CARDS = g3.cards;
const captionTop = (t: number) => (t >= M.dawn && t < M.emperor) || (t >= M.wake && t < M.ride) || t > M.today ? 192 : 1260;

/** The narration, a card at a time and a word at a time. Times come from audio/voice.py. */
const Captions: React.FC = () => {
  const t = useTime(), card = CARDS.find((c) => t >= c.from && t < c.to);
  if (!card) return null;
  return (
    <AbsoluteFill style={{ top: captionTop(card.from), height: 260, alignItems: "center", justifyContent: "center", opacity: 1 - ramp(t, card.to - 0.055, card.to) }}>
      <div style={{ width: 868, marginRight: 56, textAlign: "center", textWrap: "balance", fontFamily: montserrat, fontWeight: 850, fontSize: 92, lineHeight: 1.08, letterSpacing: -2, color: "white", textShadow: SHADOW }}>
        {card.words.map((w, i) => {
          const k = easeOut(t, w.at - 0.03, w.at + 0.095);
          return (
            <React.Fragment key={i}>
              {i ? " " : null}
              <span style={{ display: "inline-block", color: w.gold ? GOLD : undefined, opacity: clamp(k * 1.6), translate: `0 ${(1 - k) * 20}px`, scale: String(lerp(0.88, 1, k)) }}>{w.text}</span>
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Bright scenes: a dark band behind the caption would be seen there. */
const BRIGHT = [[M.jewel,M.shot],[M.dawn,M.end]];
/** Darkens the picture just enough behind the words. */
const Veil: React.FC = () => {
  const t = useTime(), bright = Math.max(...BRIGHT.map(([a, b]) => during(t, a, b, 0.1, 0.1))), low = Math.max(0, ...CARDS.map((c) => during(t, c.from - 0.05, c.to, 0.2, 0.2))) * (1 - 0.45 * bright), h = useTitles().find((x) => t >= x.from - 0.1 && t < x.to), k = h ? ramp(t, h.from - 0.1, h.from + .0355) * (1 - ramp(t, h.to - 0.2, h.to)) * (1 - 0.25 * bright) : 0, mid = h ? (((h.top ?? 170) + 90 * h.rows.length + 60) / 1920) * 100 : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(10,8,6,0) 58%, rgba(10,8,6,${0.4 * low}) 70%, rgba(10,8,6,${0.46 * low}) 80%, rgba(10,8,6,${0.1 * low}) 94%, rgba(10,8,6,0) 100%)` }} />
      {h ? <AbsoluteFill style={{ background: `radial-gradient(130% 21% at 50% ${mid}%, rgba(10,8,6,${0.52 * k}) 0%, rgba(10,8,6,${0.38 * k}) 45%, rgba(10,8,6,0) 100%)` }} /> : null}
    </AbsoluteFill>
  );
};

/** Channel mark, bottom right. */
const Watermark: React.FC = () => <div style={{ position: "absolute", right: 56, bottom: 62, fontFamily: oswald, fontWeight: 500, fontSize: 34, color: "#fff6e4", opacity: 0.6, textShadow: "0 2px 10px rgba(0,0,0,.6)" }}>@CalledtoServe</div>;

export const Words: React.FC = () => {
  const colour = useVideoConfig().id === "ColourWords";
  return useTime() < M.clap ? null : (
  <AbsoluteFill>
    <Veil />

    <Hook />
    <Captions />
    {!colour && <Watermark />}
  </AbsoluteFill>
);
};
