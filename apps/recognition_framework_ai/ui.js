(() => {
  "use strict";
  const get = (id) => document.getElementById(id);
  const model = JSON.parse(get("framework-model").textContent);
  const evidence = JSON.parse(get("framework-evidence").textContent);
  const app = RecognitionAI.makeAssistant(
    model,
    evidence,
    PaniniLab.readCatalogue(get("root-text").textContent),
    JSON.parse(get("theory-corpus").textContent),
  );
  const exchanges = [];
  const session = app.createSession();
  function node(tag, text, cls) {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }
  function link(url, label) {
    const a = node("a", label);
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener";
    return a;
  }
  function draw(q, isExample = false) {
    const lang = get("language").value;
    const item = node("article", undefined, "turn");
    item.append(node("p", (isExample ? "Example · " : "") + q, "prompt"));
    const box = node("div", undefined, "answer");
    try {
      const out = session.ask(q, lang);
      box.append(node("h3", out.title), node("p", out.text));
      if (out.detail) box.append(node("p", out.detail, "fine"));
      if (out.source) {
        const meta = node("div", undefined, "meta");
        meta.append(
          node("span", (out.computed ? "Executed · " : "") + out.evidence),
          link(out.source, "Source"),
        );
        if (out.also) meta.append(link(out.also, "Related record"));
        if (out.related?.length > 1)
          for (const item of out.related.slice(1)) meta.append(link(item.url, item.title));
        box.append(meta);
      }
    } catch (error) {
      session.clear();
      box.append(node("h3", "Verification stopped"), node("p", error.message));
    }
    item.append(box);
    get("conversation").append(item);
  }
  function send(q) {
    const text = q.trim();
    if (!text) return;
    exchanges.push({ q: text });
    draw(text);
    get("question").value = "";
    get("conversation").scrollTop = get("conversation").scrollHeight;
  }
  function reset() {
    exchanges.length = 0;
    session.clear();
    get("conversation").replaceChildren();
  }
  get("ask-form").addEventListener("submit", (evt) => {
    evt.preventDefault();
    send(get("question").value);
  });
  get("clear").addEventListener("click", () => {
    reset();
    get("question").focus();
  });
  get("language").addEventListener("change", () => {
    session.clear();
    get("conversation").replaceChildren();
    for (const ex of exchanges) draw(ex.q, ex.example);
    get("conversation").scrollTop = get("conversation").scrollHeight;
  });
  for (const q of [
    "i + ū",
    "iska ulta?",
    "Bell minus banao",
    "u=-3 v=5",
    "EMK point (2,1)",
    "Morphic calculus kya hai?",
    "Zero as cut ka maths kya hai?",
    "Kya quantum gravity experimentally validate hui?",
    "Measurement cut se spacetime kaise derive hota hai?",
    "sutra 6.1.77",
    "path 1,2 vs 3",
    "loop 4,-1,2 | 3,0,5",
  ]) {
    const button = node("button", q);
    button.type = "button";
    button.addEventListener("click", () => send(q));
    get("examples").append(button);
  }
  const report = evidence.evaluation;
  get("metrics").textContent =
    model.router.trainingCount +
    " training questions · " +
    model.router.topics.length +
    " topic routes · " +
    report.correct +
    "/" +
    report.inDomain +
    " held-out routes correct · " +
    report.outsideAbstained +
    "/" +
    report.outside +
    " unrelated prompts declined in the fixed evaluation. On the earlier conversational set, " +
    evidence.conversation.correct +
    "/" +
    evidence.conversation.inDomain +
    " supported questions were recognized and " +
    evidence.conversation.outsideAbstained +
    "/" +
    evidence.conversation.outside +
    " unrelated questions were declined. On the new pilot set, " +
    evidence.pilot.correct +
    "/" +
    evidence.pilot.inDomain +
    " topics were correct and " +
    evidence.pilot.outsideAbstained +
    "/" +
    evidence.pilot.outside +
    " outside questions were declined. All three sets were authored by the project. The repository reading index covers " +
    JSON.parse(get("theory-corpus").textContent).sources +
    " pinned public source files; it is evaluated separately from the trained question router.";
  for (const [id, data] of [
    ["download", model],
    ["evaluation", report],
    ["spoken", evidence.conversation],
    ["pilot", evidence.pilot],
  ])
    get(id).href = URL.createObjectURL(new Blob([JSON.stringify(data) + "\n"], { type: "application/json" }));
  exchanges.push({ q: "path 1,2 vs 3", example: true });
  draw(exchanges[0].q, true);
})();
