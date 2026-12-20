(() => {
  "use strict";
  const root = document.documentElement;
  root.classList.add("js");
  const config = window.SITE_CONFIG || {};
  const doiUrl = config.doi ? `https://doi.org/${config.doi}` : "";

  // --- Dataset record links -------------------------------------------------
  // Until the DOI resolves, a "record" button would land on an error page, so
  // it points at the files on this site instead (data-fallback, default
  // data.html#files) and can swap its label (data-fallback-label).
  document.querySelectorAll('[data-link="dataset"]').forEach((link) => {
    // "linkRecord": false hides every link to the Zenodo record.
    if (config.linkRecord === false) { link.remove(); return; }
    if (config.doiPublished && doiUrl) {
      link.href = doiUrl;
      if (link.dataset.publishedLabel) link.textContent = link.dataset.publishedLabel;
    } else {
      link.href = link.dataset.fallback || "data.html#files";
      if (link.dataset.fallbackLabel) link.textContent = link.dataset.fallbackLabel;
    }
  });

  document.querySelectorAll("[data-doi-status]").forEach((node) => {
    node.textContent = config.doiPublished
      ? `Published on Zenodo · DOI ${config.doi}`
      : `DOI ${config.doi} reserved; the Zenodo record is not yet public.`;
  });

  // --- Links that do not exist yet -----------------------------------------
  // Pages ship them as plain text ("forthcoming"); they become links only
  // once a URL is configured, so nobody can focus or click a dead link.
  document.querySelectorAll("[data-pending-link]").forEach((node) => {
    const url = config[node.dataset.pendingLink];
    if (!url) return;
    const link = document.createElement("a");
    link.href = url;
    link.textContent = node.dataset.label || node.textContent;
    node.replaceWith(link);
  });

  // Creators and citations are written into the pages by tools/build_site.py
  // from this same config, so they also show without JavaScript.
  document.querySelectorAll("[data-copy-target]").forEach((button) => {
    button.addEventListener("click", async () => {
      const source = document.getElementById(button.dataset.copyTarget);
      const original = button.textContent;
      try {
        await navigator.clipboard.writeText(source ? source.textContent.trim() : "");
        button.textContent = "Copied";
      } catch {
        button.textContent = "Select the text to copy";
      }
      setTimeout(() => { button.textContent = original; }, 1800);
    });
  });

  document.querySelectorAll("[data-current-year]").forEach((node) => {
    node.textContent = new Date().getFullYear();
  });

  // --- Navigation -----------------------------------------------------------
  const menuButton = document.querySelector(".menu-button");
  const nav = document.getElementById("site-nav");
  if (menuButton && nav) {
    const setOpen = (open, returnFocus) => {
      menuButton.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("open", open);
      if (!open && returnFocus) menuButton.focus();
    };
    menuButton.addEventListener("click", () => {
      setOpen(menuButton.getAttribute("aria-expanded") !== "true");
    });
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && nav.classList.contains("open")) setOpen(false, true);
    });
    document.addEventListener("click", (event) => {
      if (nav.classList.contains("open") && !nav.contains(event.target) && !menuButton.contains(event.target)) setOpen(false);
    });
  }

  const current = location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".site-nav a").forEach((link) => {
    if (link.getAttribute("href") === current) link.setAttribute("aria-current", "page");
  });

  // --- Reveal on scroll -----------------------------------------------------
  const revealNodes = document.querySelectorAll(".reveal");
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if ("IntersectionObserver" in window && !reduceMotion) {
    // Content is only hidden once this has run, so a failed script load
    // never leaves the page blank.
    root.classList.add("reveal-ready");
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    revealNodes.forEach((node) => observer.observe(node));
  } else {
    revealNodes.forEach((node) => node.classList.add("visible"));
  }

  // --- Schema filter --------------------------------------------------------
  // Rows are rendered into data.html by tools/build_site.py, so the table
  // works without JavaScript; this only filters them.
  const rows = [...document.querySelectorAll("#schema-body tr")];
  const search = document.getElementById("schema-search");
  const select = document.getElementById("schema-group");
  if (rows.length && search && select) {
    const count = document.getElementById("schema-count");
    const empty = document.getElementById("schema-empty");
    document.querySelector(".schema-controls").hidden = false;
    [...new Set(rows.map((row) => row.dataset.group))].forEach((group) => {
      select.append(new Option(group, group));
    });
    const render = () => {
      const query = search.value.trim().toLowerCase();
      let shown = 0;
      rows.forEach((row) => {
        const match = (select.value === "all" || row.dataset.group === select.value)
          && row.textContent.toLowerCase().includes(query);
        row.hidden = !match;
        if (match) shown += 1;
      });
      count.textContent = `${shown} of ${rows.length} variables`;
      empty.hidden = shown !== 0;
    };
    search.addEventListener("input", render);
    select.addEventListener("change", render);
    render();
  }
})();
