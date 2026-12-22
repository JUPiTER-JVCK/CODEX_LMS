// The book's version of Apex's guided-story engine (vendor/src/web/GuidedStory.tsx, MIT). Same scenes and same look, with
// three differences that suit a page holding several labs: a story waits for the reader instead of playing by itself, only
// the scene on screen is in the document, and the arrow keys move between scenes while the player has focus.
import { useEffect, useState } from "preact/hooks";
import type { ComponentChildren } from "preact";

export interface StoryScene { key: string; title: string; caption: ComponentChildren; render: (active: boolean) => ComponentChildren }

export function GuidedStory({ scenes, controls, explain, aspect = "900 / 480", autoMs = 6500 }: {
  scenes: StoryScene[]; controls?: (scene: number) => ComponentChildren; explain?: { idea: ComponentChildren; takeaway: ComponentChildren }; aspect?: string; autoMs?: number;
}) {
  const [scene, setScene] = useState(0);
  const [playing, setPlaying] = useState(false);
  const last = scenes.length - 1;
  useEffect(() => {
    if (!playing) return;
    if (scene >= last) { setPlaying(false); return; }
    const t = setTimeout(() => setScene((s) => Math.min(last, s + 1)), autoMs);
    return () => clearTimeout(t);
  }, [playing, scene, last, autoMs]);
  const go = (s: number) => { setPlaying(false); setScene(Math.max(0, Math.min(last, s))); };
  const key = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).tagName === "INPUT") return;
    if (e.key === "ArrowRight") { go(scene + 1); e.preventDefault(); } else if (e.key === "ArrowLeft") { go(scene - 1); e.preventDefault(); }
  };
  const cur = scenes[scene];
  const live = controls?.(scene);
  return (
    <div class="story" onKeyDown={key}>
      {explain && <p class="story-idea"><span class="story-idea-lbl">The idea</span>{explain.idea}</p>}
      <div class="story-stage" style={{ aspectRatio: aspect }} role="group" aria-label={`Scene ${scene + 1} of ${scenes.length}: ${cur.title}`}>
        <div key={cur.key} class="story-scene active apx-in">{cur.render(true)}</div>
      </div>
      <div class="story-transport">
        <button type="button" class="story-nav" onClick={() => go(scene - 1)} disabled={scene === 0} aria-label="Previous scene">‹</button>
        <button type="button" class="story-play" onClick={() => { if (scene >= last) { setScene(0); setPlaying(true); } else setPlaying((p) => !p); }}>
          {scene >= last ? "↻ Replay" : playing ? "❚❚ Pause" : "▶ Play"}
        </button>
        <button type="button" class="story-nav" onClick={() => go(scene + 1)} disabled={scene === last} aria-label="Next scene">›</button>
        <div class="story-dots">
          {scenes.map((sc, i) => <button key={sc.key} type="button" class={`story-dot ${i === scene ? "on" : ""}`} onClick={() => go(i)} aria-label={`Scene ${i + 1}: ${sc.title}`} aria-current={i === scene ? "step" : undefined} title={sc.title} />)}
        </div>
      </div>
      <div class="story-caption" aria-live="polite">
        <span class="story-cap-title">{scene + 1}. {cur.title}</span>
        <span class="story-cap-body">{cur.caption}</span>
      </div>
      {live && <div class="story-live">{live}</div>}
      {explain && <details class="apx-take"><summary>Takeaway</summary><div>{explain.takeaway}</div></details>}
    </div>
  );
}
