// Original score, synthesized in Web Audio (no licensed audio): a low detuned pad under a slow low-pass LFO, a
// convolution reverb, one riser into the U_b drag and a soft impact on the end card, ducked under the voice.
// The same graph renders live (AudioContext) and offline (OfflineAudioContext) for the master mux.

export type MusicPlan = { duration: number; riserEnd: number; impactAt: number; speech: [number, number][] };

function rng(seed: number) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1; }

function noiseBuffer(ctx: BaseAudioContext, seconds: number, seed: number) {
  const b = ctx.createBuffer(1, Math.ceil(seconds * ctx.sampleRate), ctx.sampleRate);
  const r = rng(seed), d = b.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = r();
  return b;
}

function impulse(ctx: BaseAudioContext, seconds: number, decay: number) {
  const n = Math.ceil(seconds * ctx.sampleRate), b = ctx.createBuffer(2, n, ctx.sampleRate);
  for (let c = 0; c < 2; c++) {
    const r = rng(17 + c), d = b.getChannelData(c);
    for (let i = 0; i < n; i++) d[i] = r() * Math.pow(1 - i / n, decay);
  }
  return b;
}

/** Build and schedule the whole score on ctx, starting at ctx time `at`. Returns the master gain. */
export function score(ctx: BaseAudioContext, dest: AudioNode, plan: MusicPlan, at = ctx.currentTime): GainNode {
  const T = (s: number) => at + s;
  const end = plan.duration;
  const master = ctx.createGain();
  master.gain.setValueAtTime(0, T(0));
  master.gain.linearRampToValueAtTime(0.55, T(1.2));
  master.gain.setValueAtTime(0.55, T(end - 1.4));
  master.gain.linearRampToValueAtTime(0, T(end));
  master.connect(dest);

  // duck under the voice
  const duck = ctx.createGain();
  duck.gain.setValueAtTime(1, T(0));
  for (const [a, b] of plan.speech) {
    duck.gain.setTargetAtTime(0.42, T(Math.max(0, a - 0.08)), 0.04);
    duck.gain.setTargetAtTime(1, T(b + 0.05), 0.12);
  }
  duck.connect(master);

  const reverb = ctx.createConvolver();
  reverb.buffer = impulse(ctx, 3.2, 2.6);
  const wet = ctx.createGain(); wet.gain.value = 0.5;
  reverb.connect(wet).connect(duck);
  const bus = ctx.createGain(); bus.gain.value = 1;
  bus.connect(duck); bus.connect(reverb);

  // pad: A2 E3 G3 C4, two detuned saws each, under a slowly breathing low-pass
  const lp = ctx.createBiquadFilter();
  lp.type = "lowpass"; lp.frequency.value = 520; lp.Q.value = 0.8;
  const lfo = ctx.createOscillator(); lfo.frequency.value = 0.07;
  const lfoAmt = ctx.createGain(); lfoAmt.gain.value = 230;
  lfo.connect(lfoAmt).connect(lp.frequency);
  lfo.start(T(0)); lfo.stop(T(end + 0.1));
  const padGain = ctx.createGain(); padGain.gain.value = 0.11;
  lp.connect(padGain).connect(bus);
  for (const f of [110, 164.81, 196, 261.63]) {
    for (const cents of [-7, 6]) {
      const o = ctx.createOscillator();
      o.type = "sawtooth"; o.frequency.value = f; o.detune.value = cents;
      const g = ctx.createGain(); g.gain.value = 0.22;
      o.connect(g).connect(lp);
      o.start(T(0)); o.stop(T(end + 0.1));
    }
  }
  const sub = ctx.createOscillator(); sub.frequency.value = 55;
  const subG = ctx.createGain(); subG.gain.value = 0.05;
  sub.connect(subG).connect(bus); sub.start(T(0)); sub.stop(T(end + 0.1));

  // riser into the drag
  const rStart = Math.max(0.5, plan.riserEnd - 1.8);
  const rn = ctx.createBufferSource(); rn.buffer = noiseBuffer(ctx, 2.2, 5);
  const bp = ctx.createBiquadFilter(); bp.type = "bandpass"; bp.Q.value = 5;
  bp.frequency.setValueAtTime(250, T(rStart));
  bp.frequency.exponentialRampToValueAtTime(3200, T(plan.riserEnd));
  const rg = ctx.createGain();
  rg.gain.setValueAtTime(0.0001, T(rStart));
  rg.gain.exponentialRampToValueAtTime(0.16, T(plan.riserEnd - 0.02));
  rg.gain.linearRampToValueAtTime(0, T(plan.riserEnd + 0.08));
  rn.connect(bp).connect(rg).connect(bus);
  rn.start(T(rStart)); rn.stop(T(plan.riserEnd + 0.2));

  // soft impact on the end card
  const k = ctx.createOscillator(); k.type = "sine";
  k.frequency.setValueAtTime(92, T(plan.impactAt));
  k.frequency.exponentialRampToValueAtTime(38, T(plan.impactAt + 0.7));
  const kg = ctx.createGain();
  kg.gain.setValueAtTime(0.0001, T(plan.impactAt - 0.01));
  kg.gain.exponentialRampToValueAtTime(0.5, T(plan.impactAt + 0.02));
  kg.gain.exponentialRampToValueAtTime(0.0001, T(plan.impactAt + 1.3));
  k.connect(kg).connect(bus); k.start(T(plan.impactAt - 0.02)); k.stop(T(plan.impactAt + 1.4));
  const hit = ctx.createBufferSource(); hit.buffer = noiseBuffer(ctx, 0.8, 9);
  const hl = ctx.createBiquadFilter(); hl.type = "lowpass"; hl.frequency.value = 900;
  const hg = ctx.createGain();
  hg.gain.setValueAtTime(0.22, T(plan.impactAt));
  hg.gain.exponentialRampToValueAtTime(0.0001, T(plan.impactAt + 0.6));
  hit.connect(hl).connect(hg).connect(bus); hit.start(T(plan.impactAt)); hit.stop(T(plan.impactAt + 0.7));
  const shimmer = ctx.createOscillator(); shimmer.frequency.value = 659.25;
  const sg = ctx.createGain();
  sg.gain.setValueAtTime(0, T(plan.impactAt));
  sg.gain.linearRampToValueAtTime(0.025, T(plan.impactAt + 0.4));
  sg.gain.linearRampToValueAtTime(0, T(end));
  shimmer.connect(sg).connect(bus); shimmer.start(T(plan.impactAt)); shimmer.stop(T(end + 0.1));
  return master;
}

