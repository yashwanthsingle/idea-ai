const API_BASE = window.location.hostname === '127.0.0.1' || window.location.hostname === 'localhost'
  ? `${window.location.protocol}//${window.location.hostname}:5000/api`
  : `${window.location.origin}/api`;

// State
let datasets = [];
let searchHistory = [];
let savedBlueprints = [];
let activeBlueprint = null;
let activeTab = 'overview';
let activeRoadmapStep = 1;

// DOM Elements
const searchForm = document.getElementById('searchForm');
const searchInput = document.getElementById('searchInput');
const searchSubmitBtn = document.getElementById('searchSubmitBtn');
const visitorCountEl = document.getElementById('visitorCount');
const feedbackForm = document.getElementById('feedbackForm');
const feedbackNameInput = document.getElementById('feedbackName');
const feedbackEmailInput = document.getElementById('feedbackEmail');
const feedbackMessageInput = document.getElementById('feedbackMessage');
const feedbackStatus = document.getElementById('feedbackStatus');

const uploadForm = document.getElementById('uploadForm');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');

const historyClearBtn = document.getElementById('historyClearBtn');
const customLinkForm = document.getElementById('customLinkForm');
const customLinkInput = document.getElementById('customLinkInput');
const customLinkBtn = document.getElementById('customLinkBtn');

const historyContainer = document.getElementById('historyContainer');
const historyTags = document.getElementById('historyTags');
const errorToast = document.getElementById('errorToast');
const errorMessage = document.getElementById('errorMessage');
const errorDismissBtn = document.getElementById('errorDismissBtn');

const viewSearch = document.getElementById('viewSearch');
const viewWorkspace = document.getElementById('viewWorkspace');
const headerActions = document.getElementById('headerActions');
const backBtn = document.getElementById('backBtn');
const logoBtn = document.getElementById('logoBtn');

const datasetsList = document.getElementById('datasetsList');
const datasetCount = document.getElementById('datasetCount');
const savedList = document.getElementById('savedList');

const viewPreviewBtn = document.getElementById('viewPreviewBtn');
const previewModal = document.getElementById('previewModal');
const closePreviewBtn = document.getElementById('closePreviewBtn');
const previewThead = document.getElementById('previewThead');
const previewTbody = document.getElementById('previewTbody');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  // Only report visitors when not running on localhost/dev machines
  if (window.location.hostname !== '127.0.0.1' && window.location.hostname !== 'localhost') {
    reportVisitor();
  }
  fetchUsageStats();
  fetchHistory();
  fetchSavedBlueprints();
  feedbackForm?.addEventListener('submit', handleFeedbackSubmit);
});

// Event Listeners
document.querySelectorAll('.input-tab').forEach(btn => {
  btn.addEventListener('click', (e) => {
    document.querySelectorAll('.input-tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.input-pane').forEach(p => {
      p.classList.remove('active');
      p.style.display = 'none';
    });
    const target = e.target;
    target.classList.add('active');
    const pane = document.getElementById(`input-${target.dataset.target}`);
    pane.classList.add('active');
    pane.style.display = 'block';
  });
});

searchForm.addEventListener('submit', (e) => {
  e.preventDefault();
  handleSearch(searchInput.value);
});

uploadForm.addEventListener('submit', (e) => {
  e.preventDefault();
  if (fileInput.files.length > 0) {
    handleUpload(fileInput.files[0]);
  }
});

customLinkForm.addEventListener('submit', (e) => {
  e.preventDefault();
  handleCustomLink(customLinkInput.value);
});

const hfForm = document.getElementById('hfForm');
const hfInput = document.getElementById('hfInput');
const hfSubmitBtn = document.getElementById('hfSubmitBtn');

hfForm.addEventListener('submit', (e) => {
  e.preventDefault();
  handleHuggingFaceSearch(hfInput.value);
});

viewPreviewBtn.addEventListener('click', () => {
  fetchAndShowPreview(activeBlueprint ? activeBlueprint.dataset.ref : null);
});

