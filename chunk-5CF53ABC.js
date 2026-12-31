import{p as u,q as b}from"./chunk-1398E23B.js";var S=new Set(["the","and","for","with","from","that","this","they","them","there","these","those","which","what","when","where","how","does","have","has","was","were","are","is","be","been","into","than","then","also","all","any","one","two","more","most","can","may","will","would","could","should","must","not","its","their","his","her","about","over","under","such","only","other","some","each","both","same","after","before","during","between","within","while","because","against","again","here"]);function l(e){return(e.toLowerCase().match(/[a-z][a-z-]{3,}/g)||[]).filter(t=>!S.has(t))}// Slide retrieval: BM25 over the lecture's own slides. The old score was the
// share of the question's words a slide happened to contain, which put a slide
// titled "Anatomy of Pituitary Gland" on the question "which of these is not an
// endocrine gland": both shared "glands". BM25 weighs a word by how rare it is
// in this lecture, so the words that tell two slides apart decide the ranking.
// The slide's cover/objectives/reference header is cut before scoring but the
// rest of the slide is kept - the overview slide is often the one that answers
// "which of these is not...".
function __slideBody(text) {
  // Split on the delimiters themselves: a lookbehind split would break older iPhones at parse time.
  let lines = String(text || "").split(/[.;\u2022\n]+/), keep = [];
  for (let i = 0; i < lines.length; i += 1) {
    let line = lines[i];
    if (/\b(objectives|outline|references|contents|intended learning|ilos)\b/i.test(line)) continue;
    if (/\b(faculty of medicine|department|prepared by|presented by|in block erd|block erd 313)\b/i.test(line)) continue;
    if (/^\s*\d*\s*lecture\s*\d+/i.test(line)) continue;
    if (/\b(self[- ]assessment|choose the correct answer|select one|mcq)\b/i.test(line)) continue;
    keep.push(line);
  }
  return keep.join(" ").trim();
}
// The question's own words weigh 1; an option that is not the key weighs 0.35,
// enough for "which of these is not" where the answer is the odd one out and
// the other options are the ones the slide lists.
function __queryWeights(e) {
  let key = typeof e.c == "number" && e.c >= 0 && e.o && e.o[e.c] ? e.o[e.c] : "",
    main = l([e.prompt, e.name || "", e.term || "", ...(e.details || []), key].join(" ")),
    others = l((e.o || []).join(" ")),
    w = new Map();
  main.forEach((t) => w.set(t, 1));
  // The answer's own words, where the options do not share them: the one signal that a slide
  // is about this question rather than about the same organ.
  k(e).forEach((t) => w.set(t, 2.5));
  others.forEach((t) => { if (!w.has(t)) w.set(t, 0.35); });
  return w;
}
function d(e, t = {}) {
  let slides = b[e.p] || [], W = __queryWeights(e), docs = [];
  for (let i = 0; i < slides.length; i += 1) {
    let raw = (slides[i].text || "").trim(), body = __slideBody(raw);
    if (body.length <= 40) continue;
    docs.push({ slide: i + 1, text: raw, tokens: l(body) });
  }
  if (!docs.length || !W.size) return [];
  let N = docs.length, total = 0;
  docs.forEach((doc) => { total += doc.tokens.length; });
  let avgdl = Math.max(1, total / N), df = new Map();
  docs.forEach((doc) => {
    new Set(doc.tokens).forEach((w) => { if (W.has(w)) df.set(w, (df.get(w) || 0) + 1); });
  });
  let idf = new Map(), ceiling = 0;
  W.forEach((weight, w) => {
    let n = df.get(w) || 0, v = Math.log(1 + (N - n + 0.5) / (n + 0.5));
    idf.set(w, v);
    ceiling += weight * v;
  });
  ceiling = Math.max(1e-6, ceiling) * 2.2;
  let out = docs.map((doc) => {
    let tf = new Map(), score = 0, contrib = [];
    doc.tokens.forEach((w) => { if (W.has(w)) tf.set(w, (tf.get(w) || 0) + 1); });
    let dl = Math.max(1, doc.tokens.length);
    tf.forEach((f, w) => {
      let v = W.get(w) * idf.get(w) * (f * 2.2) / (f + 1.2 * (0.25 + 0.75 * dl / avgdl));
      score += v;
      contrib.push([w, v]);
    });
    contrib.sort((x, y) => y[1] - x[1]);
    return { slide: doc.slide, text: doc.text, hit: (100 * score) / ceiling, terms: contrib.length, why: contrib.slice(0, 3).map((p) => p[0]) };
  });
  out = out.filter((r) => r.hit >= (t.threshold != null ? t.threshold : 0) && r.terms >= (t.minHits != null ? t.minHits : 1));
  out.sort((x, y) => y.hit - x.hit);
  return out;
}
function k(e){let t=e.o&&typeof e.c=="number"&&e.c>=0&&e.o[e.c]||"";if(!t)return new Set;let s=(e.o||[]).filter((i,a)=>a!==e.c).join(" "),o=new Set(l(s));return new Set(l(t).filter(i=>!o.has(i)&&i.length>=5))}function O(e) {
  // A citation is a claim that this slide says this. Half the old matches were a slide about the
  // same organ, so the bar is now the answer's own word: it has to be on the slide, and on no more
  // than two slides of the deck, or the block shows nothing at all.
  let ranked = d(e);
  if (!ranked.length) return [];
  let anchors = k(e);
  if (!anchors.size) return [];
  let df = new Map();
  ranked.forEach((r) => {
    new Set(l(__slideBody(r.text))).forEach((w) => {
      if (anchors.has(w)) df.set(w, (df.get(w) || 0) + 1);
    });
  });
  let rare = new Set(Array.from(anchors).filter((w) => (df.get(w) || 0) >= 1 && (df.get(w) || 0) <= 2));
  if (!rare.size) return [];
  let pool = ranked.filter((r) => {
    let toks = new Set(l(__slideBody(r.text)));
    return Array.from(rare).some((w) => toks.has(w));
  });
  if (!pool.length) return [];
  let top = pool[0];
  if (top.hit < 15 || top.terms < 2) return [];
  return pool
    .filter((r) => r.hit >= Math.max(15, top.hit * 0.6))
    .slice(0, 2)
    .map((r) => ({ slide: r.slide, text: r.text, hit: Math.round(r.hit), why: r.why, loose: !(top.hit >= 25 && top.terms >= 3) }));
}
var m={},x={},w=!1;function f(){if(w)return;w=!0;let e={};u.forEach(t=>{let s=d(t)[0];if(!s)return;m[t.n]=s.slide;let o=`${t.p}#${s.slide}`;(e[o]=e[o]||[]).push(t.n)}),Object.values(e).forEach(t=>t.forEach(s=>{x[s]=t.filter(o=>o!==s)}))}function A(e){return f(),m[e]||0}function j(e){f();let t=m[e.n]||0,s=(x[e.n]||[]).map(o=>({n:o,p:(u.find(i=>i.n===o)||e).p}));return{p:e.p,slide:t,list:s}}function v(e,t){return f(),u.filter(s=>s.p===e&&m[s.n]===t).map(s=>({n:s.n,p:s.p}))}export{O as a,A as b,j as c,v as d};
