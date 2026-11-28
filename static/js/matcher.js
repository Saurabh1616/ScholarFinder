/**
 * ScholarFinder India Matcher Frontend Logic
 */

let currentMatchResults = [];

async function handleMatchSubmit(e) {
  e.preventDefault();

  const loadingEl = document.getElementById("matching-loading");
  const resultsEl = document.getElementById("results-container");
  const submitBtn = document.getElementById("match-submit-btn");

  const payload = {
    education_level: document.getElementById("student-education").value,
    percentage: parseFloat(document.getElementById("student-percentage").value),
    major: document.getElementById("student-major").value,
    target_award_min: parseFloat(document.getElementById("student-target-award").value),
    state_domicile: document.getElementById("student-domicile").value,
    social_category: document.getElementById("student-category").value,
    annual_family_income: parseFloat(document.getElementById("student-income").value),
    gender: document.getElementById("student-gender").value,
    is_specially_abled: document.getElementById("student-pwd").checked,
    is_single_girl_child: document.getElementById("student-single-girl").checked,
    eligible_only: false,
    sort_by: "score"
  };

  loadingEl.classList.remove("hidden");
  resultsEl.classList.add("hidden");
  submitBtn.disabled = true;

  try {
    const res = await fetch("/api/match", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (data.success) {
      currentMatchResults = data.matches;
      
      document.getElementById("match-headline").textContent = `We found ${data.total_matched} tailored Indian scholarships!`;
      document.getElementById("metric-potential-funding").textContent = data.total_potential_funding_formatted;
      document.getElementById("metric-top-matches").textContent = data.top_matches_count;

      filterMatchedCards();

      loadingEl.classList.add("hidden");
      resultsEl.classList.remove("hidden");
      resultsEl.scrollIntoView({ behavior: "smooth" });
    } else {
      alert("Error calculating matches: " + (data.error || "Unknown error"));
      loadingEl.classList.add("hidden");
    }
  } catch (err) {
    console.error("Match error", err);
    alert("Connection error. Please try again.");
    loadingEl.classList.add("hidden");
  } finally {
    submitBtn.disabled = false;
  }
}

function filterMatchedCards() {
  const eligibleOnly = document.getElementById("toggle-eligible-only")?.checked ?? false;
  const listEl = document.getElementById("matched-cards-list");
  if (!listEl) return;

  const filtered = currentMatchResults.filter(item => {
    if (eligibleOnly && !item.is_eligible) return false;
    return true;
  });

  if (filtered.length === 0) {
    listEl.innerHTML = `
      <div class="bg-white rounded-2xl p-8 border border-slate-200 text-center">
        <p class="text-sm font-semibold text-slate-700">No scholarships matched 100% of the strict cutoff and domicile criteria.</p>
        <p class="text-xs text-slate-500 mt-1">Uncheck "Show 100% Eligible Only" to view near-matches and private CSR grants.</p>
      </div>
    `;
    return;
  }

  listEl.innerHTML = filtered.map(item => renderMatchCard(item)).join("");
  if (window.lucide) lucide.createIcons();
}

function renderMatchCard(item) {
  const sch = item.scholarship;
  const score = item.match_score;
  const bd = item.breakdown;

  let scoreClass = "score-gradient-high";
  if (score < 60) scoreClass = "score-gradient-low";
  else if (score < 80) scoreClass = "score-gradient-mid";

  return `
    <div class="bg-white rounded-2xl border border-slate-200 p-6 card-hover shadow-sm">
      <div class="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        
        <!-- Left details -->
        <div class="space-y-2 flex-1">
          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="font-bold text-slate-700">${sch.provider}</span>
            <span class="bg-blue-100 text-blue-800 font-semibold px-2 py-0.5 rounded text-[10px]">${sch.portal_type}</span>
            ${sch.is_partner_sponsored ? '<span class="bg-blue-50 text-blue-700 border border-blue-200 font-bold px-2 py-0.5 rounded text-[10px]">Verified Partner</span>' : ''}
            ${item.is_eligible ? '<span class="bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded text-[10px]">100% Eligible</span>' : '<span class="bg-amber-100 text-amber-800 font-medium px-2 py-0.5 rounded text-[10px]">Near Match</span>'}
            ${sch.is_upcoming ? '<span class="bg-indigo-600 text-white font-extrabold px-2 py-0.5 rounded text-[10px]">UPCOMING</span>' : ''}
          </div>

          <h3 class="text-xl font-bold text-slate-900 leading-snug">
            <a href="/scholarship/${sch.id}" class="hover:text-blue-600 transition">${sch.title}</a>
          </h3>

          <div class="flex flex-wrap items-center gap-3">
            <span class="text-base font-extrabold text-emerald-800 bg-emerald-50 border border-emerald-200 px-3 py-1 rounded-lg">
              ${sch.amount_display}
            </span>
            <span class="text-xs text-slate-500 font-medium">
              Deadline: <strong>${sch.deadline}</strong> (${sch.days_remaining !== null ? sch.days_remaining + ' days remaining' : 'Ongoing'})
            </span>
            <span class="text-xs text-slate-500 font-medium">
              Domicile: <strong>${sch.locations.join(', ')}</strong>
            </span>
          </div>

          <p class="text-xs text-slate-600 leading-relaxed pt-1">
            ${sch.description}
          </p>

          <!-- Why you matched strengths list -->
          <div class="pt-3 border-t border-slate-100">
            <span class="text-[11px] font-bold text-slate-500 uppercase tracking-wide block mb-1.5">Key Eligibility Matches</span>
            <div class="flex flex-wrap gap-1.5 text-xs">
              ${bd.strengths.slice(0, 4).map(str => `
                <span class="inline-flex items-center text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-md font-medium text-[11px]">
                  <i data-lucide="check" class="w-3 h-3 mr-1 text-emerald-600"></i>
                  ${str}
                </span>
              `).join("")}
            </div>
          </div>
        </div>

        <!-- Right: Score Gauge & Actions -->
        <div class="sm:w-56 sm:border-l sm:border-slate-100 sm:pl-6 flex flex-col items-center justify-between space-y-4">
          
          <div class="text-center w-full">
            <div class="w-20 h-20 rounded-2xl ${scoreClass} flex flex-col items-center justify-center mx-auto shadow-md">
              <span class="text-2xl font-black">${score}%</span>
              <span class="text-[9px] uppercase font-bold tracking-wider opacity-90">Match</span>
            </div>
            
            <!-- Breakdown miniature bars -->
            <div class="mt-3 space-y-1 text-[10px] text-slate-500 text-left">
              <div class="flex justify-between">
                <span>Education:</span>
                <span class="font-bold text-slate-700">${bd.education_score}/25</span>
              </div>
              <div class="flex justify-between">
                <span>Cutoff & Marks:</span>
                <span class="font-bold text-slate-700">${bd.academic_score}/20</span>
              </div>
              <div class="flex justify-between">
                <span>Income Limit:</span>
                <span class="font-bold text-slate-700">${bd.income_score}/15</span>
              </div>
              <div class="flex justify-between">
                <span>State Domicile:</span>
                <span class="font-bold text-slate-700">${bd.domicile_score}/10</span>
              </div>
            </div>
          </div>

          <!-- Action buttons -->
          <div class="w-full space-y-2 pt-2">
            <a href="/scholarship/${sch.id}" class="w-full block text-center bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs py-2.5 rounded-xl shadow transition">
              View & Apply on Portal
            </a>
            <button onclick="toggleTrackScholarship('${sch.id}')" class="w-full text-center text-xs font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 py-2 rounded-xl transition">
              Save to Tracker
            </button>
          </div>

        </div>

      </div>
    </div>
  `;
}

function scrollToWizard() {
  document.getElementById("wizard-container")?.scrollIntoView({ behavior: "smooth" });
}