closePreviewBtn.addEventListener('click', () => {
  previewModal.style.display = 'none';
});

historyClearBtn.addEventListener('click', async () => {
  try {
    let res = await fetch(`${API_BASE}/history`, { method: 'DELETE' });
    if (res.status === 405) {
      res = await fetch(`${API_BASE}/history/clear`);
    }
    if (!res.ok) throw new Error('Unable to clear search history.');

    searchInput.value = '';
    datasets = [];
    datasetCount.textContent = '0 datasets found';
    datasetsList.innerHTML = `
      <div class="empty-state">
        <span class="empty-icon">🗄️</span>
        <h3>No results to display</h3>
        <p>Use the search bar above with general ML keywords to discover dataset opportunities.</p>
      </div>`;
    searchHistory = [];
    renderHistory();
    hideError();
  } catch (err) {
    showError(err.message || 'Unable to clear recent searches.');
  }
});

errorDismissBtn.addEventListener('click', () => {
  errorToast.style.display = 'none';
});

backBtn.addEventListener('click', closeWorkspace);
logoBtn.addEventListener('click', closeWorkspace);

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', (e) => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(p => p.style.display = 'none');
    
    const target = e.target.closest('button');
    target.classList.add('active');
    activeTab = target.dataset.tab;
    
    document.getElementById(`tab-${activeTab}`).style.display = 'block';
    
    // Render charts if switching to vis tab
    if (activeTab === 'vis') {
      renderVisualizations();
    }
  });
});

// API Calls
async function fetchHistory() {
  try {
    const res = await fetch(`${API_BASE}/history`);
    if (res.ok) {
      searchHistory = await res.json();
      renderHistory();
    }
  } catch (err) {
    console.error('Error fetching history:', err);
  }
}

async function reportVisitor() {
  try {
    await fetch(`${API_BASE}/usage/visit`, { method: 'POST' });
  } catch (err) {
    console.error('Error reporting visitor:', err);
  }
}

async function handleFeedbackSubmit(event) {
  event.preventDefault();
  if (!feedbackForm) return;

  const name = feedbackNameInput.value.trim();
  const email = feedbackEmailInput.value.trim();
  const message = feedbackMessageInput.value.trim();
  feedbackStatus.textContent = '';

  if (!name || !email) {
    feedbackStatus.textContent = 'Name and email are required.';
    feedbackStatus.className = 'feedback-status error';
    return;
  }

  feedbackStatus.textContent = 'Sending...';
  feedbackStatus.className = 'feedback-status';

  try {
    const res = await fetch(`${API_BASE}/feedback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, message })
    });

    if (!res.ok) {
      throw new Error('Could not send your details.');
    }

    feedbackStatus.textContent = 'Details sent successfully!';
    feedbackStatus.className = 'feedback-status success';
    feedbackForm.reset();
  } catch (err) {
    feedbackStatus.textContent = err.message || 'Could not send your details.';
    feedbackStatus.className = 'feedback-status error';
  }
}

async function fetchUsageStats() {
  try {
    const res = await fetch(`${API_BASE}/usage`);
    if (!res.ok) throw new Error('Unable to fetch usage stats.');
    const usage = await res.json();
    if (visitorCountEl) {
      visitorCountEl.textContent = usage.visitors?.toString() || '0';
    }
  } catch (err) {
    console.error('Error fetching usage stats:', err);
  }
}

async function fetchSavedBlueprints() {
  try {
    const res = await fetch(`${API_BASE}/blueprints`);
    if (res.ok) {
      savedBlueprints = await res.json();
      renderSavedBlueprints();
    }
  } catch (err) {
    console.error('Error fetching blueprints:', err);
  }
}

async function handleSearch(query) {
  if (!query) return;
  
  searchSubmitBtn.disabled = true;
  searchSubmitBtn.innerHTML = 'Searching...';
  hideError();
  
  datasetsList.innerHTML = Array(3).fill(`
    <div class="card shimmer" style="height: 120px;"></div>
  `).join('');
  
  try {
    const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query.trim())}`);
    if (!res.ok) throw new Error('Failed to query Kaggle datasets.');
    datasets = await res.json();
    
    datasetCount.textContent = `${datasets.length} datasets found`;
    renderDatasets();
    fetchHistory();
  } catch (err) {
    showError(err.message || 'Error occurred while searching.');
    datasetsList.innerHTML = `<div class="empty-state"><h3>Search Failed</h3><p>Could not fetch results.</p></div>`;
  } finally {
    searchSubmitBtn.disabled = false;
    searchSubmitBtn.innerHTML = 'Search <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="width:16px;height:16px"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>';
  }
}

