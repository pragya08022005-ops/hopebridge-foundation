// Public address of the backend. Never put passwords or secret keys in this file.
const API_URL = "http://localhost:8000/api";

// Text from the database is escaped before it goes into innerHTML (prevents script injection)
const esc = (v) => String(v).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);
const photo = (id, w = 800) => `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&w=${w}&q=75`;

/* ---------- Demonstration data ---------- */
const work = [
  { title: "Child education", img: "1503676260728-1c00da094a0b", text: "Learning support, books and safe study spaces.", more: "Volunteers run after-school reading circles, mentoring and school supply drives." },
  { title: "Women empowerment", img: "1573164713988-8665fc963095", text: "Skills, confidence and paths to income.", more: "Workshops cover digital literacy, money management and small enterprise." },
  { title: "Environmental protection", img: "1542601906990-b4d3fb778b09", text: "Greener neighbourhoods, one action at a time.", more: "Activities include tree planting, clean-up days and waste segregation training." },
  { title: "Community development", img: "1593113598332-cd288d649433", text: "Local solutions to everyday needs.", more: "Residents set priorities for health camps, food support and shared spaces." },
];
const campaigns = [
  { title: "Books for every child", goals: ["Stock ten reading corners", "Run weekly reading circles"], meaning: "Sample money pledged towards books and shelves.", img: "1497486751825-1233686d5d80", text: "Stock ten village reading corners.", raised: 6800, goal: 10000 },
  { title: "Plant 5,000 trees", goals: ["Plant native saplings", "Train local caretakers"], meaning: "Sample count of saplings planted, not survival.", img: "1542601906990-b4d3fb778b09", text: "Restore shade and green cover.", raised: 2100, goal: 5000, unit: "trees" },
  { title: "Skills for women", goals: ["Offer 200 training places", "Teach digital and money skills"], meaning: "Sample count of places funded, not course completions.", img: "1573164713988-8665fc963095", text: "Fund places on a training programme.", raised: 164, goal: 200, unit: "places" },
];
const stats = {
  aboutStats: [[8, "Years of service"], [32, "Villages reached"], [45, "Partner schools"]],
  impactStats: [[25000, "People reached"], [120, "Community projects"], [850, "Volunteers"], [60, "Educational initiatives"]],
};
const quotes = [
  ["The reading circle made my daughter excited about school.", "Meera, parent"],
  ["The training gave me the confidence to start selling my work.", "Asha, participant"],
  ["Weekends here showed me how much neighbours can do together.", "Daniel, volunteer"],
];
const gallery = [
  ["1559027615-cd4628902d4a", "Volunteers working together"],
  ["1488521787991-ed7bbaae773c", "Children in a community"],
  ["1469571486292-0ba58a3f068b", "Hands joined in support"],
  ["1532629345422-7515f3d16bb6", "Hands offering help"],
  ["1497486751825-1233686d5d80", "Learning in a classroom"],
];

/* ---------- Rendering ---------- */
const card = (item, extra) => `
  <article class="card">
    <div class="photo"><img src="${photo(item.img)}" alt="${item.title}" loading="lazy"></div>
    <div class="body"><h3>${item.title}</h3><p>${item.text}</p>${extra}</div>
  </article>`;

$("#workGrid").innerHTML = work.map((w, i) =>
  card(w, `<button class="btn green" data-work="${i}" aria-haspopup="dialog">Learn More</button>`)).join("");

function renderCampaigns(list) {
  $("#campaignGrid").innerHTML = list.map((raw) => {
    const c = { ...raw, title: esc(raw.title), text: esc(raw.text), meaning: esc(raw.meaning), img: esc(raw.img),
      unit: raw.unit && esc(raw.unit), goals: raw.goals.map(esc) };
    const pct = Math.round((c.raised / c.goal) * 100);
    const amount = c.unit
      ? `${c.raised.toLocaleString()} of ${c.goal.toLocaleString()} ${c.unit}`
      : `$${c.raised.toLocaleString()} of $${c.goal.toLocaleString()}`;
    return card(c, `<h4>Objectives</h4><ul>${c.goals.map((g) => `<li>${g}</li>`).join("")}</ul>
      <progress max="100" value="${pct}" aria-label="${c.title} progress"></progress>
      <p><strong>${pct}%</strong> (${amount}, demo)</p><p><small>What this shows: ${c.meaning}</small></p>
      <button class="btn gold donate" aria-label="Donate to ${c.title} (demo)">Donate (demo)</button>`);
  }).join("");
}
function renderStats(id, list) {
  $("#" + id).innerHTML = list.map(([n, label]) =>
    `<div><strong data-count="${Number(n)}">${Number(n).toLocaleString()}</strong>${esc(label)}</div>`).join("");
}
renderCampaigns(campaigns); // built-in content shows at once, and stays if the API is offline
for (const [id, list] of Object.entries(stats)) renderStats(id, list);
$("#quotes").innerHTML = quotes.map(([q, who]) =>
  `<blockquote><p>“${q}”</p><footer>${who} (fictional)</footer></blockquote>`).join("");
