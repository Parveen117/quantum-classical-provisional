/* Offline search over selected, commit-pinned public research passages. */
const TheoryLibrary = (() => {
  "use strict";
  const aliases = {
    shunya: "zero", sunya: "zero", null: "zero", kat: "cut", kaat: "cut",
    naap: "measurement", maap: "measurement", mapan: "measurement",
    observer: "observer", prekshak: "observer", gravity: "gravity",
    gurutva: "gravity", bhautiki: "physics", vigyan: "physics",
    ganit: "mathematics", maths: "mathematics", math: "mathematics",
    samay: "time", ghadi: "clock", smriti: "memory", yaad: "memory",
    avkalan: "calculus", vakrata: "curvature", praman: "proof",
    saboot: "proof", quantum: "quantum", classical: "classical",
  };
  const stop = new Set(
    "a an and are as at be by can do does for from h hai hain ho how in into is it its ka ki ke kya me mein mn of on or our se the their these this to what which who why with you your ye yeh uski framework theory result research paper".split(" "),
  );
  function tokens(text) {
    const folded = String(text).normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    return (folded.match(/[a-z0-9]+|[\u0900-\u097f]+/g) || [])
      .map((t) => aliases[t] || t).filter((t) => t.length > 1 && !stop.has(t));
  }
  function create(corpus) {
    if (!corpus || corpus.schema !== "recognition-theory-corpus-v1")
      throw Error("The pinned theory corpus is missing or invalid.");
    const docs = corpus.passages.map((item) => {
      const fields = [tokens(item.title), tokens(item.heading), tokens(item.text)];
      const counts = new Map();
      for (const [index, terms] of fields.entries())
        for (const term of terms) counts.set(term, (counts.get(term) || 0) + (index === 0 ? 3 : index === 1 ? 2 : 1));
      return { item, counts, length: Math.max(1, fields[2].length) };
    });
    const df = new Map();
    for (const doc of docs)
      for (const term of doc.counts.keys()) df.set(term, (df.get(term) || 0) + 1);

    const source = (suffix, phrase) => docs.find(({ item }) =>
      item.path.endsWith(suffix) && item.text.includes(phrase))?.item;
    const cards = [
      {
        id: "physics_routes", when: (q) => q.has("zero") && q.has("cut") && q.has("physics"),
        en: "The cut gives an operational starting point for measurement and retained information. Quantum readout and emergent geometry are possible research routes, but the mathematics alone does not select a physical coupling, spacetime dynamics or gravitational law.",
        hi: "Cut measurement aur bachi hui information ka operational starting point deta hai. Quantum readout aur emergent geometry research ke raaste hain. Sirf maths se physical coupling, spacetime dynamics ya gravity law select nahi hota.",
        find: ["papers/uncut-cut-measurement/README.md", "Spacetime is a possible derived representation"],
      },
      {
        id: "zero_cut", when: (q) => q.has("zero") && q.has("cut"),
        en: "In this source, the zero-reference is a connected calibrated family of measurement cuts, with overlap identifications and return memory. It is distinct from scalar zero and from the kernel of one readout; continuity requires a separate theorem.",
        hi: "Is source mein zero-reference connected, calibrated measurement cuts ki family hai, jisme overlap aur return memory bhi hain. Yeh scalar zero ya ek readout ke kernel se alag hai; continuity alag theorem se aati hai.",
        find: ["SE27_CONNECTED_CUT_REFERENCE_AND_RH_RECOVERY.md", "Definition (connected zero-reference)"],
      },
      {
        id: "gravity_status", when: (q) => q.has("gravity") &&
          (["validated", "validation", "experimentally", "proved", "confirmed", "proof", "test"].some((x) => q.has(x))),
        en: "The finite quantum instrument and response calculations are conditional model results. This packet explicitly leaves quantum spacetime dynamics, a continuum limit, measured gravitational units and experimental confirmation open.",
        hi: "Finite quantum instrument aur response calculations conditional model results hain. Is packet mein quantum spacetime dynamics, continuum limit, measured gravity units aur experimental confirmation abhi open hain.",
        find: ["native-quantum-gravity-consistency/README.md", "do **not** establish a quantum spacetime dynamics"],
      },
      {
        id: "spacetime_bridge", when: (q) => q.has("spacetime") &&
          (q.has("cut") || q.has("measurement") || q.has("derive")),
        en: "The present cut results do not by themselves derive physical spacetime. The source introduces clock-free transition structure without duration or a metric; a physical coframe, sector, dynamics and calibrated readout remain additional inputs.",
        hi: "Abhi cut results apne aap physical spacetime derive nahi karte. Source mein clock-free transition hai, lekin duration ya metric nahi; physical coframe, sector, dynamics aur calibrated readout alag se chahiye.",
        find: ["uncut-cut-measurement/MANUSCRIPT.md", "no duration, external time parameter, distance or spacetime metric"],
      },
      {
        id: "rh_status", when: (q) => q.has("rh") &&
          (q.has("positivity") || q.has("proved") || q.has("open")),
        en: "The indexed mathematical status explicitly leaves RH and global eta-zero positivity open. Finite positive certificates do not close the all-order condition.",
        hi: "Indexed mathematical status mein RH aur global eta-zero positivity open hain. Finite positive certificates se all-order condition close nahi hoti.",
        find: ["MATHEMATICS_INDEX.md", "RH, global eta-zero positivity"],
      },
      {
        id: "ym_status", when: (q) => q.has("yang") && q.has("mills") &&
          (q.has("gap") || q.has("proved") || q.has("proof")),
        en: "The indexed mathematical status leaves the Yang–Mills mass gap open. A finite pencil or bounded sector calculation is not a proof of the continuum claim.",
        hi: "Indexed mathematical status mein Yang–Mills mass gap open hai. Finite pencil ya bounded sector calculation continuum claim ka proof nahi hai.",
        find: ["MATHEMATICS_INDEX.md", "Yang–Mills mass gap remain open"],
      },
      {
        id: "atom_audit", when: (q) => q.has("atom") && q.has("interferometer"),
        en: "The atom-interferometer audit compares an external Newtonian cylinder reference with a published total phase. It expressly says the comparison is retrospective and not a native prediction or empirical pass; the full apparatus and calibration bridge remains open.",
        hi: "Atom-interferometer audit ek external Newtonian cylinder reference ko published total phase se compare karta hai. Yeh retrospective comparison hai, native prediction ya empirical pass nahi; apparatus aur calibration bridge abhi open hai.",
        find: ["uncut-cut-measurement/README.md", "retrospective numerical reference, not a native prediction"],
      },
    ];

    function curated(question, lang) {
      const q = new Set(tokens(question));
      for (const card of cards) {
        if (!card.when(q)) continue;
        const evidence = source(...card.find);
        if (!evidence) continue;
        return {
          topic: card.id, method: "source-card", status: "source", computed: false,
          title: evidence.title, text: card[lang === "hi" ? "hi" : "en"],
          detail: lang === "hi" ? "Source ke scope aur assumptions link par dekhein. Physical validation ka claim nahi hai."
            : "Read the source scope and assumptions. This does not claim physical validation.",
          evidence: "Pinned repository source", source: evidence.url,
          also: null, related: [], value: null, memory: {},
        };
      }
      return null;
    }

    function search(question, limit = 3) {
      const terms = [...new Set(tokens(question))];
      if (!terms.length) return [];
      const ranked = [];
      for (const doc of docs) {
        let score = 0;
        let matched = 0;
        for (const term of terms) {
          const count = doc.counts.get(term);
          if (!count) continue;
          matched++;
          const idf = Math.log(1 + (docs.length + 1) / (1 + df.get(term)));
          score += idf * (count * 2.2) / (count + 1.2 + doc.length / 150);
        }
        // A single shared word is not enough to make a research claim.
        if (matched < Math.min(2, terms.length) || matched / terms.length < 0.42) continue;
        ranked.push({ ...doc.item, score, matched });
      }
      ranked.sort((a, b) => b.score - a.score || a.url.localeCompare(b.url));
      const seen = new Set();
      return ranked.filter((row) => {
        const key = row.repo + "/" + row.path;
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      }).slice(0, limit);
    }

    function answer(question, lang = "en") {
      const direct = curated(question, lang);
      if (direct) return direct;
      const hits = search(question);
      if (!hits.length) return null;
      const first = hits[0];
      let excerpt = first.text.trim().replace(/^>\s?/gm, "");
      if (excerpt.length > 750) excerpt = excerpt.slice(0, 747).replace(/\s+\S*$/, "") + "…";
      const related = hits.slice(1).map((hit) => ({ title: hit.title, url: hit.url }));
      return {
        topic: "theory_library", method: "indexed", status: "source", computed: false,
        title: first.title + " · " + first.heading, text: excerpt,
        detail: lang === "hi"
          ? "Yeh pinned public research record ka excerpt hai. Iske assumptions aur claim status source mein padhein; yeh experimental validation nahi hai."
          : "Excerpt from a pinned public research record. Check its assumptions and claim status in the source; this is not experimental validation.",
        evidence: "Repository source excerpt", source: first.url,
        also: related[0]?.url || null, related, value: null, memory: {},
      };
    }
    return { search, answer, count: docs.length };
  }
  return { create, tokens };
})();