async function handleUpload(file) {
  uploadBtn.disabled = true;
  uploadBtn.innerHTML = 'Uploading...';
  hideError();
  
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const res = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to upload dataset.');
    }
    const data = await res.json();
    datasets = [data]; // Show only uploaded dataset in list
    datasetCount.textContent = `1 dataset uploaded`;
    renderDatasets();
  } catch (err) {
    showError(err.message);
  } finally {
    uploadBtn.disabled = false;
    uploadBtn.innerHTML = 'Upload & Preview';
  }
}

async function handleCustomLink(url) {
  if (!url) return;
  customLinkBtn.disabled = true;
  customLinkBtn.innerHTML = 'Fetching...';
  hideError();
  
  try {
    const res = await fetch(`${API_BASE}/custom-source`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to fetch custom source.');
    }
    const data = await res.json();
    datasets = [data]; // Show only custom dataset in list
    datasetCount.textContent = `1 dataset found`;
    renderDatasets();
  } catch (err) {
    showError(err.message);
  } finally {
    customLinkBtn.disabled = false;
    customLinkBtn.innerHTML = 'Fetch Data';
  }
}

async function fetchAndShowPreview(datasetRef) {
  if (!datasetRef) return;
  try {
    viewPreviewBtn.innerHTML = 'Loading...';
    const res = await fetch(`${API_BASE}/dataset/${datasetRef}/preview`);
    if (!res.ok) throw new Error('Preview not available');
    const previewData = await res.json();
    
    // Render the table
    if (previewData.columns && previewData.rows) {
      previewThead.innerHTML = previewData.columns.map(col => `<th>${col}</th>`).join('');
      previewTbody.innerHTML = previewData.rows.map(row => {
        return `<tr>${previewData.columns.map(col => `<td>${row[col] !== null ? row[col] : ''}</td>`).join('')}</tr>`;
      }).join('');
      previewModal.style.display = 'flex';
    }
  } catch (err) {
    alert(err.message);
  } finally {
    viewPreviewBtn.innerHTML = 'Preview Data';
  }
}

async function handleHuggingFaceSearch(query) {
  if (!query) return;

  hfSubmitBtn.disabled = true;
  hfSubmitBtn.innerHTML = 'Searching...';
  hideError();

  datasetsList.innerHTML = Array(3).fill(`
    <div class="card shimmer" style="height: 120px;"></div>
  `).join('');

  try {
    const res = await fetch(`${API_BASE}/huggingface/search?q=${encodeURIComponent(query.trim())}`);
    if (!res.ok) throw new Error('Failed to query Hugging Face datasets.');
    datasets = await res.json();

    datasetCount.textContent = `${datasets.length} datasets found`;
    renderDatasets();
    fetchHistory();
  } catch (err) {
    showError(err.message || 'Error occurred while searching.');
    datasetsList.innerHTML = `<div class="empty-state"><h3>Search Failed</h3><p>Could not fetch results.</p></div>`;
  } finally {
    hfSubmitBtn.disabled = false;
    hfSubmitBtn.innerHTML = 'Search <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>';
  }
}

