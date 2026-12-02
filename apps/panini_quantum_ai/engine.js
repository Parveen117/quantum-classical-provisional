/* Browser simulation of the gate words exported by the native calculator. */
const PaniniLab = (() => {
  "use strict";

  function run(wires, operations, initial = 0) {
    const size = 2 ** wires;
    const re = new Float64Array(size);
    const im = new Float64Array(size);
    re[initial] = 1;
    for (const [gate, ...qubits] of operations) {
      const target = 1 << qubits[qubits.length - 1];
      const controls = qubits.slice(0, -1).reduce((mask, q) => mask | (1 << q), 0);
      for (let i = 0; i < size; i++) {
        if (i & target || (i & controls) !== controls) continue;
        const j = i | target;
        const a = re[i],
          b = im[i],
          c = re[j],
          d = im[j];
        switch (gate) {
          case "h":
            re[i] = (a + c) * Math.SQRT1_2;
            im[i] = (b + d) * Math.SQRT1_2;
            re[j] = (a - c) * Math.SQRT1_2;
            im[j] = (b - d) * Math.SQRT1_2;
            break;
          case "x":
          case "cx":
          case "ccx":
            re[i] = c;
            im[i] = d;
            re[j] = a;
            im[j] = b;
            break;
          case "p2":
            re[j] = -c;
            im[j] = -d;
            break;
          case "s":
            re[j] = -d;
            im[j] = c;
            break;
          case "sdg":
            re[j] = d;
            im[j] = -c;
            break;
          default:
            throw new Error("Unsupported native gate " + gate);
        }
      }
    }
    return re.map((x, i) => x * x + im[i] * im[i]);
  }

  function normalize(text) {
    return text.normalize("NFC").trim();
  }

  function vowelIndex(data, token) {
    const value = normalize(token);
    const index = data.vowels.findIndex((vowel) => vowel === value || data.scripts[vowel] === value);
    if (index < 0) throw new Error("Choose one of i, ī, u or ū.");
    return index;
  }

  function forward(data, left, right) {
    const a = vowelIndex(data, left),
      b = vowelIndex(data, right);
    const word = 4 * a + b;
    const program = data.model.classifiers[String(a >> 1) + String(b >> 1)];
    const classifier = run(4, program.gates);
    const pGlide = classifier.reduce((sum, p, index) => sum + (index & 8 ? p : 0), 0);
    const rule = pGlide >= 0.5 ? "6.1.77" : "6.1.101";
    const result = run(7, data.join.gates, word);
    const basis = result.findIndex((p) => p > 1 - 1e-12);
    if (basis < 0 || (basis & 15) !== word) throw new Error("Join did not preserve the input pair.");
    const code = basis >> 4;
    const surface = Object.keys(data.surfaceCodes).find((key) => data.surfaceCodes[key] === code);
    if (!surface) throw new Error("Unknown output encoding.");
    const oracleRule = code < 4 ? "6.1.101" : "6.1.77";
    const reference = data.join.reference[word];
    const agrees =
      rule === oracleRule &&
      oracleRule === reference.rule &&
      surface === reference.surface &&
      Math.abs(pGlide - program.pOne) < 1e-12;
    return { word, surface, code, rule, pGlide, agrees };
  }

  function fraction(text) {
    const [n, d = 1] = text.split("/").map(Number);
    return n / d;
  }

  function reverse(data, token) {
    const surface = Object.keys(data.surfaceCodes).find(
      (name) => name === normalize(token) || data.scripts[name] === normalize(token),
    );
    if (!surface) throw new Error("Choose a supported output sound.");
    const program = data.searches[surface];
    const state = run(7, program.gates);
    const clean = state.slice(0, 16).reduce((a, b) => a + b, 0);
    let hitMass = 0;
    const candidates = Array.from({ length: 16 }, (_, word) => {
      const left = data.vowels[word >> 2],
        right = data.vowels[word & 3];
      const match = forward(data, left, right).surface === surface;
      if (match) hitMass += state[word];
      return { left, right, match, probability: state[word], exact: program.probabilities[word] };
    });
    const agrees =
      Math.abs(clean - 1) < 1e-12 &&
      Math.abs(hitMass - fraction(program.matchingProbability)) < 1e-12 &&
      candidates.every((row) => Math.abs(row.probability - fraction(row.exact)) < 1e-12);
    return { candidates, hitMass, clean, agrees, exact: program.matchingProbability };
  }

  function readCatalogue(text) {
    const [header, ...lines] = text.trimEnd().split(/\r?\n/);
    if (header !== "sutra_id\tsource_record\tsanskrit") throw new Error("Unrecognized sūtra catalogue.");
    return lines.map((line, index) => {
      const [id, source, sanskrit] = line.split("\t");
      return { id, source, sanskrit, line: index + 2 };
    });
  }

  function findSutras(rows, query) {
    const term = normalize(query).replace(/[०-९]/g, (digit) => String("०१२३४५६७८९".indexOf(digit)));
    if (!term) return rows;
    if (/^\d+\.\d+\.\d+$/.test(term)) return rows.filter((row) => row.id === term);
    if (/^[\d.]+$/.test(term)) {
      const prefix = term.endsWith(".") ? term : term + ".";
      return rows.filter((row) => row.id.startsWith(prefix));
    }
    return rows.filter((row) => row.sanskrit.normalize("NFC").includes(term));
  }

  return { run, forward, reverse, fraction, readCatalogue, findSutras };
})();
if (typeof module !== "undefined" && module.exports) module.exports = PaniniLab;
