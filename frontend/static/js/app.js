window.showSpecifications = function (select) {
  const name = select.options[select.selectedIndex]?.dataset.name;
  document.querySelectorAll(".spec-section").forEach((section) => {
    section.hidden = section.dataset.category !== name;
    section.querySelectorAll("input").forEach((input) => {
      input.disabled = section.hidden;
    });
  });
};

document.addEventListener("DOMContentLoaded", () => {
  const attachImageFallback = (image) => {
    image.addEventListener("error", () => {
      if (image.dataset.fallbackApplied === "true") return;
      image.dataset.fallbackApplied = "true";
      image.src = image.dataset.fallbackSrc;
    });
  };
  document.querySelectorAll(".js-fallback-image").forEach(attachImageFallback);

  const imageUrlInput = document.getElementById("imageUrl");
  const imagePreview = document.getElementById("productImagePreview");
  if (imageUrlInput && imagePreview) {
    const isAllowedImageUrl = (value) => {
      if (!value) return true;
      if (/\s|\\/.test(value)) return false;
      if (value.startsWith("/")) return !value.startsWith("//");
      try {
        const parsed = new URL(value);
        return ["http:", "https:"].includes(parsed.protocol) && Boolean(parsed.hostname);
      } catch {
        return false;
      }
    };
    const refreshImagePreview = () => {
      const value = imageUrlInput.value.trim();
      const valid = isAllowedImageUrl(value) && value.length <= 255;
      imageUrlInput.setCustomValidity(
        valid ? "" : "Enter an HTTP(S) image URL or a root-relative path.",
      );
      imagePreview.dataset.fallbackApplied = "false";
      imagePreview.src = valid && value ? value : imagePreview.dataset.fallbackSrc;
    };
    imageUrlInput.addEventListener("input", refreshImagePreview);
    refreshImagePreview();
  }

  let confirmForm = null;
  document.querySelectorAll("[data-confirm-form]").forEach((button) => {
    button.addEventListener("click", () => {
      confirmForm = document.querySelector(button.dataset.confirmForm);
      document.getElementById("confirmModalMessage").textContent =
        button.dataset.confirmMessage || "Are you sure you want to continue?";
      bootstrap.Modal.getOrCreateInstance(
        document.getElementById("confirmModal"),
      ).show();
    });
  });
  document
    .getElementById("confirmModalAction")
    ?.addEventListener("click", () => confirmForm?.submit());

  document.querySelectorAll(".toast-close").forEach((button) => {
    button.addEventListener("click", () =>
      button.closest(".toast-item")?.remove(),
    );
  });

  const sidebar = document.getElementById("adminSidebar");
  document.getElementById("sidebarToggle")?.addEventListener("click", () => {
    sidebar?.classList.toggle("open");
  });

  const compareTray = document.getElementById("compareTray");
  if (compareTray) {
    const storageKey = "sps-es-compare-products";
    let selected = [];
    try {
      const saved = JSON.parse(sessionStorage.getItem(storageKey) || "[]");
      selected = Array.isArray(saved)
        ? [...new Set(saved.map(Number).filter(Number.isInteger))].slice(0, 3)
        : [];
    } catch (error) {
      sessionStorage.removeItem(storageKey);
    }

    const renderCompareTray = () => {
      const count = document.getElementById("compareTrayCount");
      const link = document.getElementById("compareTrayLink");
      compareTray.hidden = selected.length === 0;
      if (count) count.textContent = `${selected.length} product${selected.length === 1 ? "" : "s"} selected`;
      if (link) {
        const query = selected.map((id) => `product=${encodeURIComponent(id)}`).join("&");
        link.href = `${link.pathname}${query ? `?${query}` : ""}`;
        link.classList.toggle("disabled", selected.length < 2);
        link.setAttribute("aria-disabled", String(selected.length < 2));
      }
      sessionStorage.setItem(storageKey, JSON.stringify(selected));
      document.querySelectorAll(".compare-toggle").forEach((button) => {
        const id = Number(button.dataset.compareProduct);
        const active = selected.includes(id);
        button.textContent = active ? "Remove from compare" : "Add to compare";
        button.setAttribute("aria-pressed", String(active));
      });
    };

    document.querySelectorAll(".compare-toggle").forEach((button) => {
      button.addEventListener("click", () => {
        const id = Number(button.dataset.compareProduct);
        if (selected.includes(id)) {
          selected = selected.filter((item) => item !== id);
        } else if (selected.length < 3) {
          selected.push(id);
        } else {
          button.textContent = "Up to 3 products";
          return;
        }
        renderCompareTray();
      });
    });
    document.getElementById("compareClear")?.addEventListener("click", () => {
      selected = [];
      renderCompareTray();
    });
    renderCompareTray();
  }

  document.querySelectorAll(".password-toggle").forEach((button) => {
    button.addEventListener("click", () => {
      const input = document.querySelector(button.dataset.target);
      if (!input) return;
      input.type = input.type === "password" ? "text" : "password";
      button.setAttribute(
        "aria-label",
        input.type === "password" ? "Show password" : "Hide password",
      );
    });
  });

  document
    .getElementById("loginForm")
    ?.addEventListener("submit", (event) => {
      const button = event.currentTarget.querySelector("button[type=submit]");
      if (button) {
        button.disabled = true;
        button.querySelector("span").textContent =
          button.dataset.loadingText || "Please wait...";
      }
    });

  const panels = Array.from(document.querySelectorAll(".wizard-panel"));
  if (panels.length) {
    let current = 0;
    const indicators = Array.from(document.querySelectorAll(".wizard-step"));
    const showPanel = (index) => {
      current = Math.max(0, Math.min(panels.length - 1, index));
      panels.forEach((panel, panelIndex) =>
        panel.classList.toggle("active", panelIndex === current),
      );
      indicators.forEach((indicator, indicatorIndex) =>
        indicator.classList.toggle("active", indicatorIndex === current),
      );
      document
        .querySelector(".wizard-shell")
        ?.scrollIntoView({ behavior: "smooth", block: "start" });
      const submit = document.getElementById("wizardSubmit");
      const next = document.querySelector("[data-wizard-next]");
      const back = document.querySelector("[data-wizard-back]");
      if (submit && next) {
        submit.classList.toggle("d-none", current !== panels.length - 1);
        next.classList.toggle("d-none", current === panels.length - 1);
      }
      if (back) back.classList.toggle("d-none", current === 0);
      updateReview();
    };
    document.querySelectorAll("[data-wizard-next]").forEach((button) => {
      button.addEventListener("click", () => {
        const panel = panels[current];
        const required = panel.querySelectorAll("[required]");
        for (const field of required) {
          if (!field.checkValidity()) {
            field.reportValidity();
            return;
          }
        }
        showPanel(current + 1);
      });
    });
    document.querySelectorAll("[data-wizard-back]").forEach((button) => {
      button.addEventListener("click", () => showPanel(current - 1));
    });

    const updateReview = () => {
      const category = document.querySelector(
        "input[name='category_id']:checked",
      );
      const categoryName = category?.dataset.name || "Not selected";
      const setText = (id, value) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value || "Not specified";
      };
      setText("reviewCategory", categoryName);
      setText(
        "reviewBudget",
        `USD ${document.querySelector("#budget_min")?.value || "0"} - ${document.querySelector("#budget_max")?.value || "0"}`,
      );
      setText(
        "reviewPurpose",
        document.querySelector("input[name='purpose']:checked")?.value ||
          "Not selected",
      );
      setText(
        "reviewBrand",
        document.querySelector("#preferred_brand")?.value || "Any brand",
      );

      const specContainer = document.getElementById("reviewSpecifications");
      if (specContainer) {
        const values = Array.from(
          document.querySelectorAll(
            ".wizard-panel.active input:not([type=hidden]), .spec-section:not([hidden]) input",
          ),
        )
          .filter(
            (input) => input.name?.startsWith("spec_") && input.value.trim(),
          )
          .map((input) => `${input.id.replace("spec_", "")}: ${input.value}`);
        specContainer.textContent = values.length
          ? values.join(", ")
          : "No additional requirements";
      }
    };

    document.querySelectorAll(".category-card").forEach((card) => {
      card.addEventListener("click", () => {
        document
          .querySelectorAll(".category-card")
          .forEach((item) => item.classList.remove("selected"));
        card.classList.add("selected");
        const name = card.querySelector("input")?.dataset.name;
        document.querySelectorAll(".spec-section").forEach((section) => {
          const visible = section.dataset.category === name;
          section.hidden = !visible;
          section.querySelectorAll("input").forEach((input) => {
            input.disabled = !visible;
          });
        });
        updateReview();
      });
    });
    showPanel(0);

    document.querySelector(".wizard-shell")?.addEventListener("submit", (event) => {
      const submit = document.getElementById("wizardSubmit");
      if (submit) {
        submit.disabled = true;
        submit.textContent = "Finding recommendations...";
      }
    });
  }
});