$("#gallery").innerHTML = gallery.map(([id, alt]) =>
  `<button data-photo="${id}" aria-label="Enlarge: ${alt}"><img src="${photo(id)}" alt="${alt}" loading="lazy"></button>`).join("");
$("#year").textContent = new Date().getFullYear();

// If a photo fails to load, leave a plain green placeholder
document.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.style.visibility = "hidden"; }, true);

/* ---------- Menu, dialog and buttons ---------- */
const menu = $(".menu"), links = $("#links"), modal = $("#modal");
const setMenu = (open) => {
  links.classList.toggle("open", open);
  menu.setAttribute("aria-expanded", open);
  menu.textContent = open ? "Close" : "Menu";
};
const showModal = (html) => {
  $("#modalBody").innerHTML = html;
  $("#modalBody h3").id = "modalTitle";
  if (!modal.open) modal.showModal();
};
let current = 0;
function showPhoto(i) {
  current = (i + gallery.length) % gallery.length;
  const [id, alt] = gallery[current];
  showModal(`<h3>${alt}</h3><img src="${photo(id, 1200)}" alt="${alt}"><p role="status">Image ${current + 1} of ${gallery.length}. Arrow keys also work.</p><div class="pager"><button class="btn green" data-step="-1">Previous</button><button class="btn green" data-step="1">Next</button></div>`);
}
function step(by) {
  showPhoto(current + by);
  $(`[data-step="${by}"]`).focus();
}
$(".close").addEventListener("click", () => modal.close());
modal.addEventListener("click", (e) => { if (e.target === modal) modal.close(); });
modal.addEventListener("keydown", (e) => {
  if (!$("#modalBody .pager")) return;
  if (e.key === "ArrowLeft") step(-1);
  if (e.key === "ArrowRight") step(1);
});
document.addEventListener("click", (e) => { if (!e.target.closest(".nav")) setMenu(false); });
matchMedia("(min-width: 1001px)").addEventListener("change", () => setMenu(false));

menu.addEventListener("click", () => setMenu(!links.classList.contains("open")));
links.addEventListener("click", (e) => { if (e.target.closest("a, .donate")) setMenu(false); });
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && links.classList.contains("open")) { setMenu(false); menu.focus(); }
});

document.addEventListener("click", (e) => {
  const button = e.target.closest("button");
  if (!button) return;
  if (button.matches(".donate")) {
    showModal("<h3>Donations are a demonstration</h3><p>HopeBridge is fictional, so no payment is taken. Thank you for exploring.</p>");
  } else if (button.dataset.work) {
    const w = work[button.dataset.work];
    showModal(`<h3>${w.title}</h3><p>${w.more}</p>`);
  } else if (button.dataset.photo) {
    showPhoto(gallery.findIndex(([id]) => id === button.dataset.photo));
  } else if (button.dataset.step) {
    step(Number(button.dataset.step));
  } else if (button.dataset.social) {
    showModal(`<h3>${button.dataset.social}</h3><p>Placeholder: this fictional organisation has no social account.</p>`);
  }
});

