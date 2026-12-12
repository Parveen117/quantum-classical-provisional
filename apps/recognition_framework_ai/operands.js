/* Controlled bilingual operand grammar. It extracts values; it never executes.
 * The caller must first close intent/scope obligations, then use the existing
 * bounded validators and independent operator checks. No evaluation data load.
 */
const RecognitionOperands = (() => {
  "use strict";
  const wordEdge = "[\\p{L}\\p{M}\\p{N}_]";
  const invalid = (topic) => ({ topic, invalid: true });
  const normalize = (text) => text.normalize("NFC").toLowerCase()
    .replace(/[−–]/g, "-").replace(/[०-९]/g, (d) => String("०१२३४५६७८९".indexOf(d)))
    .replace(/[‘’]/g, "'").replace(/[“”]/g, '"');
  const numberWords = Object.create(null);
  const addNumbers = (words) => words.forEach((aliases, n) => aliases.split("|").forEach((s) => { numberWords[s] = n; }));
  addNumbers([
    "zero|shunya|shoonya|शून्य", "one|ek|एक", "two|do|दो", "three|teen|तीन",
    "four|char|chaar|चार", "five|panch|paanch|पांच|पाँच", "six|chhe|cheh|chhah|छह|छः",
    "seven|saat|सात", "eight|aath|आठ", "nine|nau|नौ", "ten|das|दस",
    "eleven|gyarah|ग्यारह", "twelve|barah|बारह", "thirteen|terah|तेरह",
    "fourteen|chaudah|चौदह", "fifteen|pandrah|पंद्रह|पन्द्रह", "sixteen|solah|सोलह",
    "seventeen|satrah|सत्रह", "eighteen|atharah|अठारह", "nineteen|unnis|उन्नीस",
    "twenty|bees|बीस",
  ]);
  for (const [n, words] of [[30,"thirty|tees|तीस"], [40,"forty|chalis|chaalis|चालीस"],
    [50,"fifty|pachas|pachaas|पचास"], [60,"sixty|saath|साठ"], [70,"seventy|sattar|सत्तर"],
    [80,"eighty|assi|अस्सी"], [90,"ninety|nabbe|नब्बे"], [100,"hundred|sau|सौ"]])
    for (const word of words.split("|")) numberWords[word] = n;
  const signs = new Map([["minus",-1], ["negative",-1], ["ऋण",-1], ["ऋणात्मक",-1],
    ["माइनस",-1], ["plus",1], ["positive",1], ["धन",1], ["धनात्मक",1], ["प्लस",1]]);
  const fractions = new Set(["half", "halves", "quarter", "quarters", "third", "thirds", "fourths", "fifths", "sixths", "sevenths", "eighths", "point", "decimal", "over", "upon", "aadha", "adha", "bata", "dashamlav", "आधा", "आधे", "बटा", "दशमलव", "डेढ़", "ढाई", "सवा", "तिहाई", "चौथाई"]);
  const arithmeticWords = new Set(["times", "multiply", "multiplied", "divide", "divided", "add", "added", "subtract", "subtracted",
    "power", "powered", "raised", "square", "squared", "cube", "cubed", "mod", "modulo", "percent", "percentage",
    "guna", "gunaa", "gune", "jama", "jod", "jodo", "jodkar", "ghata", "ghatao", "ghatakar", "bhag", "varg", "ghan", "ghat",
    "गुणा", "गुना", "जमा", "जोड़", "जोड़ो", "जोड़कर", "घटा", "घटाओ", "घटाकर", "भाग", "वर्ग", "घन", "घात", "प्रतिशत"]);
  const numericStart = (word) => signs.has(word) || Object.hasOwn(numberWords, word) || /^[+-]?\d/u.test(word || "");

  function tokens(text) {
    return [...text.matchAll(/[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?(?:\s*\/\s*[+-]?\d+(?:\.\d+)?)?|[\p{L}\p{M}]+|[^\s]/gu)]
      .map((m) => ({ word: m[0], start: m.index, end: m.index + m[0].length }));
  }

  function readNumber(text) {
    const ts = tokens(text);
    if (!ts.length || ts[0].start !== text.search(/\S/u)) return null;
    let i = 0, sign = 1;
    if (signs.has(ts[i].word)) { sign = signs.get(ts[i].word); i++; }
    if (!ts[i]) return { invalid: true, end: text.length };
    let value;
    const first = ts[i].word;
    if (/^[+-]?\d/u.test(first)) {
      value = Number(first);
      if (!/^[+-]?\d+$/u.test(first) || !Number.isSafeInteger(value) || (i > 0 && /^[+-]/u.test(first))) return { invalid: true, end: ts[i].end };
      i++;
    } else if (Object.hasOwn(numberWords, first)) {
      value = numberWords[first]; i++;
      if (ts[i]?.word === "hundred" || ts[i]?.word === "सौ" || ts[i]?.word === "sau") {
        if (value < 1 || value > 9) return { invalid: true, end: ts[i].end };
        value *= 100; i++;
      }
      if (value >= 100 && ["and", "aur", "और"].includes(ts[i]?.word) && Object.hasOwn(numberWords, ts[i + 1]?.word)) i++;
      if (value >= 20 && Object.hasOwn(numberWords, ts[i]?.word) && numberWords[ts[i].word] < 20) {
        value += numberWords[ts[i].word]; i++;
      } else if (value >= 20 && ts[i]?.word === "-" && Object.hasOwn(numberWords, ts[i + 1]?.word) && numberWords[ts[i + 1].word] < 10) {
        value += numberWords[ts[i + 1].word]; i += 2;
      }
    } else if (fractions.has(first) || ["nan", "infinity", "infinite", "अनंत"].includes(first)) {
      return { invalid: true, end: ts[i].end };
    } else return null;
    const next = ts[i]?.word;
    // A literal is not the first term of an arithmetic expression or range.
    // Callers may consume ordinary sentence tails, but must not silently turn
    // “two times ten” into 2 and certify the wrong finite calculation.
    if (signs.has(next) || arithmeticWords.has(next) || /^[+*/×÷^%=<>≤≥-]$/u.test(next || "") ||
        (["to", "through", "by", "se", "mein", "me", "par", "से", "तक", "में", "पर"].includes(next) && numericStart(ts[i + 1]?.word)) ||
        (next === "to" && ["the", "power"].includes(ts[i + 1]?.word)) ||
        (["ka", "ki", "ke", "का", "की", "के"].includes(next) && arithmeticWords.has(ts[i + 1]?.word)) ||
        fractions.has(next) ||
        (ts[i]?.word === "." && /^\d/u.test(ts[i + 1]?.word || "")) ||
        (ts[i]?.start === ts[i - 1].end && /^[\p{L}\p{M}]/u.test(ts[i]?.word || "")) ||
        numericStart(next))
      return { invalid: true, end: ts[i]?.end || text.length };
    return { value: sign * value, end: ts[i - 1].end };
  }

  function fullNumber(text) {
    const value = readNumber(text.trim());
    return value && !value.invalid && !text.trim().slice(value.end).trim() ? value.value : null;
  }

  function stripAssignment(text) {
    return text.replace(/^\s*(?:(?:=|:)|(?:(?:is|are|equal\s+to|equals?|take|let|set|values?|readings|weights|integer|integers|both|dono|ko|ka|ki|ke|maan|lo|le|lijiye|है|हैं|का|की|के|मान|मूल्य|भार|वजन|को|दोनों|पूर्णांक|लें|लो|रखें|मानिए)\s+))*/u, "").trimStart();
  }

  function safeContext(text) {
    // A quoted command/example is not an instruction to run that command.
    // Atomic quoted values remain literal operands in an explicit request.
    if (/(?:for example|e\.g\.|as an example|jaise|udaharan|उदाहरण|जैसे|syntax|notation|प्रारूप|वाक्य का अर्थ|command means|meaning of the command)/u.test(text)) return false;
    if (/(?:^|\s)(?:no|not|never|don't|dont|cannot|can't|maybe|perhaps|either|instead|nahi|nahin|mat|shayad|shayd|लगभग|शायद|नहीं|नही|मत|अनिश्चित)(?=\s|[,;.!?।]|$)/u.test(text)) return false;
    if (/(?:approximately|approx\.?|about\s+\d|लगभग|करीब|not sure|not chosen|not decided|तय नहीं|या फिर)/u.test(text)) return false;
    if (/\bor\b|\bya\b|(?:^|\s)या(?:\s|$)/u.test(text)) return false;
    for (const match of text.matchAll(/"([^"\n]*)"|'([^'\n]*)'|`([^`\n]*)`/gu)) {
      const content = match[1] ?? match[2] ?? match[3];
      if (/[=+]/u.test(content)) return false;
      if (/\s/u.test(content) && !/^(?:short|long)\s+[iu]$/u.test(content) && !/^(?:ह्रस्व|दीर्घ)\s+[इउ]$/u.test(content)) return false;
    }
    return true;
  }

  const sounds = new Map(Object.entries({
    i:"i", ī:"ī", ii:"ī", ee:"ī", u:"u", ū:"ū", uu:"ū", oo:"ū",
    इ:"i", ई:"ī", उ:"u", ऊ:"ū", vi:"vi", vī:"vī", vii:"vī", vee:"vī",
    yu:"yu", yū:"yū", yuu:"yū", yoo:"yū", वि:"vi", वी:"vī", यु:"yu", यू:"yū",
  }));
  const vowelAtom = "(?:short\\s+[iu]|long\\s+[iu]|ह्रस्व\\s+[इउ]|दीर्घ\\s+[इउ]|[aāiīuūeēoōṛṝḷ]+|[अआइईउऊऋॠऌएऐओऔ]|vi|vī|vii|vee|yu|yū|yuu|yoo|वि|वी|यु|यू)";
  const atom = `(?<!${wordEdge})["']?(${vowelAtom})["']?(?!${wordEdge})`;
  function sound(raw) {
    const value = raw.trim();
    if (/^(?:short|ह्रस्व)\s/u.test(value)) return /[iइ]$/u.test(value) ? "i" : "u";
    if (/^(?:long|दीर्घ)\s/u.test(value)) return /[iइ]$/u.test(value) ? "ī" : "ū";
    return sounds.get(value);
  }

  function join(text) {
    const patterns = [
      new RegExp(`${atom}\\s*(?:\\+|and(?:\\s+then)?|with|plus|aur(?:\\s+phir)?|और(?:\\s+फिर)?|तथा|के\\s+साथ|के\\s+(?:(?:तुरंत|तुरन्त)\\s+)?बाद|ke\\s+(?:turant\\s+)?baad|followed\\s+by|then|फिर)\\s*${atom}`, "gu"),
      new RegExp(`${atom}\\s+(?:ko|को)\\s+${atom}\\s+(?:se|से)`, "gu"),
    ];
    const found = patterns.flatMap((pattern) => [...text.matchAll(pattern)].map((m) => ({ vowels: [sound(m[1]), sound(m[2])], at: m.index, end: m.index + m[0].length })));
    const reverseOrder = text.match(new RegExp(`(?:put|place|add)\\s+${atom}\\s+after\\s+${atom}`, "u"));
    if (reverseOrder) found.push({ vowels: [sound(reverseOrder[2]), sound(reverseOrder[1])], at: reverseOrder.index, end: reverseOrder.index + reverseOrder[0].length });
    if (!found.length) return null;
    const keys = new Set(found.map((f) => JSON.stringify(f.vowels)));
    if (keys.size !== 1) return invalid("join");
    const pair = found[0];
    if (new RegExp(`^\\s*(?:,|and|aur|और|तथा)\\s*${atom}`, "u").test(text.slice(pair.end))) return invalid("join");
    return pair.vowels.every((v) => ["i", "ī", "u", "ū"].includes(v)) ? { topic: "join", vowels: pair.vowels } : invalid("join");
  }

  function reverse(text) {
    const matches = [...text.matchAll(new RegExp(atom, "gu"))].filter((m) =>
      !(m[1] === "i" && /^i(?:\s+(?:want|need|have|know|would|am|only)\b|'(?:d|ll|m|ve)\b)/u.test(text.slice(m.index))));
    // Ignore the English article only when it immediately qualifies a noun.
    const values = matches.filter((m) => !(m[1] === "a" && /^\s+(?:(?:complete|single|final|given|particular|possible|fused|joined|combined|sanskrit)\s+)*(?:sound|vowel|surface|pair|list|result|set)\b/u.test(text.slice(m.index + m[0].length))));
    if (!values.length) return null;
    if (values.length !== 1) return invalid("reverse");
    const form = sound(values[0][1]);
    return ["ī", "ū", "vi", "vī", "yu", "yū"].includes(form) ? { topic: "reverse", form } : invalid("reverse");
  }

  function bell(text) {
    const phase = "(?:plus|minus|positive|negative|प्लस|माइनस|धनात्मक|ऋणात्मक)";
    const found = [...text.matchAll(new RegExp(`(?<!${wordEdge})(${phase})(?!${wordEdge})`, "gu"))].map((m) => /^(?:minus|negative|माइनस|ऋणात्मक)$/u.test(m[1]) ? -1 : 1);
    const symbolic = text.match(/(?:bell|बेल)\s*(?:state|pair|अवस्था)?\s*([+-])(?:\s|$|[,;.!?।])/u);
    if (symbolic) found.push(symbolic[1] === "-" ? -1 : 1);
    if (new Set(found).size !== 1) return null;
    if (/(?:\bwhy\b|\bhow\b|explain|meaning|difference|kyun|kyon|kaise|samjhao|क्यों|कैसे|समझ|अर्थ|फर्क)/u.test(text)) return null;
    const preparation = /(?:prepare|simulate|\brun\b|make|create|generate|construct|build|banao|banaao|बनाओ|बनाइए|बनाएं|तैयार)/u.test(text);
    const resultRequest = /(?:calculate|compute|give|show|find|dikhao|batao|bataiye|naapo|दिखाओ|दिखाइए|बताओ|बताइए|गणना|निकाल)/u.test(text) &&
      /(?:gates?|circuit|correlations?|\bxx\b|\bzz\b|सहसंबंध|गेट|परिपथ|माप)/u.test(text);
    if (!preparation && !resultRequest) return null;
    return { topic: "bell", sign: found[0] };
  }

  function labelledNumbers(text, labels, bound, nonzero = false) {
    const found = {};
    let attempted = false;
    for (const [key, label] of Object.entries(labels)) {
      const markers = [...text.matchAll(new RegExp(`(?<!${wordEdge})(?:${label})(?!${wordEdge})`, "gu"))];
      for (const marker of markers) {
        const tail = stripAssignment(text.slice(marker.index + marker[0].length));
        const n = readNumber(tail);
        if (!n) continue;
        attempted = true;
        if (Object.hasOwn(found, key) || n.invalid || !Number.isSafeInteger(n.value) || Math.abs(n.value) > bound || (nonzero && n.value === 0)) return { attempted, invalid: true };
        const range = tail.slice(n.end).match(/^\s*(?:to|through|से|तक|-)\s*(.+)$/u);
        if (range && readNumber(range[1])) return { attempted, invalid: true };
        found[key] = n.value;
      }
    }
    return { attempted, values: found, invalid: attempted && Object.keys(found).length !== Object.keys(labels).length };
  }

  function curvature(text) {
    const labels = { u: "u|यू|first coefficient|pehla gunank|पहला गुणांक", v: "v|वी|second coefficient|dusra gunank|doosra gunank|दूसरा गुणांक" };
    const shared = text.match(/(?<![\p{L}\p{M}])(?:u|यू)\s+(?:and|aur|और)\s+(?:v|वी)\s+(?:(?:are|both|dono|दोनों|integer|integers|पूर्णांक)\s+)+(.+)$/u);
    if (shared && /(?:both|dono|दोनों)/u.test(shared[0])) {
      const tail = stripAssignment(shared[1]);
      const n = readNumber(tail);
      if (n) {
        // Coassignment has exactly one role pair and one literal value. A
        // later correction, earlier assignment, or repeated role cannot be
        // discarded in favour of the first pair merely because it is valid.
        const otherRoles = text.slice(0, shared.index) + " " + tail.slice(n.end);
        const repeatedRole = new RegExp(`(?<!${wordEdge})(?:${Object.values(labels).join("|")})(?!${wordEdge})`, "u").test(otherRoles);
        const additional = tail.slice(n.end).match(/^(?:\s*[,;]|\s+(?:and|aur|और))\s*(.+)$/u);
        if (n.invalid || !Number.isSafeInteger(n.value) || !n.value || Math.abs(n.value) > 7 ||
            repeatedRole || (additional && readNumber(additional[1]))) return invalid("curvature");
        return { topic: "curvature", u: n.value, v: n.value };
      }
    }
    const parsed = labelledNumbers(text, labels, 7, true);
    return parsed.invalid ? invalid("curvature") : parsed.attempted ? { topic: "curvature", ...parsed.values } : null;
  }

  function parseList(text, bound = 99) {
    const parts = text.trim().split(/\s*(?:,?\s*(?:\band\b|\baur\b|और|तथा)|[,;])\s*/u);
    if (!parts.length || parts.length > 24 || parts.some((p) => !p)) return null;
    const values = parts.map(fullNumber);
    return values.every((n) => n !== null && Number.isSafeInteger(n) && Math.abs(n) <= bound) ? values : null;
  }

  function bracketLists(text, bound = 99) {
    const lists = [...text.matchAll(/\[([^\[\]]*)\]|\(([^()]*)\)/gu)];
    if (!lists.length) return { attempted: /[\[\]()]/u.test(text), invalid: /[\[\]()]/u.test(text), rows: [] };
    const residue = lists.reduce((s, m) => s.replace(m[0], ""), text);
    if (/[\[\]()]/u.test(residue)) return { attempted: true, invalid: true, rows: [] };
    const rows = lists.map((m) => ({ values: parseList(m[1] ?? m[2], bound), start: m.index, end: m.index + m[0].length }));
    return { attempted: true, invalid: rows.some((r) => r.values === null), rows };
  }

  function emk(text) {
    const lists = bracketLists(text, 100);
    if (lists.attempted) return lists.invalid || lists.rows.length !== 1 || lists.rows[0].values.length !== 2
      ? invalid("emk") : { topic: "emk", point: lists.rows[0].values };
    const parsed = labelledNumbers(text, { x: "x|एक्स", y: "y|वाई" }, 100);
    return parsed.invalid ? invalid("emk") : parsed.attempted ? { topic: "emk", point: [parsed.values.x, parsed.values.y] } : null;
  }

  function prefixList(text) {
    let tail = stripAssignment(text), numbers = [], consumed = 0;
    const opening = tail.match(/^\s*(?:\[|\()/u);
    if (opening) return null; // Bracket lists use the exact whole-list parser.
    while (numbers.length <= 24) {
      const n = readNumber(tail);
      if (!n) return numbers.length ? { values: numbers, end: consumed } : null;
      if (n.invalid || !Number.isSafeInteger(n.value) || Math.abs(n.value) > 99) return { invalid: true };
      numbers.push(n.value); consumed += n.end; tail = tail.slice(n.end);
      const separator = tail.match(/^\s*(?:,?\s*(?:\band\b|\baur\b|और|तथा)|,)\s*/u);
      if (!separator || !readNumber(tail.slice(separator[0].length))) break;
      tail = tail.slice(separator[0].length); consumed += separator[0].length;
    }
    if (/^\s*,/u.test(tail) && !/^\s*,\s*(?:and\s+|aur\s+|और\s+)?(?:calculate|compute|compare|give|show|find|then|now|respectively|batao|nikalo|dikhao|गणना|बताओ|बताइए|निकालो|दिखाइए|तुलना|फिर|क्रमशः)/u.test(tail)) return { invalid: true };
    return numbers.length > 24 ? { invalid: true } : { values: numbers, end: consumed };
  }

  function path(text) {
    const lists = bracketLists(text);
    let groups;
    if (lists.attempted) {
      if (lists.invalid || lists.rows.length > 2) return invalid("path");
      groups = lists.rows.map((r) => r.values);
    } else {
      const markers = [...text.matchAll(/(?<![\p{L}\p{M}])(?:steps|kadam|कदम|चरण)(?![\p{L}\p{M}])/gu)];
      const rows = markers.map((m, i) => prefixList(text.slice(m.index + m[0].length, markers[i + 1]?.index)));
      if (rows.some((r) => r?.invalid)) return invalid("path");
      groups = rows.filter(Boolean).map((r) => r.values);
      if (!groups.length) return null;
      if (groups.length > 2) return invalid("path");
    }
    if (groups.length === 1 && /(?:compare|comparison|versus|\bvs\b|tulna|तुलना|दोनों रास्त)/u.test(text)) return invalid("path");
    return { topic: "path", groups };
  }

  function duality(text) {
    const rolePattern = /(?<![\p{L}\p{M}])(?:edge readings|edge weights|edges|weights|kinare|kinaron|किनारे|किनारों|vertex potentials|potentials|vibhav|विभव)(?![\p{L}\p{M}])/gu;
    const markers = [...text.matchAll(rolePattern)].map((m) => ({
      role: /(?:potential|vibhav|विभव)/u.test(m[0]) ? "potentials" : "edges", start: m.index, end: m.index + m[0].length,
    }));
    const lists = bracketLists(text);
    const found = {};
    if (lists.invalid) return invalid("duality");
    if (lists.attempted) {
      if (lists.rows.length !== 2) return invalid("duality");
      for (const row of lists.rows) {
        const label = markers.filter((m) => m.end <= row.start).at(-1);
        if (!label || row.start - label.end > 70 || Object.hasOwn(found, label.role)) return invalid("duality");
        found[label.role] = row.values;
      }
    } else {
      for (const [i, marker] of markers.entries()) {
        const row = prefixList(text.slice(marker.end, markers[i + 1]?.start));
        if (!row) continue;
        if (row.invalid || Object.hasOwn(found, marker.role)) return invalid("duality");
        found[marker.role] = row.values;
      }
    }
    if (!Object.keys(found).length) return null;
    if (!found.edges || !found.potentials || found.edges.length < 2 || found.edges.length !== found.potentials.length) return invalid("duality");
    return { topic: "duality", ...found };
  }

  function sutra(text) {
    const ids = [...text.matchAll(/(?<![\d.])\d+\.\d+\.\d+(?![\d.])/gu)];
    if (ids.length === 1) return { topic: "sutra", number: ids[0][0] };
    if (ids.length > 1 || /\d+(?:\.\d+){1,}/u.test(text)) return invalid("sutra");
    return null;
  }

  const parsers = { join, reverse, sutra, bell, curvature, path, emk, duality };
  function extract(text, topic) {
    if (typeof text !== "string" || !Object.hasOwn(parsers, topic)) return null;
    const normalized = normalize(text).trim().replace(/[?!।.]+$/u, "").trimEnd();
    if (!safeContext(normalized)) return null;
    return parsers[topic](normalized);
  }
  return { extract };
})();
