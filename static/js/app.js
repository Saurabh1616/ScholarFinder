/**
 * ScholarFinder India Directory & Core Search
 */

let allScholarships = [];

document.addEventListener("DOMContentLoaded", () => {
  initDirectory();
  initTrackerState();
});

async function initDirectory() {
  const searchInput = document.getElementById("search-input");
  const clearSearchBtn = document.getElementById("clear-search");
  const filterDomicile = document.getElementById("filter-domicile");
  const filterEdu = document.getElementById("filter-education");
  const filterPortal = document.getElementById("filter-portal");
  const filterUpcoming = document.getElementById("filter-upcoming");
  const filterGirls = document.getElementById("filter-girls");
  const filterRenewable = document.getElementById("filter-renewable");
  const filterPartner = document.getElementById("filter-partner");
  const resetBtn = document.getElementById("reset-filters-btn");

  try {
    const res = await fetch("/api/scholarships");
    const data = await res.json();
    if (data.success) {
      allScholarships = data.scholarships;
    }
  } catch (err) {
    console.error("Failed to load scholarships list", err);
  }

  let debounceTimer;
  function triggerFilter() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(applyFilters, 120);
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

  [filterDomicile, filterEdu, filterPortal, filterUpcoming, filterGirls, filterRenewable, filterPartner].forEach(el => {
    if (el) el.addEventListener("change", triggerFilter);
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", resetFilters);
  }
}

function applyFilters() {
  const searchVal = document.getElementById("search-input")?.value.trim().toLowerCase() || "";
  const domicileVal = document.getElementById("filter-domicile")?.value.toLowerCase() || "";
  const eduVal = document.getElementById("filter-education")?.value || "";
  const portalVal = document.getElementById("filter-portal")?.value.toLowerCase() || "";
  const upcomingVal = document.getElementById("filter-upcoming")?.checked || false;
  const girlsVal = document.getElementById("filter-girls")?.checked || false;
  const renewableVal = document.getElementById("filter-renewable")?.checked || false;
  const partnerVal = document.getElementById("filter-partner")?.checked || false;

  const cards = document.querySelectorAll(".scholarship-card");
  let visibleCount = 0;

  const hasActiveFilters = searchVal || domicileVal || eduVal || portalVal || upcomingVal || girlsVal || renewableVal || partnerVal;
  const resetBtn = document.getElementById("reset-filters-btn");
  if (resetBtn) resetBtn.classList.toggle("hidden", !hasActiveFilters);

  cards.forEach(card => {
    const schId = card.getAttribute("data-id");
    const sch = allScholarships.find(s => s.id === schId);
    if (!sch) return;

    let match = true;

    // Search query
    if (searchVal) {
      const text = `${sch.title} ${sch.provider} ${sch.description} ${sch.majors.join(" ")} ${sch.locations.join(" ")} ${sch.portal_type} ${sch.tags.join(" ")}`.toLowerCase();
      if (!text.includes(searchVal)) match = false;
    }

    // State Domicile
    if (match && domicileVal) {
      const locs = sch.locations.map(l => l.toLowerCase());
      if (!locs.includes("all india") && !locs.some(l => l.includes(domicileVal))) {
        match = false;
      }
    }

    // Education
    if (match && eduVal) {
      const edus = sch.education_levels.map(e => e.toLowerCase());
      if (!edus.includes("all") && !edus.some(e => e.includes(eduVal.toLowerCase()))) {
        match = false;
      }
    }

    // Portal Type
    if (match && portalVal) {
      if (!sch.portal_type.toLowerCase().includes(portalVal)) {
        match = false;
      }
    }

    // Upcoming Schemes
    if (match && upcomingVal && !sch.is_upcoming) {
      match = false;
    }

    // Girls Only
    if (match && girlsVal && sch.gender_preference !== "Girls Only") {
      match = false;
    }

    // Renewable
    if (match && renewableVal && !sch.renewable) {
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

  const resultCountEl = document.getElementById("result-count");
  if (resultCountEl) {
    resultCountEl.textContent = `Showing ${visibleCount} scholarship${visibleCount === 1 ? '' : 's'}`;
  }

  const noResults = document.getElementById("no-results-state");
  if (noResults) {
    noResults.classList.toggle("hidden", visibleCount > 0);
  }
}

function resetFilters() {
  const searchInput = document.getElementById("search-input");
  const clearSearchBtn = document.getElementById("clear-search");
  const filterDomicile = document.getElementById("filter-domicile");
  const filterEdu = document.getElementById("filter-education");
  const filterPortal = document.getElementById("filter-portal");
  const filterUpcoming = document.getElementById("filter-upcoming");
  const filterGirls = document.getElementById("filter-girls");
  const filterRenewable = document.getElementById("filter-renewable");
  const filterPartner = document.getElementById("filter-partner");

  if (searchInput) searchInput.value = "";
  if (clearSearchBtn) clearSearchBtn.classList.add("hidden");
  if (filterDomicile) filterDomicile.value = "";
  if (filterEdu) filterEdu.value = "";
  if (filterPortal) filterPortal.value = "";
  if (filterUpcoming) filterUpcoming.checked = false;
  if (filterGirls) filterGirls.checked = false;
  if (filterRenewable) filterRenewable.checked = false;
  if (filterPartner) filterPartner.checked = false;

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

  const incomeCap = sch.max_annual_income > 0 ? `Under ₹${(sch.max_annual_income / 100000).toFixed(1)} Lakhs/year` : "No Income Cap";

  content.innerHTML = `
    <div class="space-y-4">
      <div class="flex items-center gap-2 text-sm text-slate-500 pr-8">
        <span>${sch.provider}</span>
        <span>&middot;</span><span>${sch.portal_type}</span>
        ${sch.is_upcoming ? '<span class="text-blue-700 bg-blue-50 px-2 py-0.5 rounded-full">Upcoming</span>' : ''}
      </div>

      <h2 class="text-2xl font-semibold text-slate-900">${sch.title}</h2>

      <div class="flex flex-wrap items-center gap-3">
        <span class="text-lg font-semibold text-slate-900">
          ${sch.amount_display}
        </span>
        <span class="text-sm text-slate-500">
          Due ${sch.deadline}
        </span>
      </div>

      <p class="text-sm text-slate-700 leading-relaxed pt-2">
        ${sch.description}
      </p>

      <div class="pt-3 border-t border-slate-100 grid grid-cols-2 gap-3 text-xs">
        <div>
          <span class="text-slate-400 block font-medium">State Domicile</span>
          <span class="font-semibold text-slate-800">${sch.locations.join(", ")}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Annual Family Income Limit</span>
          <span class="font-semibold text-slate-800">${incomeCap}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Minimum Percentage / Cutoff</span>
          <span class="font-semibold text-slate-800">${sch.min_percentage > 0 ? sch.min_percentage + '%' : 'None'}</span>
        </div>
        <div>
          <span class="text-slate-400 block font-medium">Gender Preference</span>
          <span class="font-semibold text-slate-800">${sch.gender_preference}</span>
        </div>
      </div>

      <div class="pt-3 border-t border-slate-100">
        <span class="text-sm font-medium text-slate-900 block mb-2">Documents needed</span>
        <ul class="list-disc list-inside text-xs text-slate-600 space-y-1">
          ${sch.requirements.map(r => `<li>${r}</li>`).join("")}
        </ul>
      </div>

      <div class="pt-5 border-t border-slate-100 flex items-center justify-between">
        <button onclick="toggleTrackScholarship('${sch.id}')" class="text-sm text-slate-800 bg-white hover:bg-slate-50 border border-slate-200 h-10 px-4 rounded-md transition inline-flex items-center gap-1.5">
          <i data-lucide="bookmark-plus" class="w-4 h-4"></i>
          <span>Save</span>
        </button>

        <a href="/scholarship/${sch.id}" class="text-sm font-medium text-white bg-slate-900 hover:bg-slate-800 h-10 px-5 rounded-md transition inline-flex items-center">
          View details &rarr;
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
    showToast("Removed from your tracker", "info");
    updateButtonTrackState(schId, false);
  } else {
    const sch = allScholarships.find(s => s.id === schId);
    tracked.push({
      id: schId,
      title: sch ? sch.title : "Indian Scholarship",
      amount_display: sch ? sch.amount_display : "",
      deadline: sch ? sch.deadline : "",
      status: "saved",
      notes: "",
      added_at: new Date().toISOString()
    });
    saveTrackedScholarships(tracked);
    showToast("Saved to your tracker", "success");
    updateButtonTrackState(schId, true);
  }
}

function updateButtonTrackState(schId, isTracked) {
  const cards = document.querySelectorAll(`.scholarship-card[data-id="${schId}"] .track-btn`);
  cards.forEach(btn => {
    if (isTracked) {
      btn.classList.add("bg-slate-900", "text-white", "border-slate-900");
      btn.classList.remove("bg-white", "text-slate-600");
    } else {
      btn.classList.remove("bg-slate-900", "text-white", "border-slate-900");
      btn.classList.add("bg-white", "text-slate-600");
    }
  });
}

function initTrackerState() {
  const tracked = getTrackedScholarships();
  tracked.forEach(item => updateButtonTrackState(item.id, true));
}
