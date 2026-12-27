// Every asset is a function (opts) => { w, h, svg } drawn in its own box.
// The engine places it with its bottom-centre at (x, y) on the 1080x1920 stage.
// Keep shapes flat and simple: the paper-cut look comes from layering + soft cast shadows.

(function () {
  // Small seeded PRNG so "random" shapes are identical on every render.
  function rng(seed) {
    let s = (seed * 9301 + 49297) % 233280 || 1;
    return () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  }

  const P = {
    paper: "#f3e9d7", ink: "#2b2118", cream: "#fbf4e6",
    red: "#c8553d", orange: "#e8913a", mustard: "#e7b74a",
    teal: "#2f7f7a", blue: "#3b6ea8", sky: "#9fd0dc", navy: "#1f2f4a",
    green: "#5f9a4b", darkgreen: "#3e6e3a", leaf: "#7fb35a",
    brown: "#8a5a3b", wood: "#b07a4f", darkwood: "#6e452c", skin: "#d9a066", skin2: "#a86b3c",
    white: "#ffffff", grey: "#8c8478",
  };

  const SKIES = {
    dawn:  ["#f6c9a0", "#f3e2c2", "#f9d9a8"],
    day:   ["#8fc9d9", "#cfe8e6", "#f3e9d7"],
    dusk:  ["#3f4f7a", "#c7708a", "#f2b07a"],
    night: ["#121a33", "#24345a", "#3b4d78"],
    paper: ["#f3e9d7", "#f3e9d7", "#efe2cb"],
  };

  function wobblyTop(width, baseY, amp, seed, bumps) {
    const r = rng(seed);
    const pts = [];
    const n = bumps || 7;
    for (let i = 0; i <= n; i++) {
      const x = (i / n) * width;
      const y = baseY - amp * (0.4 + r() * 0.6);
      pts.push([x, y]);
    }
    let d = `M0 ${baseY + 400} L0 ${pts[0][1]}`;
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
      const cx = (x0 + x1) / 2;
      d += ` C${cx} ${y0} ${cx} ${y1} ${x1} ${y1}`;
    }
    return d + ` L${width} ${baseY + 400} Z`;
  }

  const A = {};

  // ---------- backgrounds (full width, placed by the engine) ----------
  A.hills = ({ color = P.green, amp = 140, seed = 1, height = 700 } = {}) => {
    const w = 1800;
    return { w, h: height, svg: `<path d="${wobblyTop(w, 300, amp, seed)}" fill="${color}"/>` };
  };

  A.river = ({ color = P.blue, height = 260 } = {}) => {
    const w = 1800;
    let waves = "";
    for (let i = 0; i < 9; i++) {
      const x = 80 + i * 200, y = 60 + (i % 3) * 60;
      waves += `<path d="M${x} ${y} q30 -16 60 0 t60 0" stroke="${P.cream}" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/>`;
    }
    return { w, h: height, svg: `<rect width="${w}" height="${height}" fill="${color}"/>${waves}` };
  };

  A.ground = ({ color = P.wood, height = 420 } = {}) => {
    const w = 1800;
    let planks = "";
    for (let i = 1; i < 6; i++) planks += `<rect x="0" y="${i * 70}" width="${w}" height="5" fill="${P.darkwood}" opacity=".25"/>`;
    return { w, h: height, svg: `<rect width="${w}" height="${height}" fill="${color}"/>${planks}` };
  };

  A.wall = ({ color = "#e9d2ae", height = 1500 } = {}) => {
    const w = 1800;
    return { w, h: height, svg: `<rect width="${w}" height="${height}" fill="${color}"/><rect y="${height - 40}" width="${w}" height="40" fill="${P.darkwood}" opacity=".35"/>` };
  };

  // ---------- scenery ----------
  A.sun = ({ color = "#f7d36b", r = 110 } = {}) => ({
    w: r * 2, h: r * 2, svg: `<circle cx="${r}" cy="${r}" r="${r}" fill="${color}"/>`,
  });
  A.moon = ({ r = 80 } = {}) => ({
    w: r * 2, h: r * 2,
    svg: `<circle cx="${r}" cy="${r}" r="${r}" fill="#f4ecd0"/><circle cx="${r * 1.45}" cy="${r * 0.7}" r="${r * 0.9}" fill="#24345a"/>`,
  });
  A.cloud = ({ color = P.cream } = {}) => ({
    w: 300, h: 120,
    svg: `<path d="M30 110 Q0 110 10 80 Q20 50 60 60 Q70 15 120 25 Q160 0 190 40 Q240 25 255 65 Q300 70 285 105 Z" fill="${color}"/>`,
  });
  A.tree = ({ color = P.darkgreen, trunk = P.brown, size = 1 } = {}) => ({
    w: 220 * size, h: 380 * size,
    svg: `<g transform="scale(${size})"><rect x="98" y="230" width="24" height="150" rx="8" fill="${trunk}"/>
      <ellipse cx="110" cy="150" rx="105" ry="140" fill="${color}"/>
      <ellipse cx="80" cy="120" rx="40" ry="55" fill="#ffffff" opacity=".08"/></g>`,
  });
  A.palm = ({ size = 1 } = {}) => ({
    w: 300 * size, h: 460 * size,
    svg: `<g transform="scale(${size})"><path d="M150 460 Q140 300 165 120" stroke="${P.brown}" stroke-width="22" fill="none" stroke-linecap="round"/>
      ${[-70, -30, 10, 50, 90, 140].map(a => `<path d="M165 120 q${Math.cos(a * Math.PI / 180) * 90} ${-40 + Math.sin(a * Math.PI / 180) * 60} ${Math.cos(a * Math.PI / 180) * 150} ${Math.sin(a * Math.PI / 180) * 110}" stroke="${P.darkgreen}" stroke-width="26" fill="none" stroke-linecap="round"/>`).join("")}</g>`,
  });
  A.house = ({ color = P.orange, roof = P.red, size = 1 } = {}) => ({
    w: 260 * size, h: 260 * size,
    svg: `<g transform="scale(${size})"><rect x="25" y="110" width="210" height="150" fill="${color}"/>
      <path d="M5 120 L130 20 L255 120 Z" fill="${roof}"/>
      <rect x="105" y="170" width="50" height="90" fill="${P.darkwood}"/>
      <rect x="45" y="150" width="40" height="40" fill="${P.cream}"/><rect x="175" y="150" width="40" height="40" fill="${P.cream}"/></g>`,
  });
  A.colonial = ({ color = "#efe1c4", trim = P.red, size = 1, label = "" } = {}) => {
    let arches = "";
    for (let i = 0; i < 5; i++) arches += `<path d="M${70 + i * 110} 400 v-110 a40 40 0 0 1 80 0 v110 Z" fill="${P.darkwood}" opacity=".75"/>`;
    return {
      w: 660 * size, h: 460 * size,
      svg: `<g transform="scale(${size})"><rect x="20" y="120" width="620" height="340" fill="${color}"/>
        <rect x="0" y="95" width="660" height="40" fill="${trim}"/>
        <path d="M230 95 L330 20 L430 95 Z" fill="${trim}"/>${arches}
        <rect x="20" y="420" width="620" height="40" fill="${P.grey}" opacity=".35"/>
        ${label ? `<text x="330" y="78" font-family="Inter, sans-serif" font-weight="800" font-size="30" text-anchor="middle" fill="${P.cream}">${label}</text>` : ""}</g>`,
    };
  };
  A.boat = ({ color = P.brown, sail = P.cream, size = 1 } = {}) => ({
    w: 340 * size, h: 300 * size,
    svg: `<g transform="scale(${size})"><path d="M10 230 L330 230 L280 290 L60 290 Z" fill="${color}"/>
      <rect x="165" y="40" width="10" height="195" fill="${P.darkwood}"/>
      <path d="M180 50 L300 210 L180 210 Z" fill="${sail}"/><path d="M160 80 L70 210 L160 210 Z" fill="${sail}" opacity=".85"/></g>`,
  });

  // ---------- characters ----------
  // pose: stand | write | point | think | cheer
  A.person = ({ coat = P.blue, skin = P.skin, hair = P.ink, hat = "none", pose = "stand", size = 1, flip = false } = {}) => {
    const arms = {
      stand: `<path d="M70 190 L50 300" /><path d="M150 190 L170 300" />`,
      write: `<path d="M70 190 L60 290" /><path d="M150 190 L215 250 L250 238" />`,
      point: `<path d="M70 190 L50 300" /><path d="M150 190 L260 140" />`,
      think: `<path d="M70 190 L50 300" /><path d="M150 190 L165 250 L120 135" />`,
      cheer: `<path d="M70 190 L20 90" /><path d="M150 190 L200 90" />`,
    }[pose] || "";
    const hats = {
      none: "",
      tricorn: `<path d="M55 58 Q110 0 165 58 Q110 40 55 58 Z" fill="${P.ink}"/><rect x="62" y="52" width="96" height="12" rx="6" fill="${P.ink}"/>`,
      topi: `<path d="M68 62 Q110 20 152 62 Z" fill="${P.cream}"/>`,
      turban: `<ellipse cx="110" cy="58" rx="52" ry="30" fill="${P.mustard}"/><path d="M70 60 Q110 40 150 60" stroke="${P.orange}" stroke-width="8" fill="none"/>`,
    }[hat] || "";
    return {
      w: 280 * size, h: 470 * size,
      svg: `<g transform="scale(${size}) ${flip ? "translate(220 0) scale(-1 1)" : ""}">
        <g stroke="${coat}" stroke-width="30" stroke-linecap="round" fill="none">${arms}</g>
        <rect x="60" y="165" width="100" height="190" rx="40" fill="${coat}"/>
        <rect x="80" y="345" width="24" height="125" rx="12" fill="${P.ink}"/><rect x="116" y="345" width="24" height="125" rx="12" fill="${P.ink}"/>
        <rect x="98" y="135" width="24" height="40" fill="${skin}"/>
        <circle cx="110" cy="100" r="52" fill="${skin}"/>
        <path d="M58 98 Q60 40 110 44 Q162 40 162 98 Q150 66 110 66 Q70 66 58 98 Z" fill="${hair}"/>
        <circle cx="92" cy="104" r="6" fill="${P.ink}"/><circle cx="128" cy="104" r="6" fill="${P.ink}"/>
        <path d="M96 126 Q110 136 124 126" stroke="${P.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
        ${hats}</g>`,
    };
  };

  // ---------- props ----------
  A.desk = ({ size = 1 } = {}) => ({
    w: 520 * size, h: 300 * size,
    svg: `<g transform="scale(${size})"><rect x="0" y="40" width="520" height="40" rx="8" fill="${P.darkwood}"/>
      <rect x="30" y="80" width="30" height="220" fill="${P.darkwood}"/><rect x="460" y="80" width="30" height="220" fill="${P.darkwood}"/>
      <rect x="150" y="10" width="200" height="34" fill="${P.cream}" transform="rotate(-4 250 27)"/>
      <path d="M380 40 L430 -40" stroke="${P.cream}" stroke-width="10" stroke-linecap="round"/>
      <rect x="400" y="22" width="34" height="22" rx="4" fill="${P.ink}"/></g>`,
  });
  A.typecase = ({ filled = false, size = 1 } = {}) => {
    let cells = "";
    const letters = "กขคงจฉชซดตถทธนบปผฝพฟมยรลวสหอ";
    let k = 0;
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
      const x = 30 + c * 95, y = 30 + r * 85;
      cells += `<rect x="${x}" y="${y}" width="80" height="70" rx="6" fill="${P.darkwood}" opacity=".55"/>`;
      if (filled) cells += `<text x="${x + 40}" y="${y + 52}" font-family="Thai, sans-serif" font-weight="700" font-size="44" text-anchor="middle" fill="${P.cream}">${letters[k++ % letters.length]}</text>`;
    }
    return { w: 620 * size, h: 400 * size, svg: `<g transform="scale(${size})"><rect width="620" height="400" rx="16" fill="${P.wood}"/>${cells}</g>` };
  };
  A.block = ({ letter = "ก", color = P.wood, size = 1 } = {}) => ({
    w: 170 * size, h: 190 * size,
    svg: `<g transform="scale(${size})"><rect x="10" y="30" width="150" height="150" rx="14" fill="${P.darkwood}"/>
      <rect x="0" y="10" width="150" height="150" rx="14" fill="${color}"/>
      <text x="75" y="118" font-family="Thai, sans-serif" font-weight="700" font-size="104" text-anchor="middle" fill="${P.ink}">${letter}</text></g>`,
  });
  A.press = ({ size = 1 } = {}) => ({
    w: 520 * size, h: 720 * size,
    svg: `<g transform="scale(${size})">
      <rect x="40" y="0" width="60" height="720" fill="${P.darkwood}"/><rect x="420" y="0" width="60" height="720" fill="${P.darkwood}"/>
      <rect x="20" y="0" width="480" height="80" rx="10" fill="${P.wood}"/>
      <rect x="235" y="80" width="50" height="180" fill="${P.grey}"/>
      <rect x="130" y="250" width="260" height="60" rx="8" fill="${P.wood}"/>
      <rect x="20" y="430" width="480" height="60" rx="10" fill="${P.wood}"/>
      <rect x="140" y="400" width="240" height="32" fill="${P.cream}"/>
      <rect x="20" y="660" width="480" height="60" rx="10" fill="${P.wood}"/></g>`,
  });
  A.handle = ({ size = 1 } = {}) => ({
    w: 300 * size, h: 40 * size,
    svg: `<g transform="scale(${size})"><rect x="0" y="10" width="300" height="20" rx="10" fill="${P.darkwood}"/><circle cx="290" cy="20" r="20" fill="${P.red}"/></g>`,
  });
  A.book = ({ title = "", subtitle = "", color = P.red, size = 1, titleSize = 28 } = {}) => ({
    w: 420 * size, h: 540 * size,
    svg: `<g transform="scale(${size})"><rect x="16" y="16" width="400" height="520" rx="12" fill="${P.darkwood}"/>
      <rect x="0" y="0" width="400" height="520" rx="12" fill="${color}"/>
      <rect x="0" y="0" width="34" height="520" fill="#000" opacity=".15"/>
      <rect x="70" y="80" width="290" height="250" rx="8" fill="${P.cream}"/>
      <foreignObject x="80" y="95" width="270" height="230"><div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Thai,sans-serif;font-weight:800;font-size:${titleSize}px;line-height:1.15;color:${P.ink};text-align:center">${title}<div style="font-weight:600;font-size:22px;margin-top:14px">${subtitle}</div></div></foreignObject></g>`,
  });
  A.question = ({ color = P.red, size = 1 } = {}) => ({
    w: 180 * size, h: 260 * size,
    svg: `<g transform="scale(${size})"><text x="90" y="230" font-family="Inter, sans-serif" font-weight="800" font-size="280" text-anchor="middle" fill="${color}">?</text></g>`,
  });
  A.sparkle = ({ color = P.mustard, size = 1 } = {}) => ({
    w: 140 * size, h: 140 * size,
    svg: `<g transform="scale(${size})"><path d="M70 0 L84 56 L140 70 L84 84 L70 140 L56 84 L0 70 L56 56 Z" fill="${color}"/></g>`,
  });
  A.label = ({ text = "", color = P.ink, bg = P.cream, font = 56, pad = 28 } = {}) => {
    const w = Math.max(200, text.length * font * 0.62 + pad * 2), h = font * 1.7;
    return {
      w, h,
      svg: `<rect width="${w}" height="${h}" rx="${h / 2}" fill="${bg}"/><text x="${w / 2}" y="${h * 0.66}" font-family="Thai, sans-serif" font-weight="700" font-size="${font}" text-anchor="middle" fill="${color}">${text}</text>`,
    };
  };

  window.PAPERCUT = { assets: A, palette: P, skies: SKIES };
})();