async function handleGenerateBlueprint(datasetRef) {
  // Find button to set loading state
  const btn = document.querySelector(`button[data-ref="${datasetRef}"]`);
  if (btn) btn.innerHTML = 'Analyzing...';
  
  hideError();
  
  try {
    const res = await fetch(`${API_BASE}/blueprint`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ datasetRef })
    });
    
    if (!res.ok) {
      const errBody = await res.json();
      throw new Error(errBody.error || 'Failed to generate project blueprint.');
    }
    
    activeBlueprint = await res.json();
    openWorkspace();
    fetchSavedBlueprints();
  } catch (err) {
    showError(err.message || 'Error occurred during generation.');
    if (btn) btn.innerHTML = 'Generate Blueprint';
  }
}

// Render Functions
function renderHistory() {
  if (searchHistory.length === 0) {
    historyContainer.style.display = 'none';
    return;
  }
  historyContainer.style.display = 'flex';
  historyTags.innerHTML = searchHistory.slice(0, 5).map(h => {
    const safeQuery = h.query.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    return `<span class="history-tag" onclick="handleSearch('${safeQuery}')">${safeQuery}</span>`;
  }).join('');
}

function getRatingClass(rating) {
  if (rating >= 8.5) return 'rating-high';
  if (rating >= 7.0) return 'rating-mid';
  return 'rating-low';
}

function renderDatasets() {
  if (datasets.length === 0) {
    datasetsList.innerHTML = `
      <div class="empty-state">
        <span class="empty-icon">🗄️</span>
        <h3>No results to display</h3>
        <p>Use the search bar above with general ML keywords to discover dataset opportunities.</p>
      </div>`;
    return;
  }

  datasetsList.innerHTML = datasets.map(d => `
    <div class="card card-hoverable dataset-card">
      <div class="dataset-meta">
        <span class="rating-badge ${getRatingClass(d.rating)}">${d.rating} Usability</span>
        <span>Size: ${d.size}</span>
        <span>Votes: ${d.votes}</span>
      </div>
      <h3>${d.title}</h3>
      <p class="dataset-desc">${d.description}</p>
      <div class="dataset-footer">
        <span>Creator: <strong>${d.creator}</strong> &bull; <a href="${d.url || '#'}" target="_blank">View Source</a></span>
        <div>
          ${d.preview_json ? `<button class="search-btn" style="padding: 0.4rem 1rem; margin-right: 0.5rem; background: var(--bg-elevated); color: var(--text-secondary);" onclick="fetchAndShowPreview('${d.ref}')">Preview</button>` : ''}
          <button class="generate-btn" data-ref="${d.ref}" onclick="handleGenerateBlueprint('${d.ref}')">Generate Blueprint</button>
        </div>
      </div>
    </div>
  `).join('');
}

function renderSavedBlueprints() {
  if (savedBlueprints.length === 0) {
    savedList.innerHTML = `<div class="empty-state-small">No saved blueprints yet. Create your first blueprint to cache and display it here.</div>`;
    return;
  }
  
  savedList.innerHTML = savedBlueprints.map(b => `
    <div class="card card-hoverable" style="cursor: pointer;" onclick="loadSavedBlueprint('${b.id}')">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
        <span style="font-size: 10px; color: var(--text-muted);">${new Date(b.createdAt).toLocaleDateString()}</span>
        <span style="font-size: 10px; background: var(--accent-secondary-soft); color: var(--accent-secondary); padding: 2px 8px; border-radius: 100px;">${b.ideas.length} Ideas</span>
      </div>
      <h4 style="font-size: 0.875rem; margin-bottom: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${b.dataset ? b.dataset.title : 'Dataset'}</h4>
      <p style="font-size: 0.75rem; color: var(--text-muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">${b.summary.overview}</p>
    </div>
  `).join('');
}

function loadSavedBlueprint(id) {
  const bp = savedBlueprints.find(b => b.id === id);
  if (bp) {
    activeBlueprint = bp;
    openWorkspace();
  }
}

