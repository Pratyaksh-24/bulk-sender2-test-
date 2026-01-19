const API_URL = '/api';

function checkAuth() {
    const token = localStorage.getItem('token');
    if (!token) window.location.href = '/';
    
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    document.getElementById('userInfo').innerText = `Hello, ${user.username}`;
    
    // Update Quota UI
    if (user.quota) {
        document.getElementById('quotaUsed').innerText = user.quota.used;
        document.getElementById('quotaLimit').innerText = user.quota.limit;
        document.getElementById('quotaProgress').value = user.quota.used;
        document.getElementById('quotaProgress').max = user.quota.limit;
    }
}

function logout() {
    localStorage.removeItem('token');
    window.location.href = '/';
}

async function fetchAuth(url, options = {}) {
    const token = localStorage.getItem('token');
    const headers = { ...options.headers, 'Authorization': `Bearer ${token}` };
    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) logout();
    return res;
}

async function loadDashboard() {
    try {
        const res = await fetchAuth(`${API_URL}/jobs`);
        const jobs = await res.json();
        renderJobs(jobs);
    } catch (e) {
        console.error(e);
    }
}

function renderJobs(jobs) {
    const container = document.getElementById('jobsList');
    if (jobs.length === 0) {
        container.innerHTML = '<p>No jobs found.</p>';
        return;
    }

    container.innerHTML = jobs.map(job => `
        <div class="card" style="margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <strong>${job.filename}</strong>
                    <br>
                    <span class="status-badge status-${job.status}">${job.status.toUpperCase()}</span>
                    <span style="font-size: 0.8em; color: gray; margin-left: 1rem;">${new Date(job.created_at).toLocaleString()}</span>
                </div>
                <div style="text-align: right;">
                    <button onclick="startJob('${job.id}')" class="btn" style="width: auto; font-size: 0.8em; padding: 0.25rem 0.75rem; background: #10b981;" 
                    ${job.status !== 'created' ? 'disabled style="background: gray; cursor: not-allowed;"' : ''}>
                        Start Job
                    </button>
                </div>
            </div>
            <div style="margin-top: 1rem;">
                <div style="font-size: 0.8em; margin-bottom: 0.25rem;">
                    Progress: ${job.progress.processed} / ${job.progress.total}
                    (${job.progress.success} ✅, ${job.progress.failed} ❌)
                </div>
                <progress value="${job.progress.processed}" max="${job.progress.total}"></progress>
            </div>
        </div>
    `).join('');
}

// Upload Handler
document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const fileInput = document.getElementById('fileInput');
    const status = document.getElementById('uploadStatus');
    
    if (!fileInput.files[0]) return;

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    status.innerText = "Uploading...";
    
    try {
        const res = await fetchAuth(`${API_URL}/jobs`, {
            method: 'POST',
            body: formData
        });
        
        const data = await res.json();
        
        if (res.ok) {
            status.innerText = "Upload success!";
            fileInput.value = '';
            loadDashboard(); // Refresh
        } else {
            status.innerText = "Error: " + data.error;
            status.style.color = "red";
        }
    } catch (err) {
        status.innerText = "Upload failed";
    }
});

async function startJob(jobId) {
    if(!confirm("Start this campaign?")) return;
    
    const res = await fetchAuth(`${API_URL}/jobs/${jobId}/start`, { method: 'POST' });
    if(res.ok) {
        alert("Job Started!");
        loadDashboard();
        // Start Polling for updates
        startPolling();
    } else {
        const data = await res.json();
        alert("Error: " + data.error);
    }
}

let pollInterval;
function startPolling() {
    if(pollInterval) return;
    pollInterval = setInterval(loadDashboard, 3000);
}

// Auto-poll if there are active jobs
// (Simplified: always poll for now)
startPolling(); 