/** Offline render of the score to a 16-bit stereo WAV, returned as base64 (used by the capture script). */
export async function renderMusicWav(plan: MusicPlan, sampleRate = 44100): Promise<string> {
  const ctx = new OfflineAudioContext(2, Math.ceil(plan.duration * sampleRate), sampleRate);
  score(ctx, ctx.destination, plan, 0);
  const buf = await ctx.startRendering();
  const n = buf.length, out = new DataView(new ArrayBuffer(44 + n * 4));
  const w = (o: number, s: string) => [...s].forEach((c, i) => out.setUint8(o + i, c.charCodeAt(0)));
  w(0, "RIFF"); out.setUint32(4, 36 + n * 4, true); w(8, "WAVE"); w(12, "fmt ");
  out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 2, true); out.setUint32(24, sampleRate, true);
  out.setUint32(28, sampleRate * 4, true); out.setUint16(32, 4, true); out.setUint16(34, 16, true); w(36, "data"); out.setUint32(40, n * 4, true);
  const L = buf.getChannelData(0), R = buf.getChannelData(1);
  for (let i = 0; i < n; i++) {
    out.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i])) * 32767, true);
    out.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i])) * 32767, true);
  }
  let bin = "";
  const bytes = new Uint8Array(out.buffer);
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}
