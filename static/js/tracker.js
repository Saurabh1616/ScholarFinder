/**
 * ScholarFinder India Application Tracker Logic
 */

document.addEventListener("DOMContentLoaded", () => {
  renderTracker();
});

function getTracked() {
  try {
    return JSON.parse(localStorage.getItem("scholarfinder_tracked") || "[]");
  } catch (e) {
    return [];
  }
}

function saveTracked(items) {
  localStorage.setItem("scholarfinder_tracked", JSON.stringify(items));
  if (typeof updateNavTrackerCount === "function") updateNavTrackerCount();
  renderTracker();
}

function renderTracker() {
  const tracked = getTracked();

  const emptyNotice = document.getElementById("empty-tracker-notice");
  const kanbanBoard = document.getElementById("kanban-board");

  if (!tracked || tracked.length === 0) {
    if (emptyNotice) emptyNotice.classList.remove("hidden");
    if (kanbanBoard) kanbanBoard.classList.add("hidden");
    updateStats(0, 0, 0, 0);
    return;
  }

  if (emptyNotice) emptyNotice.classList.add("hidden");
  if (kanbanBoard) kanbanBoard.classList.remove("hidden");

  const savedCol = document.getElementById("col-saved");
  const inProgressCol = document.getElementById("col-in-progress");
  const submittedCol = document.getElementById("col-submitted");
  const awardedCol = document.getElementById("col-awarded");

  savedCol.innerHTML = "";
  inProgressCol.innerHTML = "";
  submittedCol.innerHTML = "";
  awardedCol.innerHTML = "";

  let countSaved = 0;
  let countInProgress = 0;
  let countSubmitted = 0;
  let countAwarded = 0;
  let totalPotentialValue = 0;

  tracked.forEach(item => {
    const status = item.status || "saved";
    
    // Parse approximate numeric value from amount_display if available
    const valMatch = (item.amount_display || "").replace(/[^0-9]/g, "");
    if (valMatch) {
      const parsedVal = parseInt(valMatch, 10);
      if (parsedVal < 100000000) {
        totalPotentialValue += parsedVal;
      }
    }

    const cardHtml = createTrackerCard(item);

    if (status === "saved") {
      savedCol.insertAdjacentHTML("beforeend", cardHtml);
      countSaved++;
    } else if (status === "in_progress") {
      inProgressCol.insertAdjacentHTML("beforeend", cardHtml);
      countInProgress++;
    } else if (status === "submitted") {
      submittedCol.insertAdjacentHTML("beforeend", cardHtml);
      countSubmitted++;
    } else if (status === "awarded") {
      awardedCol.insertAdjacentHTML("beforeend", cardHtml);
      countAwarded++;
    }
  });

  document.getElementById("col-count-saved").textContent = countSaved;
  document.getElementById("col-count-in-progress").textContent = countInProgress;
  document.getElementById("col-count-submitted").textContent = countSubmitted;
  document.getElementById("col-count-awarded").textContent = countAwarded;

  updateStats(tracked.length, countInProgress, countSubmitted, totalPotentialValue);

  if (window.lucide) lucide.createIcons();
}

function createTrackerCard(item) {
  const status = item.status || "saved";

  return `
    <div class="bg-white rounded-xl border border-slate-200 p-4 shadow-sm hover:shadow-md transition space-y-3" id="card-${item.id}">
      
      <div>
        <div class="flex items-start justify-between gap-2">
          <h4 class="text-sm font-bold text-slate-900 leading-snug">
            <a href="/scholarship/${item.id}" class="hover:text-blue-600 transition">${item.title}</a>
          </h4>
          <button onclick="removeTrackedItem('${item.id}')" class="text-slate-400 hover:text-red-600 p-1 rounded" title="Remove">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
          </button>
        </div>

        <div class="mt-1 flex items-center justify-between text-xs">
          <span class="font-bold text-emerald-800">${item.amount_display || 'Verified Indian Grant'}</span>
          <span class="text-slate-500 font-medium">Due: ${item.deadline || 'Ongoing'}</span>
        </div>
      </div>

      <div class="pt-2 border-t border-slate-100">
        <textarea 
          placeholder="Personal notes (Application ID, Tehsildar certificate, Bonafide status)..." 
          rows="2" 
          class="w-full text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-2 focus:bg-white focus:ring-1 focus:ring-blue-500 focus:outline-none resize-none"
          onchange="updateItemNote('${item.id}', this.value)"
        >${item.notes || ''}</textarea>
      </div>

      <div class="pt-1 flex items-center justify-between text-xs">
        <span class="text-[11px] text-slate-400 font-semibold uppercase">Status:</span>
        <select 
          onchange="moveItemStatus('${item.id}', this.value)" 
          class="text-xs font-semibold py-1 px-2 rounded-lg border border-slate-200 bg-slate-50 focus:bg-white focus:ring-1 focus:ring-blue-500"
        >
          <option value="saved" ${status === 'saved' ? 'selected' : ''}>Saved</option>
          <option value="in_progress" ${status === 'in_progress' ? 'selected' : ''}>In Progress</option>
          <option value="submitted" ${status === 'submitted' ? 'selected' : ''}>Submitted</option>
          <option value="awarded" ${status === 'awarded' ? 'selected' : ''}>Awarded / DBT</option>
        </select>
      </div>

    </div>
  `;
}

