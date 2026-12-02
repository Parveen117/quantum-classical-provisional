(() => {
  "use strict";
  const get = (id) => document.getElementById(id);
  const data = JSON.parse(get("native-programs").textContent);
  const rows = PaniniLab.readCatalogue(get("sutra-data").textContent);
  const byId = new Map(rows.map((row) => [row.id, row]));
  const witness =
    "https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SUTRAPATHA.tsv#L";
  const modes = ["join", "reverse", "sutras"];
  const pageSize = 10;
  let left = "i",
    right = "u",
    surface = "yu",
    page = 0;

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function choices(id, options, initial, change) {
    const container = get(id);
    for (const value of options) {
      const label = element("label", undefined, "choice");
      const radio = element("input");
      radio.type = "radio";
      radio.name = id;
      radio.value = value;
      radio.checked = value === initial;
      radio.setAttribute("aria-label", value + " · " + data.scripts[value]);
      radio.addEventListener("change", () => change(value));
      const face = element("span");
      const devanagari = element("b", data.scripts[value]);
      devanagari.lang = "sa";
      face.append(devanagari, element("small", value));
      label.append(radio, face);
      container.append(label);
    }
  }

  function showError(message) {
    const box = get("error");
    box.textContent = message;
    box.hidden = !message;
  }

  function updateJoin() {
    const result = PaniniLab.forward(data, left, right);
    if (!result.agrees) throw new Error("The model or browser circuit disagrees with the native reference.");
    get("join-deva").textContent = data.scripts[result.surface];
    get("join-formula").textContent = left + " + " + right + " → " + result.surface;
    const glide = result.rule === "6.1.77";
    get("join-explanation").textContent = glide
      ? "Different vowel families. The left sound becomes " +
        result.surface[0] +
        " and the right vowel stays."
      : "The two vowels belong to the same family and join into one long vowel.";
    get("prediction-name").textContent = (glide ? "Glide" : "Long vowel") + " · " + result.rule;
    get("prediction-text").textContent = byId.get(result.rule).sanskrit;
    get("prediction-check").textContent = "The 4-qubit prediction agrees with the independent 7-qubit join.";
    get("join-rule-link").href = "#sutras/" + result.rule;
  }

  function updateReverse() {
    const result = PaniniLab.reverse(data, surface);
    if (!result.agrees) throw new Error("The reverse circuit disagrees with the exact reference.");
    const matches = result.candidates.filter((row) => row.match);
    const percent = (value) => Number((value * 100).toFixed(5)) + "%";
    get("reverse-rate").textContent = percent(result.hitMass);
    get("reverse-ratio").textContent = result.exact + " after one Grover step";
    get("reverse-baseline").textContent =
      "Starting from a uniform choice: " +
      matches.length +
      " of 16 pairs (" +
      percent(matches.length / 16) +
      ").";
    get("origins-description").textContent =
      "Each percentage below is the chance of measuring that individual pair.";
    const origins = matches.map((row) => {
      const li = element("li");
      li.append(element("strong", row.left + " + " + row.right), element("span", percent(row.probability)));
      return li;
    });
    get("origins").replaceChildren(...origins);
    const all = result.candidates.map((row) => {
      const tr = element("tr");
      tr.append(
        element("td", row.left + " + " + row.right),
        element("td", row.match ? "Yes" : "No"),
        element("td", row.exact),
      );
      return tr;
    });
    get("all-origins").replaceChildren(...all);
  }

  function drawOracle() {
    const ns = "http://www.w3.org/2000/svg";
    function svgNode(tag, attrs, text) {
      const node = document.createElementNS(ns, tag);
      for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
      if (text) node.textContent = text;
      return node;
    }
    const svg = svgNode("svg", {
      viewBox: "0 0 357 127",
      role: "img",
      "aria-label":
        "Five native gates on seven wires. CCX 0,1 to 4; CCX 0,3 to 4; CX 1 to 5; CX 1 to 6; CX 3 to 6.",
    });
    const y = (wire) => 8 + 18 * wire;
    for (let wire = 0; wire < 7; wire++) {
      svg.append(svgNode("text", { x: 0, y: y(wire) + 4, fill: "#496259", "font-size": 10 }, "q" + wire));
      svg.append(svgNode("line", { x1: 25, x2: 350, y1: y(wire), y2: y(wire), stroke: "#c1cfc3" }));
    }
    data.join.gates.forEach(([gate, ...wires], index) => {
      const x = 55 + 62 * index;
      const group = svgNode("g", {});
      group.append(svgNode("title", {}, gate.toUpperCase() + " " + wires.join(", ")));
      group.append(
        svgNode("line", {
          x1: x,
          x2: x,
          y1: y(Math.min(...wires)),
          y2: y(Math.max(...wires)),
          stroke: "#07574d",
          "stroke-width": 1.7,
        }),
      );
      for (const control of wires.slice(0, -1))
        group.append(svgNode("circle", { cx: x, cy: y(control), r: 3.8, fill: "#07574d" }));
      const targetY = y(wires[wires.length - 1]);
      group.append(
        svgNode("circle", {
          cx: x,
          cy: targetY,
          r: 6,
          fill: "#fffefb",
          stroke: "#07574d",
          "stroke-width": 1.6,
        }),
      );
      for (const [dx, dy] of [
        [4, 0],
        [0, 4],
      ])
        group.append(
          svgNode("line", {
            x1: x - dx,
            x2: x + dx,
            y1: targetY - dy,
            y2: targetY + dy,
            stroke: "#07574d",
          }),
        );
      svg.append(group);
    });
    get("diagram").replaceChildren(svg);
  }

  function renderIndex() {
    const matches = PaniniLab.findSutras(rows, get("sutra-query").value);
    const pages = Math.ceil(matches.length / pageSize);
    page = Math.min(page, Math.max(0, pages - 1));
    const visible = matches.slice(page * pageSize, (page + 1) * pageSize);
    get("record-count").textContent = matches.length
      ? matches.length.toLocaleString("en-US") + " of " + rows.length.toLocaleString("en-US") + " records"
      : "No matching record. Try a number such as 6.1.77 or a shorter Sanskrit word.";
    const entries = visible.map((row) => {
      const article = element("div", undefined, "entry");
      const reading = element("span", row.sanskrit, "reading");
      reading.lang = "sa";
      const link = element("a", "Source");
      link.href = witness + row.line;
      link.target = "_blank";
      link.rel = "noopener";
      link.setAttribute("aria-label", "Read source for sūtra " + row.id);
      article.append(element("strong", row.id), reading, link);
      return article;
    });
    get("entries").replaceChildren(...entries);
    get("previous").disabled = page === 0;
    get("next").disabled = page + 1 >= pages;
    get("page-info").textContent = pages ? "Page " + (page + 1) + " of " + pages : "";
  }

  function route() {
    const [section, id] = location.hash.slice(1).split("/");
    const mode = modes.includes(section) ? section : "join";
    for (const name of modes) {
      get("panel-" + name).hidden = name !== mode;
      const link = document.querySelector('.tabs a[href="#' + name + '"]');
      if (name === mode) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    if (mode === "sutras" && id && byId.has(id)) {
      get("sutra-query").value = id;
      page = 0;
      renderIndex();
    }
  }

  function protect(action) {
    return (...args) => {
      try {
        showError("");
        action(...args);
      } catch (error) {
        showError(error.message);
      }
    };
  }

  protect(() => {
    const training = data.model.training;
    get("training-record").textContent =
      "Training took " +
      training.circuitExecutions +
      " simulated circuit evaluations across " +
      training.seeds.length +
      " starts. The mean squared probability error on the four training pairs was " +
      Number(training.brierLoss) +
      ". " +
      (training.samePhasesAsBaseline
        ? "The fitted phase settings reproduce the earlier parity checkpoint."
        : "");
    get("download-model").href = URL.createObjectURL(
      new Blob([JSON.stringify(data.model.checkpoint, null, 2) + "\n"], { type: "application/json" }),
    );
    choices(
      "left-choices",
      data.vowels,
      left,
      protect((value) => {
        left = value;
        updateJoin();
      }),
    );
    choices(
      "right-choices",
      data.vowels,
      right,
      protect((value) => {
        right = value;
        updateJoin();
      }),
    );
    choices(
      "surface-choices",
      Object.keys(data.surfaceCodes),
      surface,
      protect((value) => {
        surface = value;
        updateReverse();
      }),
    );
    get("sutra-query").addEventListener("input", () => {
      page = 0;
      renderIndex();
    });
    get("previous").addEventListener("click", () => {
      if (page > 0) page--;
      renderIndex();
    });
    get("next").addEventListener("click", () => {
      page++;
      renderIndex();
    });
    window.addEventListener("hashchange", route);
    drawOracle();
    updateJoin();
    updateReverse();
    renderIndex();
    route();
  })();
})();
