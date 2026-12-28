(function () {
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      const open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  const lightbox = document.querySelector("[data-lightbox]");
  if (lightbox) {
    const lightboxImg = lightbox.querySelector("img");
    const closeBtn = lightbox.querySelector("[data-lightbox-close]");
    document.querySelectorAll("[data-gallery] button").forEach(function (button) {
      button.addEventListener("click", function () {
        const img = button.querySelector("img");
        if (!img || !lightboxImg) return;
        lightboxImg.src = img.src;
        lightboxImg.alt = img.alt;
        lightbox.classList.add("is-open");
        if (closeBtn) closeBtn.focus();
      });
    });
    function closeLightbox() {
      lightbox.classList.remove("is-open");
    }
    if (closeBtn) closeBtn.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeLightbox();
    });
  }

  function setText(selector, value) {
    document.querySelectorAll(selector).forEach(function (node) {
      node.textContent = value;
    });
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function renderStores(game) {
    const mount = document.querySelector("[data-store-links]");
    if (!mount || !game) return;
    const stores = Array.isArray(game.stores)
      ? game.stores.filter(function (store) {
          return store && store.url;
        })
      : [];
    mount.replaceChildren();
    if (!stores.length) {
      const card = el("div", "store-card");
      card.append(el("strong", "", "Coming soon"));
      card.append(
        el(
          "p",
          "muted",
          "Store pages are not up yet. Links will land here when they are ready."
        )
      );
      mount.append(card);
      return;
    }
    stores.forEach(function (store) {
      const card = el("div", "store-card");
      const link = el("a", "", store.label || store.name || "Store");
      link.href = store.url;
      link.rel = "noopener noreferrer";
      card.append(link);
      mount.append(card);
    });
  }

  function renderLineup(data) {
    const mount = document.querySelector("[data-games-lineup]");
    if (!mount) return;
    const games = Array.isArray(data.games) ? data.games : [];
    mount.replaceChildren();
    games.forEach(function (game) {
      const card = el("a", "game-card");
      card.href = game.href;
      const img = document.createElement("img");
      img.src = game.cover;
      img.alt = game.coverAlt || game.title;
      img.width = 1600;
      img.height = 900;
      const body = el("div", "game-card__body");
      body.append(el("span", "badge", game.statusLabel || "Coming soon"));
      body.append(el("h3", "", game.title));
      body.append(el("p", "muted", game.summary || ""));
      card.append(img, body);
      mount.append(card);
    });
    if (data.moreGamesNote) {
      const note = el("div", "note-card");
      note.append(el("h3", "", "More to splash into"));
      note.append(el("p", "muted", data.moreGamesNote));
      mount.append(note);
    }
  }

  fetch("/data/site.json")
    .then(function (response) {
      if (!response.ok) throw new Error("Could not load site data");
      return response.json();
    })
    .then(function (data) {
      const studio = data.studio || {};
      if (studio.contactEmail) {
        setText("[data-contact-email]", studio.contactEmail);
        document.querySelectorAll("[data-contact-mailto]").forEach(function (node) {
          node.setAttribute("href", "mailto:" + studio.contactEmail);
        });
      }
      if (studio.pressEmail) {
        setText("[data-press-email]", studio.pressEmail);
        document.querySelectorAll("[data-press-mailto]").forEach(function (node) {
          node.setAttribute("href", "mailto:" + studio.pressEmail);
        });
      }
      if (data.moreGamesNote) setText("[data-more-games]", data.moreGamesNote);
      renderLineup(data);
      const featured =
        (data.games || []).find(function (game) {
          return game.featured;
        }) || (data.games || [])[0];
      renderStores(featured);
    })
    .catch(function () {
      /* Static fallback copy already in the HTML. */
    });
})();
