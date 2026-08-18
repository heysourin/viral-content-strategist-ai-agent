/**
 * TrendPulse 2.0 — Frontend Controller & Real-Time Agent Streamer
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentEventSource = null;
    let scanResults = null;
    let prompterInterval = null;
    let prompterPlaying = false;
    let activeFilterSource = 'all';

    // DOM Elements
    const scanForm = document.getElementById('scan-form');
    const nicheInput = document.getElementById('niche-input');
    const btnStartScan = document.getElementById('btn-start-scan');
    const presetChips = document.querySelectorAll('.chip');
    
    // Status & Radar
    const agentStatusBadge = document.getElementById('agent-status-badge');
    const agentStatusText = document.getElementById('agent-status-text');
    const radarSection = document.getElementById('radar-section');
    const radarSubtext = document.getElementById('radar-subtext');
    const progressBar = document.getElementById('agent-progress-bar');
    const progressPct = document.getElementById('agent-progress-pct');
    const terminalLogs = document.getElementById('terminal-logs');
    const terminalClock = document.getElementById('terminal-clock');

    // Discovery Tags
    const discoveredSubreddits = document.getElementById('discovered-subreddits');
    const discoveredX = document.getElementById('discovered-x');
    const discoveredBlogs = document.getElementById('discovered-blogs');

    // Stats
    const statsSection = document.getElementById('stats-section');
    const statTotalScanned = document.getElementById('stat-total-scanned');
    const statRedditCount = document.getElementById('stat-reddit-count');
    const statXCount = document.getElementById('stat-x-count');
    const statBlogCount = document.getElementById('stat-blog-count');
    const statViralityPeak = document.getElementById('stat-virality-peak');

    // Results & Tabs
    const resultsContainer = document.getElementById('results-container');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    const ideasGrid = document.getElementById('ideas-grid');
    const trendsList = document.getElementById('trends-list');
    const hooksMatrixGrid = document.getElementById('hooks-matrix-grid');
    const ideasBadge = document.getElementById('ideas-badge');
    const trendsBadge = document.getElementById('trends-badge');
    const filterBtns = document.querySelectorAll('.filter-btn');
    const sortTrendsSelect = document.getElementById('sort-trends-select');

    // Export & Settings
    const btnExportMenu = document.getElementById('btn-export-menu');
    const exportDropdownContainer = document.getElementById('export-dropdown-container');
    const exportMarkdown = document.getElementById('export-markdown');
    const exportCsv = document.getElementById('export-csv');
    const exportJson = document.getElementById('export-json');
    const btnOpenSettings = document.getElementById('btn-open-settings');
    const settingsModal = document.getElementById('settings-modal');
    const btnCloseSettings = document.getElementById('btn-close-settings');
    const btnSaveSettings = document.getElementById('btn-save-settings');
    const settingsApiKey = document.getElementById('settings-api-key');
    const settingsAudience = document.getElementById('settings-audience');

    // Script / Teleprompter Modal
    const scriptModal = document.getElementById('script-modal');
    const btnCloseModal = document.getElementById('btn-close-modal');
    const modalScriptTitle = document.getElementById('modal-script-title');
    const teleprompterView = document.getElementById('teleprompter-view');
    const btnPrompterToggle = document.getElementById('btn-prompter-toggle');
    const btnPrompterReset = document.getElementById('btn-prompter-reset');
    const prompterSpeedInput = document.getElementById('prompter-speed');
    const prompterSpeedVal = document.getElementById('prompter-speed-val');
    const prompterFontInput = document.getElementById('prompter-font');
    const prompterFontVal = document.getElementById('prompter-font-val');
    const btnCopyModalScript = document.getElementById('btn-copy-modal-script');
    const modalScriptBody = document.getElementById('modal-script-body');
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toast-msg');

    // Initialize clock
    setInterval(() => {
        const now = new Date();
        if (terminalClock) {
            terminalClock.textContent = now.toTimeString().split(' ')[0];
        }
    }, 1000);

    // Load stored settings
    const savedApiKey = localStorage.getItem('trendpulse_api_key') || '';
    const savedAudience = localStorage.getItem('trendpulse_audience') || '';
    if (settingsApiKey) settingsApiKey.value = savedApiKey;
    if (settingsAudience) settingsAudience.value = savedAudience;

    // Toast helper
    function showToast(msg) {
        toastMsg.textContent = msg;
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 2800);
    }

    // Copy to clipboard helper
    window.copyText = function(text, label = 'Copied to clipboard!') {
        navigator.clipboard.writeText(text).then(() => {
            showToast(label);
        }).catch(err => {
            console.error('Failed to copy: ', err);
        });
    };

    // Preset chips click
    presetChips.forEach(chip => {
        chip.addEventListener('click', () => {
            nicheInput.value = chip.getAttribute('data-niche');
            startScan();
        });
    });

    // Form Submit
    scanForm.addEventListener('submit', (e) => {
        e.preventDefault();
        startScan();
    });

    // Tab Navigation
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            const target = btn.getAttribute('data-tab');
            const pane = document.getElementById(target);
            if (pane) pane.classList.add('active');
        });
    });

    // Filter Buttons (Trend Table)
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            activeFilterSource = btn.getAttribute('data-source');
            renderTrendsList();
        });
    });

    if (sortTrendsSelect) {
        sortTrendsSelect.addEventListener('change', () => {
            renderTrendsList();
        });
    }

    // Export Dropdown
    btnExportMenu.addEventListener('click', (e) => {
        e.stopPropagation();
        exportDropdownContainer.classList.toggle('open');
    });

    document.addEventListener('click', () => {
        exportDropdownContainer.classList.remove('open');
    });

    exportMarkdown.addEventListener('click', (e) => {
        e.preventDefault();
        triggerExport('markdown');
    });
    exportCsv.addEventListener('click', (e) => {
        e.preventDefault();
        triggerExport('csv');
    });
    exportJson.addEventListener('click', (e) => {
        e.preventDefault();
        triggerExport('json');
    });

    function triggerExport(type) {
        if (!scanResults || !scanResults.ideas) return;
        
        fetch('/api/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                type: type,
                niche: scanResults.niche || 'Viral Content',
                ideas: scanResults.ideas
            })
        })
        .then(response => {
            if (type === 'json') {
                return response.json().then(data => {
                    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                    downloadBlob(blob, `viral_playbook_${(scanResults.niche || 'ideas').replace(/\s+/g, '_')}.json`);
                });
            } else {
                const filename = type === 'csv' ? `viral_ideas_${(scanResults.niche || 'ideas').replace(/\s+/g, '_')}.csv` : `viral_playbook_${(scanResults.niche || 'ideas').replace(/\s+/g, '_')}.md`;
                return response.blob().then(blob => downloadBlob(blob, filename));
            }
        })
        .catch(err => console.error('Export error:', err));
    }

    function downloadBlob(blob, filename) {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        showToast(`Exported ${filename}!`);
    }

    // Settings Modal
    btnOpenSettings.addEventListener('click', () => settingsModal.style.display = 'flex');
    btnCloseSettings.addEventListener('click', () => settingsModal.style.display = 'none');
    btnSaveSettings.addEventListener('click', () => {
        localStorage.setItem('trendpulse_api_key', settingsApiKey.value.trim());
        localStorage.setItem('trendpulse_audience', settingsAudience.value.trim());
        settingsModal.style.display = 'none';
        showToast('Settings saved successfully!');
    });

    // Teleprompter Controls
    btnCloseModal.addEventListener('click', () => {
        stopPrompter();
        scriptModal.style.display = 'none';
    });

    btnPrompterToggle.addEventListener('click', () => {
        if (prompterPlaying) {
            stopPrompter();
        } else {
            startPrompter();
        }
    });

    btnPrompterReset.addEventListener('click', () => {
        stopPrompter();
        modalScriptBody.scrollTop = 0;
    });

    prompterSpeedInput.addEventListener('input', (e) => {
        prompterSpeedVal.textContent = `${e.target.value}x`;
        if (prompterPlaying) {
            stopPrompter();
            startPrompter();
        }
    });

    prompterFontInput.addEventListener('input', (e) => {
        prompterFontVal.textContent = `${e.target.value}px`;
        teleprompterView.style.fontSize = `${e.target.value}px`;
    });

    btnCopyModalScript.addEventListener('click', () => {
        copyText(teleprompterView.textContent, 'Script copied to clipboard!');
    });

    function startPrompter() {
        prompterPlaying = true;
        btnPrompterToggle.textContent = '⏸ Pause Prompter';
        btnPrompterToggle.classList.add('btn-primary');
        const speed = parseFloat(prompterSpeedInput.value);
        prompterInterval = setInterval(() => {
            modalScriptBody.scrollTop += 1;
        }, Math.max(10, 40 / speed));
    }

    function stopPrompter() {
        prompterPlaying = false;
        btnPrompterToggle.textContent = '▶ Start Prompter';
        btnPrompterToggle.classList.remove('btn-primary');
        if (prompterInterval) {
            clearInterval(prompterInterval);
            prompterInterval = null;
        }
    }

    // Append log helper
    function appendLog(text, type = 'info') {
        const entry = document.createElement('div');
        entry.className = `log-entry log-${type}`;
        const timeStr = new Date().toTimeString().split(' ')[0];
        entry.innerHTML = `<span class="log-tag">[${timeStr}]</span> ${text}`;
        terminalLogs.appendChild(entry);
        terminalLogs.scrollTop = terminalLogs.scrollHeight;
    }

    // Core Scan Function
    function startScan() {
        const niche = nicheInput.value.trim();
        if (!niche) return;

        // Reset state
        if (currentEventSource) {
            currentEventSource.close();
        }

        radarSection.style.display = 'block';
        terminalLogs.innerHTML = '';
        progressBar.style.width = '5%';
        progressPct.textContent = '5%';
        btnStartScan.disabled = true;
        btnStartScan.querySelector('.btn-text').textContent = 'Agent Scanning...';
        btnExportMenu.disabled = true;

        agentStatusBadge.className = 'agent-badge running';
        agentStatusText.textContent = 'Agent Active';
        radarSubtext.textContent = `Autonomous agent deploying multi-source scrapers for "${niche}"...`;

        discoveredSubreddits.innerHTML = '<span class="target-pill placeholder">Resolving communities...</span>';
        discoveredX.innerHTML = '<span class="target-pill placeholder">Resolving hashtags & handles...</span>';
        discoveredBlogs.innerHTML = '<span class="target-pill placeholder">Resolving RSS & news feeds...</span>';

        appendLog(`Deploying intelligence agent on target niche: "${niche}"`, 'highlight');

        const apiKey = localStorage.getItem('trendpulse_api_key') || '';
        const streamUrl = `/api/scan/stream?niche=${encodeURIComponent(niche)}&api_key=${encodeURIComponent(apiKey)}`;

        currentEventSource = new EventSource(streamUrl);

        currentEventSource.addEventListener('progress', (e) => {
            const data = JSON.parse(e.data);
            if (data.percent) {
                progressBar.style.width = `${data.percent}%`;
                progressPct.textContent = `${data.percent}%`;
            }
            if (data.message) {
                appendLog(data.message, 'info');
                radarSubtext.textContent = data.message;
            }
        });

        currentEventSource.addEventListener('discovery_complete', (e) => {
            const data = JSON.parse(e.data);
            appendLog(`Target reconnaissance complete: ${data.subreddits.length} subreddits, ${data.x_queries.length} X queries identified.`, 'success');

            // Render discovered tags
            discoveredSubreddits.innerHTML = data.subreddits.map(s => `<span class="target-pill">r/${s}</span>`).join('');
            discoveredX.innerHTML = [
                ...data.x_handles.map(h => `<span class="target-pill x-pill">@${h}</span>`),
                ...data.x_queries.slice(0, 2).map(q => `<span class="target-pill x-pill">${q}</span>`)
            ].join('');
            discoveredBlogs.innerHTML = data.blog_tags.map(t => `<span class="target-pill blog-pill">#${t}</span>`).join('');
        });

        currentEventSource.addEventListener('complete', (e) => {
            const data = JSON.parse(e.data);
            scanResults = data;
            currentEventSource.close();

            // Finish UI
            progressBar.style.width = '100%';
            progressPct.textContent = '100%';
            btnStartScan.disabled = false;
            btnStartScan.querySelector('.btn-text').textContent = 'Re-Run Agent Scan';
            btnExportMenu.disabled = false;

            agentStatusBadge.className = 'agent-badge success';
            agentStatusText.textContent = 'Scan Complete';
            radarSubtext.textContent = `Completed in ${data.stats.elapsed_seconds}s · Scanned ${data.stats.total_scanned} discussions`;

            appendLog(`Mission Accomplished: Generated ${data.ideas.length} viral concepts and analyzed ${data.stats.total_scanned} data points!`, 'highlight');

            // Render stats
            statsSection.style.display = 'grid';
            statTotalScanned.textContent = data.stats.total_scanned.toLocaleString();
            statRedditCount.textContent = data.stats.reddit_count.toLocaleString();
            statXCount.textContent = data.stats.x_count.toLocaleString();
            statBlogCount.textContent = data.stats.blog_count.toLocaleString();
            
            const maxScore = data.top_trends && data.top_trends.length > 0 ? data.top_trends[0].virality_score : 98.5;
            statViralityPeak.textContent = `${maxScore}/100`;

            // Render Results
            resultsContainer.style.display = 'block';
            ideasBadge.textContent = data.ideas.length;
            trendsBadge.textContent = data.top_trends.length;

            renderIdeas(data.ideas);
            renderTrendsList();
            renderHookMatrix(data.ideas);

            // Scroll down to results smoothly
            statsSection.scrollIntoView({ behavior: 'smooth' });
        });

        currentEventSource.addEventListener('error', (e) => {
            appendLog(`Agent encountered an error or connection closed.`, 'info');
            btnStartScan.disabled = false;
            btnStartScan.querySelector('.btn-text').textContent = 'Launch Agent Radar';
            agentStatusBadge.className = 'agent-badge idle';
            agentStatusText.textContent = 'Agent Idle';
            if (currentEventSource) currentEventSource.close();
        });
    }

    // Render Ideas Studio
    function renderIdeas(ideas) {
        ideasGrid.innerHTML = '';
        if (!ideas || ideas.length === 0) {
            ideasGrid.innerHTML = '<p class="text-muted">No ideas generated.</p>';
            return;
        }

        ideas.forEach((idea, idx) => {
            const card = document.createElement('div');
            card.className = 'idea-card glass-panel';

            const shorts = idea.formats?.shorts || {};
            const xThread = idea.formats?.x_thread || {};
            const linkedin = idea.formats?.linkedin || {};
            const youtube = idea.formats?.youtube || {};

            card.innerHTML = `
                <div class="idea-card-header">
                    <span class="idea-angle-badge">${idea.viral_angle || 'Viral Angle'}</span>
                    <span class="idea-score-gauge">🔥 ${idea.virality_score || 95}/100</span>
                </div>

                <h3 class="idea-title">${idea.title}</h3>
                
                <div class="idea-source-context">
                    <span>Inspired by: <strong>${idea.source_trend?.badge || 'Scraped Discussion'}</strong></span>
                    ${idea.source_trend?.url && idea.source_trend.url !== '#' ? `<a href="${idea.source_trend.url}" target="_blank" rel="noopener"> (View source ↗)</a>` : ''}
                </div>

                <div class="hook-box">
                    <div class="hook-box-label">⚡ 3-Second Spoken Hook:</div>
                    <div class="hook-box-text">"${idea.primary_hook}"</div>
                </div>

                <!-- Format Switcher -->
                <div class="card-format-tabs" data-idea-idx="${idx}">
                    <button class="fmt-tab-btn active" data-fmt="shorts">📱 Shorts/Reels</button>
                    <button class="fmt-tab-btn" data-fmt="x_thread">🧵 X Thread</button>
                    <button class="fmt-tab-btn" data-fmt="linkedin">💼 LinkedIn</button>
                    <button class="fmt-tab-btn" data-fmt="youtube">🎬 YouTube</button>
                </div>

                <!-- Format Panes -->
                <div class="fmt-content-pane active fmt-shorts" id="fmt-shorts-${idx}">
                    <div class="fmt-item"><span class="fmt-strong">Visual Cue:</span> ${shorts.visual_hook || 'Fast cut to camera'}</div>
                    <div class="fmt-item"><span class="fmt-strong">Retention Bridge:</span> ${shorts.retention_bridge || 'Attention reset'}</div>
                    <div class="fmt-item"><span class="fmt-strong">CTA:</span> ${shorts.call_to_action || 'Follow for part 2'}</div>
                    <div class="fmt-item"><span class="fmt-strong">Duration:</span> ${shorts.estimated_duration || '45s'}</div>
                </div>

                <div class="fmt-content-pane fmt-x_thread" id="fmt-x_thread-${idx}">
                    <div class="fmt-item"><span class="fmt-strong">Opener Tweet:</span> ${xThread.opener_tweet ? xThread.opener_tweet.replace(/\n/g, '<br>') : 'Thread hook'}</div>
                    <div class="fmt-item"><span class="fmt-strong">Body Tweets:</span> ${xThread.tweets?.length || 4} high-value tweets</div>
                </div>

                <div class="fmt-content-pane fmt-linkedin" id="fmt-linkedin-${idx}">
                    <div class="fmt-item"><span class="fmt-strong">Opening Hook:</span> ${linkedin.headline_hook || 'Thought leadership opener'}</div>
                    <div class="fmt-item"><span class="fmt-strong">Discussion Prompt:</span> ${linkedin.engagement_question || 'What do you think?'}</div>
                </div>

                <div class="fmt-content-pane fmt-youtube" id="fmt-youtube-${idx}">
                    <div class="fmt-item"><span class="fmt-strong">Thumbnail Concept:</span> ${youtube.thumbnail_concept || 'Split screen contrast'}</div>
                    <div class="fmt-item"><span class="fmt-strong">Structure:</span> ${(youtube.structure || []).join(' → ')}</div>
                </div>

                <div class="idea-card-footer">
                    <button class="btn btn-primary btn-sm btn-open-prompter" data-idx="${idx}">
                        🎙️ Voiceover Script
                    </button>
                    <button class="btn btn-secondary btn-sm btn-copy-hook" data-hook="${encodeURIComponent(idea.primary_hook)}">
                        📋 Copy Hook
                    </button>
                </div>
            `;

            ideasGrid.appendChild(card);
        });

        // Setup format tab listeners on idea cards
        document.querySelectorAll('.card-format-tabs').forEach(tabGroup => {
            const idx = tabGroup.getAttribute('data-idea-idx');
            const btns = tabGroup.querySelectorAll('.fmt-tab-btn');
            btns.forEach(btn => {
                btn.addEventListener('click', () => {
                    btns.forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');

                    const fmt = btn.getAttribute('data-fmt');
                    document.querySelectorAll(`[id^="fmt-"][id$="-${idx}"]`).forEach(pane => {
                        pane.classList.remove('active');
                    });
                    const targetPane = document.getElementById(`fmt-${fmt}-${idx}`);
                    if (targetPane) targetPane.classList.add('active');
                });
            });
        });

        // Setup Teleprompter open buttons
        document.querySelectorAll('.btn-open-prompter').forEach(btn => {
            btn.addEventListener('click', () => {
                const idx = parseInt(btn.getAttribute('data-idx'));
                const idea = ideas[idx];
                if (idea) {
                    openTeleprompterModal(idea);
                }
            });
        });

        // Setup Copy Hook buttons
        document.querySelectorAll('.btn-copy-hook').forEach(btn => {
            btn.addEventListener('click', () => {
                const rawHook = decodeURIComponent(btn.getAttribute('data-hook'));
                copyText(rawHook, 'Hook copied to clipboard!');
            });
        });
    }

    // Teleprompter Modal Open
    function openTeleprompterModal(idea) {
        modalScriptTitle.textContent = idea.title;
        teleprompterView.textContent = idea.full_script || 'Generating script...';
        modalScriptBody.scrollTop = 0;
        stopPrompter();
        scriptModal.style.display = 'flex';
    }

    // Render Trends List
    function renderTrendsList() {
        if (!scanResults || !scanResults.top_trends) return;
        trendsList.innerHTML = '';

        let items = [...scanResults.top_trends];

        // Filter
        if (activeFilterSource !== 'all') {
            items = items.filter(i => i.source === activeFilterSource);
        }

        // Sort
        const sortMode = sortTrendsSelect ? sortTrendsSelect.value : 'score_desc';
        if (sortMode === 'score_desc') {
            items.sort((a, b) => b.virality_score - a.virality_score);
        } else if (sortMode === 'hook_desc') {
            items.sort((a, b) => b.hook_potency - a.hook_potency);
        } else if (sortMode === 'controversy_desc') {
            items.sort((a, b) => b.controversy_factor - a.controversy_factor);
        }

        if (items.length === 0) {
            trendsList.innerHTML = '<p class="text-muted" style="padding: 16px;">No posts match this filter.</p>';
            return;
        }

        items.forEach(item => {
            const row = document.createElement('div');
            row.className = 'trend-row-item';

            const sourceClass = item.source === 'reddit' ? 'source-reddit' : item.source === 'x' ? 'source-x' : 'source-blog';

            row.innerHTML = `
                <div class="trend-info">
                    <div class="trend-meta-line">
                        <span class="trend-source-pill ${sourceClass}">${item.source_badge || item.source.toUpperCase()}</span>
                        <span class="trend-pattern-pill">${item.viral_pattern || '🔥 High Engagement'}</span>
                    </div>
                    <a href="${item.url || '#'}" target="_blank" rel="noopener" class="trend-headline">
                        ${item.display_title || item.title || item.text}
                    </a>
                    <div class="trend-metrics">
                        ${item.display_metric} · Hook Strength: <strong>${item.hook_potency}/100</strong> · Debate: <strong>${item.controversy_factor}/100</strong>
                    </div>
                </div>
                <div class="trend-score-badge">
                    <div class="score-num">${item.virality_score}</div>
                    <div class="score-desc">Virality</div>
                </div>
            `;
            trendsList.appendChild(row);
        });
    }

    // Render Hook Matrix
    function renderHookMatrix(ideas) {
        hooksMatrixGrid.innerHTML = '';
        if (!ideas) return;

        const hookCategories = [
            { label: "❌ Negative / Warning Hook", color: "#fb7185" },
            { label: "🧠 Contrarian Truth Hook", color: "#c084fc" },
            { label: "📊 Shocking Statistic / Fact Hook", color: "#38bdf8" },
            { label: "🤫 Curiosity Gap / Secret Blueprint", color: "#facc15" },
            { label: "🚀 Step-by-Step Execution Hook", color: "#4ade80" }
        ];

        ideas.forEach((idea, ideaIdx) => {
            (idea.hooks || []).forEach((hookText, hookIdx) => {
                const cat = hookCategories[hookIdx % hookCategories.length];
                const card = document.createElement('div');
                card.className = 'hook-matrix-card';
                card.innerHTML = `
                    <div class="type-label" style="color: ${cat.color}">${cat.label}</div>
                    <div class="hook-sentence">"${hookText}"</div>
                    <div class="copy-hint">Click to copy hook 📋</div>
                `;
                card.addEventListener('click', () => {
                    copyText(hookText, 'Hook copied to clipboard!');
                });
                hooksMatrixGrid.appendChild(card);
            });
        });
    }
});
