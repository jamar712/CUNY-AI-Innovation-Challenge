(function () {
  "use strict";

  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content") || "";

  document.body.addEventListener("htmx:configRequest", function (event) {
    if (csrfToken) {
      event.detail.headers["X-CSRFToken"] = csrfToken;
    }
  });

  function toast(type, message) {
    const region = document.getElementById("toastRegion");
    if (!region) return;
    const el = document.createElement("div");
    el.className = `toast toast-${type || "info"}`;
    el.setAttribute("role", "status");
    el.innerHTML = `<span class="toast-icon">${type === "success" ? "✓" : type === "error" ? "!" : "i"}</span><span></span><button type="button" class="toast-close" aria-label="Dismiss">×</button>`;
    el.querySelector("span:nth-child(2)").textContent = message;
    region.appendChild(el);
    bindToast(el);
  }

  function bindToast(el) {
    const close = el.querySelector(".toast-close");
    if (close) close.addEventListener("click", () => el.remove());
    setTimeout(() => {
      if (el.isConnected) {
        el.style.opacity = "0";
        el.style.transform = "translateY(6px)";
        setTimeout(() => el.remove(), 220);
      }
    }, 5200);
  }

  document.querySelectorAll(".toast").forEach(bindToast);

  document.body.addEventListener("toast", function (event) {
    const detail = event.detail || {};
    toast(detail.type || "info", detail.message || "Done.");
  });

  document.body.addEventListener("htmx:responseError", function (event) {
    const status = event.detail.xhr?.status;
    if (status === 401) return;
    if (status === 403) {
      toast("error", "Only club officers can do that.");
    } else if (status === 422 || status === 400) {
      toast("error", "Please check the form and try again.");
    } else if (status >= 500) {
      toast("error", "Something went wrong. Please try again.");
    }
  });

  document.body.addEventListener("htmx:afterSwap", function (event) {
    const dialog = event.detail.target?.closest?.("dialog");
    if (dialog) dialog.close();
  });

  // Notification popover
  const bellButton = document.getElementById("notificationButton");
  const notificationPanel = document.getElementById("notificationPanel");
  if (bellButton && notificationPanel) {
    bellButton.addEventListener("click", function () {
      notificationPanel.classList.toggle("is-open");
    });
    document.addEventListener("click", function (event) {
      if (!notificationPanel.classList.contains("is-open")) return;
      if (notificationPanel.contains(event.target) || bellButton.contains(event.target)) return;
      notificationPanel.classList.remove("is-open");
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") notificationPanel.classList.remove("is-open");
    });
  }

  // Mobile sidebar
  const sidebar = document.getElementById("sidebar");
  const scrim = document.querySelector(".sidebar-scrim");
  function setSidebar(open) {
    if (!sidebar) return;
    sidebar.classList.toggle("is-open", open);
    scrim?.classList.toggle("is-open", open);
  }
  document.querySelectorAll("[data-sidebar-toggle]").forEach((button) => {
    button.addEventListener("click", () => setSidebar(true));
  });
  document.querySelectorAll("[data-sidebar-close]").forEach((button) => {
    button.addEventListener("click", () => setSidebar(false));
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") setSidebar(false);
  });

  // Dialogs
  document.addEventListener("click", function (event) {
    const openButton = event.target.closest("[data-dialog-open]");
    if (openButton) {
      event.preventDefault();
      const dialog = document.getElementById(openButton.dataset.dialogOpen);
      if (dialog && typeof dialog.showModal === "function") dialog.showModal();
    }
    const closeButton = event.target.closest("[data-dialog-close]");
    if (closeButton) {
      closeButton.closest("dialog")?.close();
    }
    const dialog = event.target.closest("dialog");
    if (dialog && event.target === dialog) dialog.close();
  });

  // Destructive confirmations
  document.addEventListener("submit", function (event) {
    const form = event.target.closest("form[data-confirm]");
    if (form && !window.confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });


  // Search shortcut
  document.addEventListener("keydown", function (event) {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      const search = document.querySelector(".global-search input");
      if (search) {
        event.preventDefault();
        search.focus();
      }
    }
  });

  // Show chosen filename
  document.querySelectorAll('input[type="file"]').forEach((input) => {
    input.addEventListener("change", function () {
      const zone = input.closest(".dropzone");
      if (!zone) return;
      const title = zone.querySelector(".dropzone-title");
      if (title && input.files?.length) title.textContent = input.files[0].name;
    });
  });

  // Carbon-aligned campus picker
  document.querySelectorAll("[data-campus-picker]").forEach(function (form) {
    const trigger = form.querySelector("[data-campus-trigger]");
    const menu = form.querySelector("[data-campus-menu]");
    const search = form.querySelector("[data-campus-search]");
    const options = Array.from(form.querySelectorAll("[data-campus-option]"));
    const empty = form.querySelector("[data-campus-empty]");
    if (!trigger || !menu || !search) return;

    function visibleOptions() {
      return options.filter((option) => !option.hidden);
    }

    function filterOptions() {
      const query = (search.value || "").trim().toLowerCase();
      let visible = 0;
      options.forEach(function (option) {
        const haystack = ((option.dataset.label || "") + " " + (option.dataset.fullName || "")).toLowerCase();
        const matches = !query || haystack.includes(query);
        option.hidden = !matches;
        if (matches) visible += 1;
      });
      if (empty) empty.hidden = visible > 0;
    }

    function openMenu() {
      form.classList.add("is-open");
      document.body.classList.add("campus-picker-open");
      menu.hidden = false;
      trigger.setAttribute("aria-expanded", "true");
      search.value = "";
      filterOptions();
      window.setTimeout(() => search.focus(), 20);
    }

    function closeMenu(returnFocus) {
      form.classList.remove("is-open");
      document.body.classList.remove("campus-picker-open");
      menu.hidden = true;
      trigger.setAttribute("aria-expanded", "false");
      if (returnFocus) trigger.focus();
    }

    trigger.addEventListener("click", function () {
      if (menu.hidden) openMenu();
      else closeMenu(false);
    });

    trigger.addEventListener("keydown", function (event) {
      if (["Enter", " ", "ArrowDown"].includes(event.key)) {
        event.preventDefault();
        openMenu();
      } else if (event.key === "Escape") {
        closeMenu(false);
      }
    });

    search.addEventListener("input", filterOptions);
    search.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        const available = visibleOptions();
        if (available.length) {
          const target = event.key === "ArrowDown" ? available[0] : available[available.length - 1];
          target.focus();
        }
      } else if (event.key === "Enter") {
        event.preventDefault();
        const first = visibleOptions()[0];
        if (first) first.click();
      } else if (event.key === "Escape") {
        if (search.value) {
          search.value = "";
          filterOptions();
        } else {
          closeMenu(true);
        }
      }
    });

    options.forEach(function (option) {
      option.addEventListener("keydown", function (event) {
        const available = visibleOptions();
        const index = available.indexOf(option);
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
          event.preventDefault();
          const next = event.key === "ArrowDown" ? index + 1 : index - 1;
          if (available[next]) available[next].focus();
        } else if (event.key === "Home") {
          event.preventDefault();
          available[0]?.focus();
        } else if (event.key === "End") {
          event.preventDefault();
          available[available.length - 1]?.focus();
        } else if (event.key === "Escape") {
          event.preventDefault();
          closeMenu(true);
        } else if (event.key === "Tab") {
          closeMenu(false);
        }
      });
    });

    document.addEventListener("click", function (event) {
      if (!menu.hidden && !form.contains(event.target)) closeMenu(false);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !menu.hidden) closeMenu(true);
    });
  });

  // Carbon web component buttons do not reliably submit native forms through shadow DOM.
  document.addEventListener("click", function (event) {
    const button = event.target.closest?.('cds-button[type="submit"]');
    if (!button) return;
    const form = button.closest("form");
    if (!form) return;
    event.preventDefault();
    if (typeof form.requestSubmit === "function") form.requestSubmit();
    else form.submit();
  });

  // Mark unread dots when notification panel is opened after loading.
  document.body.addEventListener("htmx:afterSwap", function (event) {
    if (event.detail.target?.id === "notificationPanel") {
      notificationPanel?.classList.add("is-open");
    }
  });
})();
