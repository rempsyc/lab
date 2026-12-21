function initializePsychologyPlan(plan) {
  const grid = plan.querySelector(".psy-grid");
  const navigation = plan.querySelector("[data-psy-navigation]");
  const [previous, next] = navigation.querySelectorAll("button");
  const terms = [...grid.querySelectorAll(".psy-term")];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");

  function updateNavigation() {
    const max = grid.scrollWidth - grid.clientWidth;
    navigation.hidden = max <= 1;
    previous.disabled = grid.scrollLeft <= 1;
    next.disabled = grid.scrollLeft >= max - 1;
  }

  function moveGrid(direction) {
    const start = terms[0].getBoundingClientRect().left;
    const stops = terms.map(term => term.getBoundingClientRect().left - start);
    const position = grid.scrollLeft;
    const stop = direction > 0
      ? stops.find(left => left > position + 2)
      : stops.findLast(left => left < position - 2);
    grid.scrollTo({ left: stop ?? 0, behavior: reduceMotion.matches ? "instant" : "smooth" });
  }

  previous.addEventListener("click", () => moveGrid(-1));
  next.addEventListener("click", () => moveGrid(1));
  grid.addEventListener("scroll", updateNavigation, { passive: true });
  new ResizeObserver(updateNavigation).observe(grid);
  updateNavigation();

  let drag;
  let suppressClick = false;

  grid.addEventListener("pointerdown", event => {
    if (event.pointerType !== "mouse" || event.button !== 0) return;
    suppressClick = false;
    if (!event.target.closest(".psy-year")) return;
    drag = { id: event.pointerId, x: event.clientX, left: grid.scrollLeft, active: false };
  });

  grid.addEventListener("dragstart", event => {
    if (drag) event.preventDefault();
  });

  window.addEventListener("pointermove", event => {
    if (drag?.id !== event.pointerId) return;
    const distance = event.clientX - drag.x;
    if (!drag.active && Math.abs(distance) < 6) return;
    if (!drag.active) {
      drag.active = true;
      suppressClick = true;
      grid.setPointerCapture(event.pointerId);
      grid.dataset.dragging = "";
    }
    grid.scrollLeft = drag.left - distance;
  });

  function finishDrag(event) {
    if (drag?.id !== event.pointerId) return;
    drag = undefined;
    delete grid.dataset.dragging;
  }

  window.addEventListener("pointerup", finishDrag);
  window.addEventListener("pointercancel", finishDrag);
  grid.addEventListener("lostpointercapture", finishDrag);
  grid.addEventListener("click", event => {
    if (!suppressClick || event.detail === 0) return;
    suppressClick = false;
    event.preventDefault();
    event.stopPropagation();
  }, true);

  const courses = new Map(
    [...plan.querySelectorAll("[data-psy-code]")].map(card => [card.dataset.psyCode, card])
  );
  const prerequisites = new Map(
    [...courses].map(([code, card]) => [code, card.dataset.psyLinks.split(" ").filter(Boolean)])
  );
  const status = plan.querySelector(".psy-status");
  let activeButton;
  let relationList;

  function reveal(card) {
    const block = card.closest("details");
    if (block) block.open = true;
  }

  function clearRelations() {
    if (!activeButton) return;
    activeButton.setAttribute("aria-pressed", "false");
    activeButton = undefined;
    relationList.remove();
    for (const card of courses.values()) delete card.dataset.related;
    status.textContent = "";
  }

  function addRelationGroup(label, codes) {
    if (!codes.length) return;
    const line = document.createElement("p");
    line.append(label, " ");
    codes.forEach((code, index) => {
      if (index) line.append(", ");
      const card = courses.get(code);
      const link = document.createElement("a");
      link.href = "#" + card.id;
      link.textContent = code;
      link.addEventListener("click", event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (location.hash !== link.hash) history.pushState(null, "", link.hash);
        reveal(card);
        card.scrollIntoView({ block: "center", inline: "nearest" });
        card.querySelector(".psy-course-link").focus({ preventScroll: true });
      });
      card.dataset.related = "";
      line.append(link);
    });
    relationList.append(line);
  }

  for (const button of plan.querySelectorAll("[data-psy-relation]")) {
    button.hidden = false;
    button.addEventListener("click", () => {
      const wasActive = activeButton === button;
      clearRelations();
      if (wasActive) return;

      const card = button.closest("[data-psy-code]");
      const code = card.dataset.psyCode;
      const incoming = prerequisites.get(code).filter(related => courses.has(related));
      const outgoing = [...prerequisites]
        .filter(([, links]) => links.includes(code))
        .map(([related]) => related);

      activeButton = button;
      activeButton.setAttribute("aria-pressed", "true");
      card.dataset.related = "selection";
      relationList = document.createElement("div");
      relationList.className = "psy-relation-list";
      addRelationGroup("Préalables ou concomitance", incoming);
      addRelationGroup("Cours qui mentionnent ce sigle dans leurs conditions", outgoing);
      button.after(relationList);
      status.textContent = "Cours liés à " + code + " mis en évidence.";
    });
  }

  const target = [...courses.values()].find(card => location.hash === "#" + card.id);
  if (target) {
    reveal(target);
    target.scrollIntoView();
  }
}

document.querySelectorAll("[data-psy-plan]").forEach(initializePsychologyPlan);

for (const link of document.querySelectorAll("[data-psy-profile-link]")) {
  const profile = document.getElementById(link.hash.slice(1));
  if (location.hash === link.hash) profile.open = true;
  link.addEventListener("click", event => {
    if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) profile.open = true;
  });
}