function moveItemStatus(schId, newStatus) {
  let tracked = getTracked();
  const item = tracked.find(i => i.id === schId);
  if (item) {
    item.status = newStatus;
    saveTracked(tracked);
    showToast(`Updated status to ${newStatus.replace('_', ' ')}`, "success");
  }
}

function updateItemNote(schId, noteText) {
  let tracked = getTracked();
  const item = tracked.find(i => i.id === schId);
  if (item) {
    item.notes = noteText;
    localStorage.setItem("scholarfinder_tracked", JSON.stringify(tracked));
    showToast("Notes saved", "info");
  }
}

function removeTrackedItem(schId) {
  if (!confirm("Remove this scholarship from your tracker?")) return;
  let tracked = getTracked();
  tracked = tracked.filter(i => i.id !== schId);
  saveTracked(tracked);
  showToast("Scholarship removed from tracker", "info");
}

function updateStats(total, inProg, sub, totalVal) {
  const totalEl = document.getElementById("stat-total-tracked");
  const inProgEl = document.getElementById("stat-in-progress");
  const subEl = document.getElementById("stat-submitted");
  const valEl = document.getElementById("stat-potential-value");

  if (totalEl) totalEl.textContent = total;
  if (inProgEl) inProgEl.textContent = inProg;
  if (subEl) subEl.textContent = sub;
  
  if (valEl) {
    if (totalVal >= 10000000) {
      valEl.textContent = `₹${(totalVal / 10000000).toFixed(2)} Cr`;
    } else if (totalVal >= 100000) {
      valEl.textContent = `₹${(totalVal / 100000).toFixed(2)} Lakhs`;
    } else {
      valEl.textContent = `₹${totalVal.toLocaleString()}`;
    }
  }
}

function exportTrackerCSV() {
  const tracked = getTracked();
  if (tracked.length === 0) {
    alert("No scholarships in your tracker yet!");
    return;
  }

  let csvContent = "data:text/csv;charset=utf-8,";
  csvContent += "ID,Title,Award_INR,Deadline,Status,Notes\n";

  tracked.forEach(item => {
    const row = [
      `"${item.id}"`,
      `"${(item.title || '').replace(/"/g, '""')}"`,
      `"${item.amount_display || ''}"`,
      `"${item.deadline || ''}"`,
      `"${item.status || 'saved'}"`,
      `"${(item.notes || '').replace(/"/g, '""')}"`
    ];
    csvContent += row.join(",") + "\n";
  });

  const encodedUri = encodeURI(csvContent);
  const link = document.createElement("a");
  link.setAttribute("href", encodedUri);
  link.setAttribute("download", `scholarfinder_india_tracker_${new Date().toISOString().slice(0, 10)}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

function downloadICSCalendar() {
  const tracked = getTracked();
  if (tracked.length === 0) {
    alert("No scholarships in your tracker to export!");
    return;
  }

  let icsLines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//ScholarFinder India//Indian Scholarship Deadlines//EN",
    "CALSCALE:GREGORIAN"
  ];

  tracked.forEach(item => {
    if (!item.deadline) return;
    const cleanDate = item.deadline.replace(/-/g, "");
    icsLines.push("BEGIN:VEVENT");
    icsLines.push(`SUMMARY:Scholarship Deadline: ${item.title}`);
    icsLines.push(`DESCRIPTION:ScholarFinder India deadline for ${item.title} (${item.amount_display})`);
    icsLines.push(`DTSTART;VALUE=DATE:${cleanDate}`);
    icsLines.push(`DTEND;VALUE=DATE:${cleanDate}`);
    icsLines.push(`STATUS:CONFIRMED`);
    icsLines.push("END:VEVENT");
  });

  icsLines.push("END:VCALENDAR");

  const icsData = "data:text/calendar;charset=utf8," + encodeURIComponent(icsLines.join("\r\n"));
  const link = document.createElement("a");
  link.setAttribute("href", icsData);
  link.setAttribute("download", "indian_scholarship_deadlines.ics");
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}
