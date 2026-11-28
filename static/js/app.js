/**
 * ScholarFinder Directory & Core Search
 */

let allScholarships = [];

document.addEventListener("DOMContentLoaded", () => {
  initDirectory();
  initTrackerState();
});

async function initDirectory() {
  const searchInput = document.getElementById("search-input");
  const clearSearchBtn = document.getElementById("clear-search");
  const filterEdu = document.getElementById("filter-education");
  const filterMajor = document.getElementById("filter-major");
  const filterRenewable = document.getElementById("filter-renewable");
  const filterNeedFree = document.getElementById("filter-need-free");
  const filterPartner = document.getElementById("filter-partner");
  const sortSelect = document.getElementById("sort-select");
  const resetBtn = document.getElementById("reset-filters-btn");

  // Fetch initial scholarships JSON for client filtering
  try {
    const res = await fetch("/api/scholarships");
    const data = await res.json();
    if (data.success) {
      allScholarships = data.scholarships;
    }
  } catch (err) {
    console.error("Failed to load scholarships list", err);
  }

  // Bind event listeners with debounce
  let debounceTimer;
  function triggerFilter() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(applyFilters, 150);
  }

  if (searchInput) {
    searchInput.addEventListener("input", () => {
      if (clearSearchBtn) {
        clearSearchBtn.classList.toggle("hidden", !searchInput.value.trim());
      }
      triggerFilter();
    });
  }

  if (clearSearchBtn) {
    clearSearchBtn.addEventListener("click", () => {
      searchInput.value = "";
      clearSearchBtn.classList.add("hidden");
      triggerFilter();
    });
  }

  [filterEdu, filterMajor, filterRenewable, filterNeedFree, filterPartner, sortSelect].forEach(el => {
    if (el) el.addEventListener("change", triggerFilter);
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", resetFilters);
  }
}

function applyFilters() {
  const searchVal = document.getElementById("search-input")?.value.trim().toLowerCase() || "";
  const eduVal = document.getElementById("filter-education")?.value || "";
  const majorVal = document.getElementById("filter-major")?.value.toLowerCase() || "";
  const renewableVal = document.getElementById("filter-renewable")?.checked || false;
  const needFreeVal = document.getElementById("filter-need-free")?.checked || false;
  const partnerVal = document.getElementById("filter-partner")?.checked || false;
  const sortVal = document.getElementById("sort-select")?.value || "featured";

  const cards = document.querySelectorAll(".scholarship-card");
  let visibleCount = 0;

  // Check if any filters are active to show/hide reset button
  const hasActiveFilters = searchVal || eduVal || majorVal || renewableVal || needFreeVal || partnerVal;
  const resetBtn = document.getElementById("reset-filters-btn");
  if (resetBtn) resetBtn.classList.toggle("hidden", !hasActiveFilters);

  cards.forEach(card => {
    const schId = card.getAttribute("data-id");
    const sch = allScholarships.find(s => s.id === schId);
    if (!sch) return;

    let match = true;

    // Search query
    if (searchVal) {
      const text = `${sch.title} ${sch.provider} ${sch.description} ${sch.majors.join(" ")} ${sch.tags.join(" ")}`.toLowerCase();
      if (!text.includes(searchVal)) match = false;
    }

    // Education
    if (match && eduVal) {
      const edus = sch.education_levels.map(e => e.toLowerCase());
      if (!edus.includes("all") && !edus.includes("all levels") && !edus.some(e => e.includes(eduVal.toLowerCase()))) {
        match = false;
      }
    }

    // Major
    if (match && majorVal) {
      const majors = sch.majors.map(m => m.toLowerCase());
      if (!majors.includes("all majors") && !majors.some(m => m.includes(majorVal))) {
        match = false;
      }
    }

    // Renewable
    if (match && renewableVal && !sch.renewable) {
      match = false;
    }

    // No need required
    if (match && needFreeVal && sch.financial_need === "Required") {
      match = false;
    }

    // Partner verified
    if (match && partnerVal && !sch.is_partner_sponsored) {
      match = false;
    }

    if (match) {
      card.classList.remove("hidden");
      visibleCount++;
    } else {
      card.classList.add("hidden");
    }
  });

  // Re-sort DOM cards
  sortDomCards(sortVal);

  // Update counter & empty state
  const resultCountEl = document.getElementById("result-count");
  if (resultCountEl) {
    resultCountEl.textContent = `Showing ${visibleCount} scholarship${visibleCount === 1 ? '' : 's'}`;
  }

  const noResults = document.getElementById("no-results-state");
  if (noResults) {
    noResults.classList.toggle("hidden", visibleCount > 0);
  }
}