// Workspace Management
function openWorkspace() {
  viewSearch.style.display = 'none';
  viewWorkspace.style.display = 'block';
  headerActions.style.display = 'block';
  
  // Populate Header
  document.getElementById('wsTitle').textContent = activeBlueprint.dataset ? activeBlueprint.dataset.title : 'Project Blueprint';
  if(activeBlueprint.dataset) {
    document.getElementById('wsRef').textContent = activeBlueprint.dataset.ref;
    document.getElementById('wsSize').textContent = `Size: ${activeBlueprint.dataset.size}`;
    document.getElementById('wsVotes').textContent = `Votes: ${activeBlueprint.dataset.votes}`;
    document.getElementById('wsLink').href = activeBlueprint.dataset.url || '#';
    
    // Show preview button if preview is available
    if (activeBlueprint.dataset.preview_json) {
      viewPreviewBtn.style.display = 'inline-block';
    } else {
      viewPreviewBtn.style.display = 'none';
    }
  } else {
    viewPreviewBtn.style.display = 'none';
  }
  
  // Reset tabs
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-pane').forEach(p => p.style.display = 'none');
  document.querySelector('.tab-btn[data-tab="overview"]').classList.add('active');
  document.getElementById('tab-overview').style.display = 'block';
  
  populateWorkspace();
}

function closeWorkspace() {
  activeBlueprint = null;
  viewSearch.style.display = 'block';
  viewWorkspace.style.display = 'none';
  headerActions.style.display = 'none';
}

function populateWorkspace() {
  // Overview
  document.getElementById('ovSummary').textContent = activeBlueprint.summary.overview;
  document.getElementById('ovQuality').textContent = activeBlueprint.summary.dataQuality;
  
  document.getElementById('ovFeatures').innerHTML = activeBlueprint.summary.keyFeatures.map(f => 
    `<span class="tag">${f}</span>`
  ).join('');
  
  document.getElementById('ovTargets').innerHTML = activeBlueprint.summary.potentialTargetVariables.map(t => 
    `<li style="font-size: 0.875rem; color: var(--text-muted); margin-bottom: 4px; font-family: var(--font-mono); list-style-type: square; margin-left: 20px;">${t}</li>`
  ).join('');
  
  // Ideas
  document.getElementById('ideasGrid').innerHTML = activeBlueprint.ideas.map(idea => {
    let diffClass = idea.difficulty === 'Beginner' ? 'rating-high' : idea.difficulty === 'Intermediate' ? 'rating-mid' : 'rating-low';
    return `
      <div class="card idea-card">
        <div style="display: flex; justify-content: space-between;">
          <span class="idea-diff ${diffClass}">${idea.difficulty}</span>
          <span style="font-size: 0.7rem; color: var(--text-muted); font-weight: 600;">${idea.type}</span>
        </div>
        <h4>${idea.title}</h4>
        <p style="margin-bottom: 1rem;">${idea.description}</p>
        <div style="background: var(--bg-elevated); border: 1px solid var(--border-subtle); padding: 10px; border-radius: var(--radius-md); margin-bottom: 1rem;">
          <strong style="font-size: 0.7rem; color: var(--accent); text-transform: uppercase;">Business Value</strong>
          <p style="font-size: 0.8rem; margin-top: 4px; color: var(--text-secondary);">${idea.valueProposition}</p>
        </div>
        <div class="tags-container">
          ${idea.techStack.map(t => `<span class="tag">${t}</span>`).join('')}
        </div>
      </div>
    `;
  }).join('');
  
  // Roadmap
  activeRoadmapStep = activeBlueprint.roadmap[0]?.stepNumber || 1;
  renderRoadmapSidebar();
  renderRoadmapDetail();
}

function renderRoadmapSidebar() {
  document.getElementById('roadmapSteps').innerHTML = activeBlueprint.roadmap.map(step => `
    <button class="step-btn ${step.stepNumber === activeRoadmapStep ? 'active' : ''}" onclick="selectRoadmapStep(${step.stepNumber})">
      Step ${step.stepNumber}: ${step.phase}
    </button>
  `).join('');
}

