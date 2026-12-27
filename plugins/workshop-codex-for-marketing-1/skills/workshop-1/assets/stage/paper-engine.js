// window.STORY (from story.js) + window.PAPERCUT.assets  →  window.__render(t) draws frame at time t (seconds).
// Nothing depends on wall-clock time, so every frame renders identically every time.

(function () {
  const { assets: A, palette: P, skies: SKIES } = window.PAPERCUT;
  const S = window.STORY;
  const W = S.width || 1080, H = S.height || 1920;
  const FULL_WIDTH = new Set(["hills", "river", "ground", "wall"]);

  // ---------- easing ----------
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = {
    inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    out: t => 1 - Math.pow(1 - t, 3),
    back: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    bounce: t => {
      const n1 = 7.5625, d1 = 2.75;
      if (t < 1 / d1) return n1 * t * t;
      if (t < 2 / d1) return n1 * (t -= 1.5 / d1) * t + 0.75;
      if (t < 2.5 / d1) return n1 * (t -= 2.25 / d1) * t + 0.9375;
      return n1 * (t -= 2.625 / d1) * t + 0.984375;
    },
  };

  // ---------- timeline ----------
  const shots = S.shots;
  const starts = [];
  let total = 0;
  shots.forEach(s => { starts.push(total); total += s.dur; });
  window.__duration = total;
  window.__fps = S.fps || 30;
  // Expose shot boundaries and element entrances for the audio script.
  window.__cues = () => {
    const cues = [];
    shots.forEach((s, i) => {
      cues.push({ t: starts[i], type: "shot" });
      (s.layers || []).forEach(l => l.in && ["pop", "drop", "stamp"].includes(l.in.type) &&
        cues.push({ t: starts[i] + (l.in.at || 0) + (l.in.type === "drop" ? (l.in.dur || 0.6) * 0.6 : 0.05), type: l.in.type }));
      (s.layers || []).forEach(l => l.loop && l.loop.type === "stamp" &&
        [0, 1, 2, 3, 4, 5].forEach(k => { const tt = (l.loop.start || 0) + k * (l.loop.period || 1.2) + (l.loop.period || 1.2) * 0.5; if (tt < s.dur) cues.push({ t: starts[i] + tt, type: "thud" }); }));
    });
    return cues;
  };

  // ---------- stage ----------
  const stage = document.getElementById("stage");
  stage.style.width = W + "px";
  stage.style.height = H + "px";
  const built = new Map();

  function svgEl(asset) {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${asset.w}" height="${asset.h}" viewBox="0 0 ${asset.w} ${asset.h}" overflow="visible">${asset.svg}</svg>`;
  }

  function parseCaption(text) {
    // *word* → accent. Words split on spaces.
    return text.split(/\s+/).filter(Boolean).map(w => {
      const accent = /^\*.*\*[।,.!?]*$/.test(w);
      return { text: w.replace(/\*/g, ""), accent };
    });
  }

  function build(i) {
    if (built.has(i)) return built.get(i);
    const s = shots[i];
    const root = document.createElement("div");
    root.className = "shot";
    const sky = SKIES[s.sky || "day"] || SKIES.day;
    root.style.background = `linear-gradient(180deg, ${sky[0]} 0%, ${sky[1]} 55%, ${sky[2]} 100%)`;

    const els = (s.layers || []).map((l, k) => {
      const fn = A[l.asset];
      if (!fn) throw new Error(`Unknown asset "${l.asset}" in shot ${i + 1}`);
      const a = fn(l.opts || {});
      const d = document.createElement("div");
      d.className = "el" + (l.shadow === false ? "" : " cut");
      d.style.width = a.w + "px";
      d.style.height = a.h + "px";
      d.style.zIndex = String(l.z ?? Math.round((l.depth ?? 0.5) * 100) + k);
      d.innerHTML = svgEl(a);
      root.appendChild(d);
      return { l, a, d, full: FULL_WIDTH.has(l.asset) };
    });

    let cap = null, words = [];
    if (s.caption) {
      cap = document.createElement("div");
      cap.className = "caption" + (s.captionStyle ? " " + s.captionStyle : "");
      if (S.lang) cap.lang = S.lang;
      words = parseCaption(s.caption).map(w => {
        const sp = document.createElement("span");
        sp.className = "w" + (w.accent ? " accent" : "");
        sp.textContent = w.text;
        cap.appendChild(sp);
        cap.appendChild(document.createTextNode(" "));
        return sp;
      });
      root.appendChild(cap);
    }
    stage.appendChild(root);
    const obj = { root, els, cap, words };
    built.set(i, obj);
    return obj;
  }

  function camAt(s, p) {
    const c = s.camera || {};
    const from = Object.assign({ x: 0, y: 0, zoom: 1 }, c.from);
    const to = Object.assign({}, from, c.to);
    const e = ease.inOut(p);
    return { x: lerp(from.x, to.x, e), y: lerp(from.y, to.y, e), zoom: lerp(from.zoom, to.zoom, e) };
  }

  function drawShot(i, lt) {
    const s = shots[i];
    const o = build(i);
    const p = clamp(lt / s.dur);
    const cam = camAt(s, p);

    // dip-through-paper transition
    const fadeIn = s.noFadeIn ? 1 : clamp(lt / 0.28);
    const fadeOut = i === shots.length - 1 ? 1 : clamp((s.dur - lt) / 0.22);
    o.root.style.opacity = String(Math.min(fadeIn, fadeOut));
    o.root.style.display = "block";

    for (const { l, a, d, full } of o.els) {
      const depth = l.depth ?? 0.5;
      const zoom = 1 + (cam.zoom - 1) * (0.25 + 0.75 * depth);
      let x = full ? W / 2 : (l.x ?? W / 2);
      let y = l.y ?? H;
      let scale = l.scale ?? 1, rot = l.rotate ?? 0, op = l.opacity ?? 1;

      // entrance
      if (l.in) {
        const at = l.in.at || 0, dur = l.in.dur || 0.6;
        const t = clamp((lt - at) / dur);
        switch (l.in.type) {
          case "pop": scale *= t <= 0 ? 0 : ease.back(t); op *= t > 0 ? 1 : 0; break;
          case "rise": y += (1 - ease.out(t)) * 160; op *= ease.out(t); break;
          case "drop": y -= (1 - ease.bounce(t)) * 700; op *= t > 0 ? 1 : 0; break;
          case "slide-l": x -= (1 - ease.out(t)) * 700; break;
          case "slide-r": x += (1 - ease.out(t)) * 700; break;
          case "fade": op *= ease.out(t); break;
          case "grow": scale *= ease.out(t); op *= t > 0 ? 1 : 0; break;
        }
      }
      // loops
      if (l.loop) {
        const sp = l.loop.speed || 1, amp = l.loop.amp ?? 1;
        const lt2 = Math.max(0, lt - (l.loop.start || 0));
        switch (l.loop.type) {
          case "bob": y += Math.sin(lt2 * 4 * sp) * 8 * amp; break;
          case "float": y += Math.sin(lt2 * 1.6 * sp) * 14 * amp; x += Math.cos(lt2 * 1.1 * sp) * 6 * amp; break;
          case "sway": rot += Math.sin(lt2 * 2 * sp) * 3 * amp; break;
          case "drift": x += lt2 * 22 * sp; break;
          case "write": rot += Math.sin(lt2 * 14 * sp) * 2 * amp; break;
          case "stamp": {
            const per = l.loop.period || 1.2, ph = (lt2 % per) / per;
            y += (ph < 0.5 ? ease.inOut(ph * 2) : 1 - ease.out((ph - 0.5) * 2)) * 90 * amp;
            break;
          }
          case "pulse": scale *= 1 + Math.sin(lt2 * 5 * sp) * 0.04 * amp; break;
          case "spin": rot += lt2 * 90 * sp; break;
        }
      }
      const sx = W / 2 + (x - W / 2 - cam.x * depth) * zoom;
      const sy = H / 2 + (y - H / 2 - cam.y * depth) * zoom;
      const flip = l.flip ? " scaleX(-1)" : "";
      d.style.transform = `translate(${sx - a.w / 2}px, ${sy - a.h}px) scale(${scale * zoom}) rotate(${rot}deg)${flip}`;
      d.style.opacity = String(clamp(op));
    }

    // caption: words appear one by one
    if (o.cap) {
      const at = s.captionAt ?? 0.25;
      const n = o.words.length;
      const per = Math.min(0.32, (s.dur * 0.55) / Math.max(1, n));
      o.words.forEach((w, k) => {
        const t = clamp((lt - at - k * per) / 0.18);
        w.style.opacity = String(t);
        w.style.transform = `translateY(${(1 - ease.out(t)) * 24}px)`;
      });
      o.cap.style.opacity = lt >= at ? "1" : "0";
    }
  }

  window.__render = function (t) {
    t = clamp(t, 0, total - 1e-6);
    let i = starts.length - 1;
    while (i > 0 && starts[i] > t) i--;
    for (const [k, o] of built) if (k !== i) o.root.style.display = "none";
    drawShot(i, t - starts[i]);
    return i;
  };

  // Preview mode: play in real time when opened directly in a browser.
  window.__ready = document.fonts.ready.then(() => {
    shots.forEach((_, i) => build(i));
    window.__render(0);
    if (!location.search.includes("render")) {
      const t0 = performance.now();
      const loop = () => { window.__render(((performance.now() - t0) / 1000) % total); requestAnimationFrame(loop); };
      requestAnimationFrame(loop);
    }
    return true;
  });
})();