function sortDomCards(sortBy) {
  const container = document.getElementById("scholarships-grid");
  if (!container) return;

  const cardNodes = Array.from(container.children);
  cardNodes.sort((a, b) => {
    const idA = a.getAttribute("data-id");
    const idB = b.getAttribute("data-id");
    const schA = allScholarships.find(s => s.id === idA);
    const schB = allScholarships.find(s => s.id === idB);
    if (!schA || !schB) return 0;

    if (sortBy === "amount_desc") {
      return schB.amount - schA.amount;
    } else if (sortBy === "deadline_asc") {
      return (schA.deadline || "").localeCompare(schB.deadline || "");
    } else if (sortBy === "title_asc") {
      return schA.title.localeCompare(schB.title);
    } else {
      // Featured
      const featA = (schA.featured ? 2 : 0) + (schA.is_partner_sponsored ? 1 : 0);
      const featB = (schB.featured ? 2 : 0) + (schB.is_partner_sponsored ? 1 : 0);
      if (featA !== featB) return featB - featA;
      return schB.amount - schA.amount;
    }
  });

  cardNodes.forEach(node => container.appendChild(node));
}

function resetFilters() {
  const searchInput = document.getElementById("search-input");
  const clearSearchBtn = document.getElementById("clear-search");
  const filterEdu = document.getElementById("filter-education");
  const filterMajor = document.getElementById("filter-major");
  const filterRenewable = document.getElementById("filter-renewable");
  const filterNeedFree = document.getElementById("filter-need-free");
  const filterPartner = document.getElementById("filter-partner");
  const sortSelect = document.getElementById("sort-select");

  if (searchInput) searchInput.value = "";
  if (clearSearchBtn) clearSearchBtn.classList.add("hidden");
  if (filterEdu) filterEdu.value = "";
  if (filterMajor) filterMajor.value = "";
  if (filterRenewable) filterRenewable.checked = false;
  if (filterNeedFree) filterNeedFree.checked = false;
  if (filterPartner) filterPartner.checked = false;
  if (sortSelect) sortSelect.value = "featured";

  applyFilters();
}