window.selectRoadmapStep = function(stepNum) {
  activeRoadmapStep = stepNum;
  renderRoadmapSidebar();
  renderRoadmapDetail();
}

function renderRoadmapDetail() {
  const step = activeBlueprint.roadmap.find(s => s.stepNumber === activeRoadmapStep);
  if (!step) return;
  
  document.getElementById('roadmapContent').innerHTML = `
    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
      <div>
        <span style="font-size: 0.7rem; color: var(--accent); text-transform: uppercase; font-weight: 700;">Step ${step.stepNumber} &bull; ${step.phase}</span>
        <h3 style="margin-top: 4px; font-size: 1.2rem;">${step.title}</h3>
      </div>
    </div>
    <p style="color: var(--text-secondary); font-size: 0.875rem; line-height: 1.6; margin-bottom: 1.5rem;">${step.description}</p>
    <div>
      <span style="font-size: 0.75rem; font-weight: 600; color: var(--text-muted);">Python Pipeline Snippet</span>
      <div class="code-block">${step.codeSnippet.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
    </div>
  `;
}

// Chart.js Instances Registry
let chartInstances = {};

function renderVisualizations() {
  const grid = document.getElementById('visGrid');
  grid.innerHTML = '';
  
  // Destroy old charts to prevent memory leaks
  Object.values(chartInstances).forEach(chart => chart.destroy());
  chartInstances = {};

  if (!activeBlueprint.visualizations || activeBlueprint.visualizations.length === 0) {
    grid.innerHTML = '<div class="empty-state-small" style="grid-column: 1 / -1;">No visualizations generated.</div>';
    return;
  }

  activeBlueprint.visualizations.forEach((vis, idx) => {
    const cardId = `vis-card-${idx}`;
    const canvasId = `vis-canvas-${idx}`;
    
    const card = document.createElement('div');
    card.className = 'card';
    card.id = cardId;
    card.innerHTML = `
      <h3 style="font-size: 1rem; margin-bottom: 4px;">${vis.title}</h3>
      <p style="font-size: 0.75rem; color: var(--text-muted); margin-bottom: 1rem;">${vis.description}</p>
      <div class="chart-container">
        <canvas id="${canvasId}"></canvas>
      </div>
    `;
    grid.appendChild(card);
    
    // Defer chart creation slightly to ensure canvas is in DOM
    setTimeout(() => {
      const ctx = document.getElementById(canvasId).getContext('2d');
      const dataLabels = vis.mockData.map(d => d[vis.xAxisKey]);
      const dataValues = vis.mockData.map(d => d[vis.yAxisKey]);
      
      const config = {
        type: vis.chartType === 'scatter' ? 'scatter' : (vis.chartType === 'pie' ? 'pie' : (vis.chartType === 'line' ? 'line' : 'bar')),
        data: {
          labels: dataLabels,
          datasets: [{
            label: vis.yAxisKey,
            data: vis.chartType === 'scatter' ? vis.mockData.map(d => ({x: d[vis.xAxisKey], y: d[vis.yAxisKey]})) : dataValues,
            backgroundColor: ['var(--chart-1)', 'var(--chart-2)', 'var(--chart-3)', 'var(--chart-4)', 'var(--chart-5)'],
            borderColor: 'var(--chart-1)',
            borderWidth: 1,
            tension: 0.3
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: vis.chartType === 'pie',
              labels: { color: 'var(--text-muted)' }
            }
          },
            scales: vis.chartType === 'pie' ? {} : {
            x: {
              grid: { color: 'rgba(51, 65, 85, 0.5)' },
              ticks: { color: 'var(--text-muted)' }
            },
            y: {
              grid: { color: 'rgba(51, 65, 85, 0.5)' },
              ticks: { color: 'var(--text-muted)' }
            }
          }
        }
      };
      
      chartInstances[canvasId] = new Chart(ctx, config);
    }, 0);
  });
}

function showError(msg) {
  errorMessage.textContent = msg;
  errorToast.style.display = 'flex';
}

function hideError() {
  errorToast.style.display = 'none';
}
