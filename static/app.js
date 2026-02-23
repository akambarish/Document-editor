document.addEventListener("DOMContentLoaded", () => {
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const browseBtn = document.getElementById("browseBtn");
  const fileList = document.getElementById("fileList");
  const fileNames = document.getElementById("fileNames");
  const fileCount = document.getElementById("fileCount");
  const clearBtn = document.getElementById("clearBtn");
  const submitBtn = document.getElementById("submitBtn");
  const resultsSection = document.getElementById("results");
  const metricsDiv = document.getElementById("metrics");
  const detailsList = document.getElementById("detailsList");
  const downloadBtn = document.getElementById("downloadBtn");
  const errorBox = document.getElementById("errorBox");
  const sidebarFormats = document.getElementById("sidebarFormats");

  let selectedFiles = [];

  const CATEGORY_ICONS = {
    Documents: "\u{1F4C4}",
    Spreadsheets: "\u{1F4CA}",
    Presentations: "\u{1F4FD}",
    Images: "\u{1F5BC}",
    Code: "\u{1F4BB}",
    Data: "\u{1F4BE}",
    Email: "\u{2709}",
    Text: "\u{1F4DD}",
    Web: "\u{1F310}",
    Archive: "\u{1F4E6}",
    Other: "\u{1F4CE}",
  };

  const CATEGORY_ORDER = [
    "Documents",
    "Spreadsheets",
    "Presentations",
    "Images",
    "Code",
    "Data",
    "Email",
    "Text",
    "Web",
    "Archive",
    "Other",
  ];

  // ── Sidebar ──────────────────────────────────────────

  fetch("/api/formats")
    .then((r) => r.json())
    .then((data) => renderSidebar(data.categories))
    .catch(() => {
      sidebarFormats.innerHTML =
        '<p class="sidebar-loading">Failed to load formats.</p>';
    });

  function renderSidebar(categories) {
    sidebarFormats.innerHTML = "";
    const orderedKeys = CATEGORY_ORDER.filter((k) => k in categories);
    for (const cat of orderedKeys) {
      const exts = categories[cat];
      const group = document.createElement("div");
      group.className = "format-group";
      const icon = CATEGORY_ICONS[cat] || "";
      group.innerHTML =
        `<div class="format-group-title"><span class="cat-icon">${icon}</span>${cat}</div>` +
        `<div class="format-tags">${exts.map((e) => `<span class="format-tag">${e}</span>`).join("")}</div>`;
      sidebarFormats.appendChild(group);
    }
  }

  // ── Drop zone ────────────────────────────────────────

  browseBtn.addEventListener("click", () => fileInput.click());

  dropzone.addEventListener("click", (e) => {
    if (e.target !== browseBtn) fileInput.click();
  });

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-over");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("drag-over");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-over");
    addFiles(e.dataTransfer.files);
  });

  fileInput.addEventListener("change", () => {
    addFiles(fileInput.files);
    fileInput.value = "";
  });

  clearBtn.addEventListener("click", () => {
    selectedFiles = [];
    refreshFileList();
  });

  function addFiles(newFiles) {
    const existingNames = new Set(selectedFiles.map((f) => f.name));
    for (const f of newFiles) {
      if (!existingNames.has(f.name)) {
        selectedFiles.push(f);
        existingNames.add(f.name);
      }
    }
    refreshFileList();
  }

  function removeFile(index) {
    selectedFiles.splice(index, 1);
    refreshFileList();
  }

  function refreshFileList() {
    if (selectedFiles.length === 0) {
      fileList.classList.add("hidden");
      submitBtn.classList.add("hidden");
      return;
    }

    fileList.classList.remove("hidden");
    submitBtn.classList.remove("hidden");
    fileCount.textContent = `${selectedFiles.length} file${selectedFiles.length > 1 ? "s" : ""} selected`;

    fileNames.innerHTML = "";
    selectedFiles.forEach((f, i) => {
      const li = document.createElement("li");
      const nameSpan = document.createElement("span");
      nameSpan.className = "fname";
      nameSpan.textContent = f.name;

      const sizeSpan = document.createElement("span");
      sizeSpan.className = "fsize";
      sizeSpan.textContent = formatSize(f.size);

      const removeBtn = document.createElement("button");
      removeBtn.className = "fremove";
      removeBtn.textContent = "\u00D7";
      removeBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        removeFile(i);
      });

      li.appendChild(nameSpan);
      li.appendChild(sizeSpan);
      li.appendChild(removeBtn);
      fileNames.appendChild(li);
    });
  }

  function formatSize(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
  }

  // ── Convert ──────────────────────────────────────────

  submitBtn.addEventListener("click", async () => {
    if (selectedFiles.length === 0) return;

    hideError();
    resultsSection.classList.add("hidden");
    downloadBtn.classList.add("hidden");

    submitBtn.disabled = true;
    submitBtn.classList.add("loading");

    const formData = new FormData();
    for (const f of selectedFiles) {
      formData.append("files", f);
    }

    try {
      const res = await fetch("/api/convert", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        showError(data.detail || "Conversion failed.");
        return;
      }

      renderResults(data);
    } catch (err) {
      showError("Network error: " + err.message);
    } finally {
      submitBtn.disabled = false;
      submitBtn.classList.remove("loading");
    }
  });

  // ── Results ──────────────────────────────────────────

  function renderResults(data) {
    metricsDiv.innerHTML = [
      metricCard("Total", data.total, "total"),
      metricCard("Converted", data.converted, "converted"),
      metricCard("Failed", data.failed, "failed"),
      metricCard("Skipped", data.skipped, "skipped"),
    ].join("");

    if (data.converted > 0 && data.job_id) {
      downloadBtn.href = `/api/download/${data.job_id}`;
      downloadBtn.classList.remove("hidden");
    }

    detailsList.innerHTML = "";
    if (data.details && data.details.length) {
      data.details.forEach((d) => {
        const icon =
          d.status === "converted"
            ? "\u2713"
            : d.status === "failed"
              ? "\u2717"
              : "\u23ED";
        const iconStyle =
          d.status === "converted"
            ? "color:var(--green)"
            : d.status === "failed"
              ? "color:var(--red)"
              : "color:var(--yellow)";
        const msg = d.message || d.output || "";
        detailsList.innerHTML += `
          <div class="detail-row">
            <span class="icon" style="${iconStyle}">${icon}</span>
            <span class="name">${esc(d.file)}</span>
            <span class="msg">${esc(msg)}</span>
          </div>`;
      });
    }

    resultsSection.classList.remove("hidden");
  }

  function metricCard(label, value, cls) {
    return `<div class="metric-card ${cls}">
      <div class="value">${value}</div>
      <div class="label">${label}</div>
    </div>`;
  }

  // ── Helpers ──────────────────────────────────────────

  function showError(msg) {
    errorBox.textContent = msg;
    errorBox.classList.remove("hidden");
  }

  function hideError() {
    errorBox.classList.add("hidden");
    errorBox.textContent = "";
  }

  function esc(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  }
});