// -----------------------------------------------------------
// Quick View Modal
// -----------------------------------------------------------
async function quickViewScholarship(schId) {
  let sch = allScholarships.find(s => s.id === schId);
  if (!sch) {
    try {
      const res = await fetch(`/api/scholarships/${schId}`);
      const data = await res.json();
      if (data.success) sch = data.scholarship;
    } catch (e) {
      return;
    }
  }
  if (!sch) return;

  const content = document.getElementById("quick-view-content");
  if (!content) return;

  content.innerHTML = `
    <div class="space-y-4">
      <div class="flex items-center space-x-2 text-xs font-semibold text-slate-500">
        <span>${sch.provider}</span>
        ${sch.is_partner_sponsored ? '<span class="bg-blue-100 text-blue-700 px-2 py-0.5 rounded text-[10px]">Institutional Partner</span>' : ''}
      </div>

      <h2 class="text-2xl font-bold text-slate-900">${sch.title}</h2>

      <div class="flex flex-wrap items-center gap-3">
        <span class="text-xl font-extrabold text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1 rounded-xl">
          ${sch.amount_display}
        </span>
        <span class="text-xs text-slate-600 font-medium">
          Deadline: <strong>${sch.deadline}</strong>
        </span>
      </div>

      <p class="text-sm text-slate-700 leading-relaxed pt-2">
        ${sch.description}
      </p>

      <div class="pt-3 border-t border-slate-100 grid grid-cols-2 gap-3 text-xs">
        <div>
          <span class="text-slate-400 block font-medium">Education Level</span>
          <span class="font-semibold text-slate-800">${sch.education_levels.join(", ")}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Eligible Majors</span>
          <span class="font-semibold text-slate-800">${sch.majors.join(", ")}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Minimum GPA</span>
          <span class="font-semibold text-slate-800">${sch.min_gpa > 0 ? sch.min_gpa : 'None (Holistic)'}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Financial Need</span>
          <span class="font-semibold text-slate-800">${sch.financial_need}</span>
        </div>
      </div>

      <div class="pt-3 border-t border-slate-100">
        <span class="text-xs font-bold text-slate-700 block mb-2">Application Requirements</span>
        <ul class="list-disc list-inside text-xs text-slate-600 space-y-1">
          ${sch.requirements.map(r => `<li>${r}</li>`).join("")}
        </ul>
      </div>

      <div class="pt-5 border-t border-slate-100 flex items-center justify-between">
        <button onclick="toggleTrackScholarship('${sch.id}')" class="text-xs font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 px-4 py-2.5 rounded-xl transition flex items-center space-x-1.5">
          <i data-lucide="bookmark-plus" class="w-4 h-4"></i>
          <span>Save to Application Tracker</span>
        </button>

        <a href="/scholarship/${sch.id}" class="text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 px-5 py-2.5 rounded-xl transition shadow">
          Full Details & Apply &rarr;
        </a>
      </div>
    </div>
  `;

  document.getElementById("quick-view-modal")?.classList.remove("hidden");
  if (window.lucide) lucide.createIcons();
}

function closeQuickView() {
  document.getElementById("quick-view-modal")?.classList.add("hidden");
}

// -----------------------------------------------------------
// Tracking & Bookmarking (LocalStorage)
// -----------------------------------------------------------
function getTrackedScholarships() {
  try {
    return JSON.parse(localStorage.getItem("scholarfinder_tracked") || "[]");
  } catch (e) {
    return [];
  }
}

function saveTrackedScholarships(items) {
  localStorage.setItem("scholarfinder_tracked", JSON.stringify(items));
  if (typeof updateNavTrackerCount === "function") updateNavTrackerCount();
}

function toggleTrackScholarship(schId, btnElement = null) {
  let tracked = getTrackedScholarships();
  const existingIndex = tracked.findIndex(item => item.id === schId);

  if (existingIndex >= 0) {
    tracked.splice(existingIndex, 1);
    saveTrackedScholarships(tracked);
    showToast("Removed from Application Tracker", "info");
    updateButtonTrackState(schId, false);
  } else {
    const sch = allScholarships.find(s => s.id === schId);
    tracked.push({
      id: schId,
      title: sch ? sch.title : "Scholarship",
      amount_display: sch ? sch.amount_display : "",
      deadline: sch ? sch.deadline : "",
      status: "saved",
      notes: "",
      added_at: new Date().toISOString()
    });
    saveTrackedScholarships(tracked);
    showToast("Added to your Application Tracker!", "success");
    updateButtonTrackState(schId, true);
  }
}

function updateButtonTrackState(schId, isTracked) {
  const cards = document.querySelectorAll(`.scholarship-card[data-id="${schId}"] .track-btn`);
  cards.forEach(btn => {
    if (isTracked) {
      btn.classList.add("bg-emerald-600", "text-white");
      btn.classList.remove("bg-emerald-50", "text-emerald-700");
    } else {
      btn.classList.remove("bg-emerald-600", "text-white");
      btn.classList.add("bg-emerald-50", "text-emerald-700");
    }
  });
}

function initTrackerState() {
  const tracked = getTrackedScholarships();
  tracked.forEach(item => updateButtonTrackState(item.id, true));
}
