let current = null;
let authMode = "login";
const $ = id => document.getElementById(id);
const pages = ["dashboard", "analysis", "history-section", "results-section", "diagnosis-section", "remediation-section", "knowledge-section"];
const pageTitles = {dashboard:"Dashboard",analysis:"Log Analysis","history-section":"History","results-section":"Results","diagnosis-section":"Diagnosis","remediation-section":"Remediation Plan","knowledge-section":"RAG Documents"};

async function api(url, opt = {}) {
  const response = await fetch(url, {credentials:"same-origin", headers:{"Content-Type":"application/json", ...(opt.headers || {})}, ...opt});
  const raw = await response.text();
  let data;
  try { data = raw ? JSON.parse(raw) : {}; }
  catch { throw new Error(`Unexpected server response (HTTP ${response.status}). Check the FastAPI terminal for details.`); }
  if (!response.ok) throw new Error(translateMessage(data.detail || data.message || `Server error (HTTP ${response.status})`));
  return data;
}
function translateMessage(message) {
  const translations = {
    "Veuillez vous connecter.":"Please sign in to continue.",
    "Email ou mot de passe incorrect.":"Incorrect email or password.",
    "Cette adresse email possède déjà un compte.":"An account with this email already exists.",
    "Adresse email invalide.":"Invalid email address.",
    "Impossible de créer ce compte.":"Unable to create this account.",
    "Incident introuvable":"Incident not found"
  };
  return translations[message] || message;
}
function showAuth() { $("auth-screen").hidden = false; $("app-screen").hidden = true; }
function openPage(page) {
  if (!pages.includes(page)) page = "dashboard";
  pages.forEach(id => { const el = $(id); if (el) el.hidden = id !== page; });
  document.querySelectorAll(".nav-link").forEach(link => link.classList.toggle("active", link.dataset.page === page));
  $("current-page-title").textContent = pageTitles[page];
  if (location.hash !== `#${page}`) history.replaceState(null, "", `#${page}`);
  window.scrollTo({top:0, behavior:"smooth"});
}
async function showApp(user) {
  $("auth-screen").hidden = true; $("app-screen").hidden = false;
  const email = user.email || "User";
  const displayName = email.split("@")[0].replace(/[._-]+/g," ").replace(/\b\w/g,c=>c.toUpperCase());
  $("user-name").textContent = displayName;
  $("user-avatar").textContent = (displayName.trim()[0] || "U").toUpperCase();
  openPage("dashboard");
  try { await loadHistory(); } catch (error) { if (error.message.includes("sign in")) showAuth(); else $("recent-history").textContent = error.message; }
}
function setMode(mode) {
  authMode = mode;
  $("login-tab").classList.toggle("active", mode === "login");
  $("register-tab").classList.toggle("active", mode === "register");
  $("auth-submit").textContent = mode === "login" ? "Sign in" : "Create account";
  $("auth-password").autocomplete = mode === "login" ? "current-password" : "new-password";
  $("auth-message").textContent = "";
}
$("login-tab").onclick = () => setMode("login");
$("register-tab").onclick = () => setMode("register");
$("auth-form").onsubmit = async event => {
  event.preventDefault(); const button = $("auth-submit"); button.disabled = true; $("auth-message").textContent = "";
  try { const data = await api(`/api/auth/${authMode === "login" ? "login" : "register"}`, {method:"POST", body:JSON.stringify({email:$("auth-email").value, password:$("auth-password").value})}); await showApp(data.user); }
  catch (error) { $("auth-message").textContent = error.message; }
  finally { button.disabled = false; }
};
$("logout").onclick = async () => { try { await api("/api/auth/logout", {method:"POST"}); } finally { current = null; showAuth(); } };
document.querySelectorAll(".nav-link, .brand, .hero-button, .link-button, .text-link").forEach(link => link.addEventListener("click", event => {
  const target = (link.getAttribute("href") || "").slice(1);
  if (pages.includes(target)) { event.preventDefault(); openPage(target); }
}));
function setDetailVisibility() {
  const has = Boolean(current);
  $("diagnosis-empty").hidden = has; $("diagnosis-content").hidden = !has;
  $("remediation-empty").hidden = has; $("remediation-content").hidden = !has;
}
function render(item) {
  current = item.id;
  const analysis = item.result.analysis || {};
  $("empty").hidden = true; $("result").hidden = false;
  $("severity").textContent = analysis.severity || "—";
  $("category").textContent = analysis.category_label || analysis.category || "—";
  $("status").textContent = item.approval || "pending";
  const result = item.result || {};
  const diagnosis = result.diagnosis || "No diagnosis was generated.";
  const remediation = result.remediation || "No remediation steps were generated.";
  $("diagnosis").textContent = diagnosis;
  $("remediation").textContent = remediation;
  $("detail-service").textContent = item.service || "—";
  $("detail-environment").textContent = item.environment || "—";
  $("detail-line-count").textContent = analysis.log_line_count ?? "—";
  $("full-diagnosis").textContent = diagnosis;
  $("full-remediation").textContent = remediation;
  $("original-logs").textContent = item.logs || "No original logs saved.";
  const signals = analysis.signals || [];
  const signalBox = $("detected-signals"); signalBox.replaceChildren();
  if (!signals.length) signalBox.textContent = "No specific signal detected.";
  signals.forEach(signal => { const row=document.createElement("div"); row.className="signal-row"; const name=document.createElement("b"), evidence=document.createElement("span"); name.textContent=signal.label || signal.category || "Signal"; evidence.textContent=(signal.evidence || []).join(", ") || "No matching keyword"; row.append(name,evidence); signalBox.append(row); });
  const errors = analysis.error_lines || [];
  $("error-lines").textContent = errors.length ? errors.join("\n") : "No error lines were detected by the rule-based analyzer.";
  $("sources").replaceChildren(); $("result-sources").replaceChildren();
  const docs = result.documents || [];
  docs.forEach(doc => { const box=document.createElement("article"), title=document.createElement("b"), body=document.createElement("p"); box.className="source"; title.textContent=`${doc.source || "Knowledge source"} · score ${doc.score ?? "—"}`; body.textContent=doc.content || ""; box.append(title,body); $("sources").append(box); $("result-sources").append(box.cloneNode(true)); });
  if (!docs.length) $("result-sources").textContent = "No relevant RAG documents were retrieved for this incident.";
  $("knowledge-empty").hidden = docs.length > 0; $("knowledge-content").hidden = docs.length === 0;
  setDetailVisibility();
}
function makeEmpty(title, description) {
  const box=document.createElement("div"), icon=document.createElement("div"), heading=document.createElement("b"), p=document.createElement("p");
  box.className="empty-state"; icon.className="empty-icon"; icon.textContent="▧"; heading.textContent=title; p.textContent=description; box.append(icon,heading,p); return box;
}
function addHistoryRow(container, item, compact=false) {
  const button=document.createElement("button"); button.type="button"; button.className=compact?"recent-item":"history-item";
  const service=document.createElement("span"), date=document.createElement("span"), severity=document.createElement("span"), status=document.createElement("span");
  service.className="history-service"; service.textContent=item.service || "Unknown service";
  date.textContent=item.created_at ? new Date(item.created_at).toLocaleDateString("en-US") : "—";
  severity.textContent=item.result?.analysis?.severity || "—";
  status.textContent=item.approval || "pending"; status.className="status-text";
  button.append(service,date,severity,status); button.onclick=()=>{render(item);openPage("results-section");}; container.append(button);
}
async function loadHistory() {
  const items = await api("/api/incidents");
  $("stat-total").textContent=items.length; $("stat-pending").textContent=items.filter(x=>!x.approval||x.approval==="pending").length; $("stat-approved").textContent=items.filter(x=>x.approval==="approved").length;
  const list=$("history-list"), recent=$("recent-history"); list.replaceChildren(); recent.replaceChildren();
  if (!items.length) { list.append(makeEmpty("No analysis in history","No analysis has been recorded yet.")); recent.append(makeEmpty("No incidents to display","No data is available at the moment.")); return; }
  items.forEach(item=>{addHistoryRow(list,item,false);});
  items.slice(0,4).forEach(item=>addHistoryRow(recent,item,true));
}
$("analyze").onclick = async () => {
  const button=$("analyze"); button.disabled=true; $("message").textContent="LangGraph workflow is running…";
  try { const item=await api("/api/incidents/analyze",{method:"POST",body:JSON.stringify({logs:$("logs").value,service:$("service").value,environment:$("environment").value})}); render(item); $("message").textContent="Analysis completed successfully."; await loadHistory(); openPage("results-section"); }
  catch(error) { $("message").textContent=error.message; }
  finally { button.disabled=false; }
};
async function reindexKnowledge() { try { const result=await api("/api/knowledge/reindex",{method:"POST"}); $("message").textContent=`${result.documents_indexed} passages indexed.`; } catch(error) { $("message").textContent=error.message; } }
$("reindex").onclick=reindexKnowledge; $("knowledge-reindex").onclick=reindexKnowledge;
async function decide(decision) {
  if (!current) return;
  try { const item=await api(`/api/incidents/${current}/approval`,{method:"POST",body:JSON.stringify({decision,comment:$("comment").value})}); $("status").textContent=item.approval; await loadHistory(); }
  catch(error) { window.alert(error.message); }
}
$("approve").onclick=()=>decide("approved"); $("reject").onclick=()=>decide("rejected");
$("refresh").onclick=loadHistory; $("dashboard-refresh").onclick=loadHistory;
api("/api/auth/me").then(data=>showApp(data.user)).catch(showAuth);