/* ---------- Form validation (the server checks everything again) ---------- */
function errorFor(field) {
  const value = field.value.trim();
  if (!value) return "This field is required.";
  if (field.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return "Enter an email like name@example.com.";
  if (field.type === "tel" && (!/^\+?[\d\s()-]+$/.test(value) || !/^\d{7,15}$/.test(value.replace(/\D/g, "")))) return "Enter a phone number with 7 to 15 digits.";
  if (field.name === "message" && value.length < 10) return "Write at least 10 characters.";
  return "";
}
function validate(field) {
  const message = errorFor(field);
  let note = field.parentElement.querySelector(".error");
  if (!note) {
    note = document.createElement("span");
    note.className = "error";
    note.id = `${field.id}-error`;
    field.setAttribute("aria-describedby", `${field.getAttribute("aria-describedby") || ""} ${note.id}`.trim());
    field.parentElement.append(note);
  }
  note.textContent = message;
  field.setAttribute("aria-invalid", Boolean(message));
  return !message;
}
$$("#volunteerForm, #contactForm").forEach((form) => {
  const status = form.querySelector(".status");
  const summary = form.querySelector(".summary");
  summary.addEventListener("click", (e) => {
    const link = e.target.closest("a");
    if (!link) return;
    e.preventDefault();
    document.getElementById(link.hash.slice(1)).focus();
  });
  form.addEventListener("focusout", (e) => { if (e.target.matches("input, select, textarea") && e.target.value) validate(e.target); });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fields = [...form.querySelectorAll("input, select, textarea")];
    const invalid = fields.filter((f) => !validate(f));
    summary.hidden = !invalid.length;
    summary.innerHTML = invalid.length ? `<strong>Please fix ${invalid.length} field(s):</strong>` + invalid.map((f) => `<a href="#${f.id}">${f.labels[0].textContent}: ${errorFor(f)}</a>`).join("") : "";
    if (invalid.length) {
      status.textContent = "";
      summary.focus();
      return;
    }
    const button = form.querySelector("button");
    if (button.disabled) return; // no double submissions
    button.disabled = true;
    status.textContent = "Sending…";
    try {
      const path = form.id === "volunteerForm" ? "volunteers" : "contact";
      const response = await fetch(`${API_URL}/${path}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
        signal: AbortSignal.timeout(10000),
      });
      const body = await response.json();
      if (!response.ok) {
        const reason = Array.isArray(body.detail)
          ? body.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(". ")
          : body.detail;
        status.textContent = `Not sent. ${reason}`;
        return;
      }
      form.reset();
      fields.forEach((f) => f.removeAttribute("aria-invalid"));
      status.textContent = body.message;
    } catch {
      status.textContent = "Could not reach the server. Your details are still in the form; please try again.";
    } finally {
      button.disabled = false;
    }
  });
  form.addEventListener("input", (e) => {
    status.textContent = "";
    if (e.target.getAttribute("aria-invalid") === "true") validate(e.target);
  });
});

/* ---------- Scroll animations and counters ---------- */
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
function countUp(el) {
  if (!el.isConnected) return;
  const target = Number(el.dataset.count), start = performance.now();
  (function tick(now) {
    const t = Math.max(0, Math.min((now - start) / 1500, 1));
    el.textContent = Math.round(target * t).toLocaleString();
    if (t < 1) requestAnimationFrame(tick);
  })(start);
}
let observer;
function animate(cards, counters) {
  if (!observer) return;
  cards.forEach((el) => { el.classList.add("reveal"); observer.observe(el); });
  counters.forEach((el) => observer.observe(el));
}
if (!still && "IntersectionObserver" in window) {
  observer = new IntersectionObserver((entries) => entries.forEach(({ target, isIntersecting }) => {
    if (!isIntersecting) return;
    target.dataset.count ? countUp(target) : target.classList.add("show");
    observer.unobserve(target);
  }), { threshold: 0.15 });
  animate($$(".card, blockquote"), $$("[data-count]"));
}

/* ---------- Live content from the backend ---------- */
async function getJSON(path) {
  const response = await fetch(`${API_URL}/${path}`, { signal: AbortSignal.timeout(5000) });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}
getJSON("campaigns").then((list) => {
  renderCampaigns(list);
  animate($$("#campaignGrid .card"), []);
}).catch((error) => console.warn("Using built-in campaigns.", error));
getJSON("stats").then((data) => {
  for (const [id, list] of Object.entries(data)) {
    renderStats(id, list.map((s) => [s.value, s.label]));
    animate([], $$(`#${id} [data-count]`));
  }
}).catch((error) => console.warn("Using built-in statistics.", error));
