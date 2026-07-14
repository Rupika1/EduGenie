/* ========================================================
   EduGenie Application Frontend JS Controller
   ======================================================== */

// Global State
let currentQuizQuestions = [];
let currentQuizIndex = 0;
let currentQuizScore = 0;
let activeQuizSelected = false;

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initMobileToggle();
    initAuthLogout();
    initFeatureForms();
    initRoadmapTabs();
});

// ========================================================
// 1. NAVIGATION & SIDEBAR TABS LIFECYCLE
// ========================================================
function initNavigation() {
    const menuItems = document.querySelectorAll('.menu-item');
    const tabContents = document.querySelectorAll('.tab-content');
    const sidebar = document.getElementById('sidebar');

    menuItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const tabName = item.getAttribute('data-tab');
            
            // Set active menu item
            menuItems.forEach(mi => mi.classList.remove('active'));
            item.classList.add('active');

            // Show corresponding section content
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `tab-${tabName}`) {
                    content.classList.add('active');
                }
            });

            // Trigger fetch actions on tab activation
            if (tabName === 'history') {
                fetchHistory();
            } else if (tabName === 'admin') {
                fetchAdminData();
            }

            // Close sidebar on mobile after clicking
            if (window.innerWidth <= 768) {
                sidebar.classList.remove('open');
            }
        });
    });
}

function initMobileToggle() {
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('sidebar-toggle');

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }

    // Close sidebar clicking outside on mobile
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 && sidebar && sidebar.classList.contains('open')) {
            if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target)) {
                sidebar.classList.remove('open');
            }
        }
    });
}

function initAuthLogout() {
    const logoutBtn = document.getElementById('logout-button');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', async () => {
            if (confirm('Are you sure you want to log out?')) {
                try {
                    const response = await fetch('/logout', { method: 'POST' });
                    if (response.ok) {
                        window.location.href = '/login';
                    } else {
                        alert('Logout failed. Please try again.');
                    }
                } catch (err) {
                    console.error('Logout error:', err);
                }
            }
        });
    }
}

// Helper to scroll chats
function scrollToBottom(containerId) {
    const box = document.getElementById(containerId);
    if (box) {
        box.scrollTop = box.scrollHeight;
    }
}

// Clear screen helper
function clearActiveChat(chatId) {
    const box = document.getElementById(chatId);
    if (box) {
        const firstMsg = box.firstElementChild;
        box.innerHTML = '';
        if (firstMsg) {
            box.appendChild(firstMsg);
        }
    }
}

// Create and append a chat message
function appendChatMessage(containerId, role, text, detailedContentHTML = null) {
    const box = document.getElementById(containerId);
    if (!box) return null;

    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', `${role}-message`);

    const iconDiv = document.createElement('div');
    iconDiv.classList.add('message-icon');
    iconDiv.innerHTML = role === 'user' ? '<i class="fa-regular fa-user"></i>' : '<i class="fa-solid fa-robot"></i>';

    const contentDiv = document.createElement('div');
    contentDiv.classList.add('message-content');
    
    if (detailedContentHTML) {
        contentDiv.innerHTML = detailedContentHTML;
    } else {
        const p = document.createElement('p');
        p.textContent = text;
        contentDiv.appendChild(p);
    }

    messageDiv.appendChild(iconDiv);
    messageDiv.appendChild(contentDiv);
    box.appendChild(messageDiv);
    scrollToBottom(containerId);

    return messageDiv;
}

// Helper to create typing animation block
function appendTypingIndicator(containerId) {
    const box = document.getElementById(containerId);
    if (!box) return null;

    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', 'system-message', 'typing-msg');

    const iconDiv = document.createElement('div');
    iconDiv.classList.add('message-icon');
    iconDiv.innerHTML = '<i class="fa-solid fa-robot"></i>';

    const contentDiv = document.createElement('div');
    contentDiv.classList.add('message-content');
    contentDiv.innerHTML = `
        <div class="typing-loader">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    messageDiv.appendChild(iconDiv);
    messageDiv.appendChild(contentDiv);
    box.appendChild(messageDiv);
    scrollToBottom(containerId);

    return messageDiv;
}

// ========================================================
// 2. FEATURE INTEGRATIONS (POST ENDPOINTS)
// ========================================================
function initFeatureForms() {
    
    // Q&A Submission Handler
    const qnaForm = document.getElementById('qna-form');
    if (qnaForm) {
        qnaForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const inputField = document.getElementById('qna-input');
            const question = inputField.value.trim();
            if (!question) return;

            // 1. Render User Message
            appendChatMessage('qna-chat-box', 'user', question);
            inputField.value = '';

            // 2. Show Typing Indicator
            const typingMsg = appendTypingIndicator('qna-chat-box');

            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question })
                });

                const data = await response.json();
                if (typingMsg) typingMsg.remove();

                if (!response.ok) {
                    throw new Error(data.detail || 'Q&A request failed');
                }

                // 3. Render structured AI Response
                const htmlContent = `
                    <div class="qna-response-block">
                        <div class="result-section">
                            <h4><i class="fa-solid fa-square-poll-horizontal"></i> Answer</h4>
                            <p>${data.answer}</p>
                        </div>
                        <div class="result-section">
                            <h4><i class="fa-solid fa-circle-info"></i> Explanation</h4>
                            <p>${data.explanation}</p>
                        </div>
                        <div class="result-section fact-box">
                            <h4><i class="fa-solid fa-lightbulb"></i> Did You Know?</h4>
                            <p>${data.interesting_fact}</p>
                        </div>
                        <div class="result-section">
                            <h4><i class="fa-solid fa-tags"></i> Related Topics</h4>
                            <div class="keyword-tags" style="margin-top: 8px;">
                                ${data.related_topics.map(t => `<span class="tag" style="cursor:pointer;" onclick="triggerQuickQuery('${t}', 'qna')">${t}</span>`).join('')}
                            </div>
                        </div>
                    </div>
                `;
                appendChatMessage('qna-chat-box', 'system', null, htmlContent);

            } catch (err) {
                if (typingMsg) typingMsg.remove();
                appendChatMessage('qna-chat-box', 'system', `Error: ${err.message}`);
            }
        });
    }

    // Concept Explainer Submission Handler
    const explainForm = document.getElementById('explain-form');
    if (explainForm) {
        explainForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const inputField = document.getElementById('explain-input');
            const topic = inputField.value.trim();
            if (!topic) return;

            // 1. Render User Message
            appendChatMessage('explain-chat-box', 'user', topic);
            inputField.value = '';

            // 2. Show Typing Indicator
            const typingMsg = appendTypingIndicator('explain-chat-box');

            try {
                const response = await fetch('/explain', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic })
                });

                const data = await response.json();
                if (typingMsg) typingMsg.remove();

                if (!response.ok) {
                    throw new Error(data.detail || 'Explainer request failed');
                }

                // 3. Render Simplified Explanation
                let formulaBlock = '';
                if (data.formula && data.formula !== 'N/A') {
                    formulaBlock = `
                        <div class="result-section">
                            <h4><i class="fa-solid fa-square-root-variable"></i> Key Formula / Syntax</h4>
                            <div class="formula-box">${data.formula}</div>
                        </div>
                    `;
                }

                const htmlContent = `
                    <div class="qna-response-block">
                        <div class="result-section">
                            <h4><i class="fa-solid fa-signature"></i> Core Definition</h4>
                            <p>${data.definition}</p>
                        </div>
                        <div class="result-section">
                            <h4><i class="fa-solid fa-brain"></i> Simple Breakdown</h4>
                            <p>${data.simple_explanation}</p>
                        </div>
                        <div class="result-section">
                            <h4><i class="fa-solid fa-shapes"></i> Practical Example</h4>
                            <p>${data.example}</p>
                        </div>
                        ${formulaBlock}
                        <div class="result-section">
                            <h4><i class="fa-solid fa-triangle-exclamation"></i> Common Pitfalls & Mistakes</h4>
                            <p>${data.common_mistakes}</p>
                        </div>
                        <div class="result-section fact-box">
                            <h4><i class="fa-solid fa-compress"></i> Summary Takeaway</h4>
                            <p><strong>${data.summary}</strong></p>
                        </div>
                    </div>
                `;
                appendChatMessage('explain-chat-box', 'system', null, htmlContent);

            } catch (err) {
                if (typingMsg) typingMsg.remove();
                appendChatMessage('explain-chat-box', 'system', `Error: ${err.message}`);
            }
        });
    }

    // Quiz Generator Configuration Form
    const quizConfigForm = document.getElementById('quiz-config-form');
    if (quizConfigForm) {
        quizConfigForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const topic = document.getElementById('quiz-topic').value.trim();
            const difficulty = document.getElementById('quiz-difficulty').value;
            const num_questions = parseInt(document.getElementById('quiz-count').value);
            
            const submitBtn = document.getElementById('quiz-submit-btn');
            const emptyState = document.getElementById('quiz-empty-state');
            const quizPlayer = document.getElementById('quiz-player');
            const quizCompleted = document.getElementById('quiz-completed');

            if (!topic) return;

            // Set loading state
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span>Creating Quiz...</span><i class="fa-solid fa-spinner fa-spin"></i>';
            emptyState.innerHTML = `
                <i class="fa-solid fa-circle-notch fa-spin spinner-icon" style="font-size:3rem; color:var(--secondary);"></i>
                <h3>Assembling Quiz Questions</h3>
                <p>Gemini is curating multiple choice questions for "${topic}"...</p>
            `;
            emptyState.style.display = 'flex';
            quizPlayer.style.display = 'none';
            quizCompleted.style.display = 'none';

            try {
                const response = await fetch('/quiz', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, difficulty, num_questions })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || 'Quiz creation failed');
                }

                // Initialize Quiz Play
                currentQuizQuestions = data.questions;
                currentQuizIndex = 0;
                currentQuizScore = 0;
                
                emptyState.style.display = 'none';
                quizPlayer.style.display = 'block';
                
                renderQuizQuestion();

            } catch (err) {
                emptyState.innerHTML = `
                    <i class="fa-solid fa-circle-exclamation" style="color:var(--error); font-size:3rem;"></i>
                    <h3>Quiz Generation Failed</h3>
                    <p>${err.message}</p>
                `;
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<span>Generate Quiz</span><i class="fa-solid fa-circle-play"></i>';
            }
        });
    }

    // Text Summarizer Form
    const summaryForm = document.getElementById('summary-form');
    if (summaryForm) {
        summaryForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const text = document.getElementById('summary-input-text').value.trim();
            const submitBtn = document.getElementById('summary-submit-btn');
            const emptyState = document.getElementById('summary-empty-state');
            const outputBlock = document.getElementById('summary-output');

            if (!text) return;

            // Set loading
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span>Analyzing Text...</span><i class="fa-solid fa-spinner fa-spin"></i>';
            emptyState.innerHTML = `
                <i class="fa-solid fa-circle-notch fa-spin spinner-icon" style="font-size:3rem; color:var(--secondary);"></i>
                <h3>Condensing Information</h3>
                <p>EduGenie is analyzing structure, tags and generating points...</p>
            `;
            emptyState.style.display = 'flex';
            outputBlock.style.display = 'none';

            try {
                const response = await fetch('/summarize', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || 'Summarizer request failed');
                }

                emptyState.style.display = 'none';
                outputBlock.style.display = 'flex';

                // Populate Outputs
                document.getElementById('summary-text-result').textContent = data.summary;
                
                const bulletsContainer = document.getElementById('summary-bullets-result');
                bulletsContainer.innerHTML = data.bullet_points.map(bp => `<li>${bp}</li>`).join('');
                
                document.getElementById('summary-notes-result').innerHTML = data.revision_notes;

                const tagsContainer = document.getElementById('summary-tags-result');
                tagsContainer.innerHTML = data.keywords.map(kw => `<span class="tag">${kw}</span>`).join('');

            } catch (err) {
                emptyState.innerHTML = `
                    <i class="fa-solid fa-circle-exclamation" style="color:var(--error); font-size:3rem;"></i>
                    <h3>Summarization Failed</h3>
                    <p>${err.message}</p>
                `;
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<span>Summarize Content</span><i class="fa-solid fa-wand-magic-sparkles"></i>';
            }
        });
    }

    // Learning Roadmap Form
    const roadmapForm = document.getElementById('roadmap-form');
    if (roadmapForm) {
        roadmapForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const topic = document.getElementById('roadmap-topic').value.trim();
            const current_level = document.getElementById('roadmap-level').value;
            const goal = document.getElementById('roadmap-goal').value.trim();
            
            const submitBtn = document.getElementById('roadmap-submit-btn');
            const emptyState = document.getElementById('roadmap-empty-state');
            const outputBlock = document.getElementById('roadmap-output');

            if (!topic || !goal) return;

            // Set loading
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span>Architecting Roadmap...</span><i class="fa-solid fa-spinner fa-spin"></i>';
            emptyState.innerHTML = `
                <i class="fa-solid fa-circle-notch fa-spin spinner-icon" style="font-size:3rem; color:var(--secondary);"></i>
                <h3>Configuring Educational Path</h3>
                <p>Designing custom stages, tasks and gathering resources...</p>
            `;
            emptyState.style.display = 'flex';
            outputBlock.style.display = 'none';

            try {
                const response = await fetch('/roadmap', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, current_level, goal })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || 'Roadmap creation failed');
                }

                emptyState.style.display = 'none';
                outputBlock.style.display = 'flex';

                // Populate roadmap structure
                document.getElementById('roadmap-time-badge').textContent = data.estimated_timeline;
                document.getElementById('roadmap-stage-beg').textContent = data.beginner;
                document.getElementById('roadmap-stage-int').textContent = data.intermediate;
                document.getElementById('roadmap-stage-adv').textContent = data.advanced;
                document.getElementById('roadmap-stage-week').textContent = data.weekly_plan;

                // Lists
                document.getElementById('roadmap-projects').innerHTML = data.projects.map(p => `<li>${p}</li>`).join('');
                document.getElementById('roadmap-books').innerHTML = data.books.map(b => `<li>${b}</li>`).join('');
                document.getElementById('roadmap-yt').innerHTML = data.youtube_channels.map(y => `<li>${y}</li>`).join('');
                document.getElementById('roadmap-practice').innerHTML = data.practice_websites.map(pw => `<li>${pw}</li>`).join('');

                // Activate first stage tab
                const tabs = document.querySelectorAll('.stage-tab');
                tabs.forEach(t => t.classList.remove('active'));
                tabs[0].classList.add('active');

                const panes = document.querySelectorAll('.stage-pane');
                panes.forEach(p => p.classList.remove('active'));
                document.getElementById('stage-beginner').classList.add('active');

            } catch (err) {
                emptyState.innerHTML = `
                    <i class="fa-solid fa-circle-exclamation" style="color:var(--error); font-size:3rem;"></i>
                    <h3>Roadmap Generation Failed</h3>
                    <p>${err.message}</p>
                `;
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<span>Design Roadmap</span><i class="fa-solid fa-route"></i>';
            }
        });
    }
}

// Allows related topics tags to search immediately on click
function triggerQuickQuery(topic, type) {
    // Navigate to Q&A or Explainer tab
    const menuItems = document.querySelectorAll('.menu-item');
    const tabContents = document.querySelectorAll('.tab-content');
    
    menuItems.forEach(mi => {
        mi.classList.remove('active');
        if (mi.getAttribute('data-tab') === type) {
            mi.classList.add('active');
        }
    });

    tabContents.forEach(content => {
        content.classList.remove('active');
        if (content.id === `tab-${type}`) {
            content.classList.add('active');
        }
    });

    // Populate and submit form
    const input = document.getElementById(`${type}-input`);
    const form = document.getElementById(`${type}-form`);
    if (input && form) {
        input.value = topic;
        form.dispatchEvent(new Event('submit'));
    }
}

// ========================================================
// 3. QUIZ PLAY ZONE CONTROLLER
// ========================================================
function renderQuizQuestion() {
    if (currentQuizIndex >= currentQuizQuestions.length) {
        finishQuiz();
        return;
    }

    activeQuizSelected = false;
    const q = currentQuizQuestions[currentQuizIndex];
    
    // Set text headers
    document.getElementById('quiz-q-num').innerText = `Question ${currentQuizIndex + 1} of ${currentQuizQuestions.length}`;
    document.getElementById('quiz-score-badge').innerText = `Score: ${currentQuizScore}/${currentQuizIndex}`;
    document.getElementById('quiz-question-text').innerText = q.question;

    // Set progress bar
    const percentage = (currentQuizIndex / currentQuizQuestions.length) * 100;
    document.getElementById('quiz-progress-fill').style.width = `${percentage}%`;

    // Populate option button texts
    document.getElementById('quiz-opt-a').textContent = q.option_a;
    document.getElementById('quiz-opt-b').textContent = q.option_b;
    document.getElementById('quiz-opt-c').textContent = q.option_c;
    document.getElementById('quiz-opt-d').textContent = q.option_d;

    // Reset option states
    const btns = document.querySelectorAll('.quiz-option-btn');
    btns.forEach(btn => {
        btn.className = 'quiz-option-btn';
        btn.disabled = false;
    });

    // Hide feedback panel
    document.getElementById('quiz-feedback').style.display = 'none';
}

function selectQuizAnswer(selectedOption) {
    if (activeQuizSelected) return;
    activeQuizSelected = true;

    const q = currentQuizQuestions[currentQuizIndex];
    const isCorrect = selectedOption === q.correct_answer;
    
    if (isCorrect) currentQuizScore++;

    const btns = document.querySelectorAll('.quiz-option-btn');
    btns.forEach(btn => {
        btn.disabled = true;
        const opt = btn.getAttribute('data-option');
        if (opt === q.correct_answer) {
            btn.classList.add('selected-correct');
        } else if (opt === selectedOption && !isCorrect) {
            btn.classList.add('selected-incorrect');
        }
    });

    // Display feedback panel
    const feedbackBox = document.getElementById('quiz-feedback');
    const feedbackStatus = document.getElementById('quiz-feedback-status');
    const feedbackText = document.getElementById('quiz-feedback-explanation');
    
    feedbackStatus.innerText = isCorrect ? 'Correct Answer! 🎉' : 'Incorrect Choice ❌';
    feedbackStatus.style.color = isCorrect ? 'var(--success)' : 'var(--error)';
    feedbackText.textContent = q.explanation || `The correct answer is Option ${q.correct_answer}.`;
    
    feedbackBox.style.display = 'flex';
}

function nextQuizQuestion() {
    currentQuizIndex++;
    renderQuizQuestion();
}

function finishQuiz() {
    document.getElementById('quiz-progress-fill').style.width = '100%';
    document.getElementById('quiz-player').style.display = 'none';
    
    const finishedPanel = document.getElementById('quiz-completed');
    finishedPanel.style.display = 'flex';

    document.getElementById('quiz-final-score').innerText = `Your Score: ${currentQuizScore}/${currentQuizQuestions.length}`;
    
    // Custom feedback messages
    const evalText = document.getElementById('quiz-evaluation');
    const ratio = currentQuizScore / currentQuizQuestions.length;
    if (ratio >= 0.8) {
        evalText.textContent = 'Excellent! You have achieved deep mastery on this topic.';
    } else if (ratio >= 0.5) {
        evalText.textContent = 'Good attempt. Review the details and explanations to improve.';
    } else {
        evalText.textContent = 'Keep studying! Read explanations carefully and try again.';
    }
}

function restartQuizSetup() {
    document.getElementById('quiz-completed').style.display = 'none';
    document.getElementById('quiz-empty-state').style.display = 'flex';
}

// ========================================================
// 4. ROADMAP TAB TOGGLE CONTROLLER
// ========================================================
function initRoadmapTabs() {
    const tabs = document.querySelectorAll('.stage-tab');
    const panes = document.querySelectorAll('.stage-pane');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            const stage = tab.getAttribute('data-stage');
            panes.forEach(pane => {
                pane.classList.remove('active');
                if (pane.id === `stage-${stage}`) {
                    pane.classList.add('active');
                }
            });
        });
    });
}

// ========================================================
// 5. QUERY HISTORY LIFECYCLE (GET/DELETE)
// ========================================================
async function fetchHistory() {
    const search = document.getElementById('history-search').value.trim();
    const typeFilter = document.getElementById('history-filter').value;
    const historyBox = document.getElementById('history-list-box');

    try {
        let url = '/history?';
        if (search) url += `search=${encodeURIComponent(search)}&`;
        if (typeFilter) url += `query_type=${encodeURIComponent(typeFilter)}&`;

        const response = await fetch(url);
        const data = await response.json();

        if (!response.ok) throw new Error('Failed to load history list');

        if (data.length === 0) {
            historyBox.innerHTML = `
                <div class="empty-state">
                    <i class="fa-solid fa-circle-exclamation"></i>
                    <h3>No Matching Logs</h3>
                    <p>Change your filters or query parameters to view older items.</p>
                </div>
            `;
            return;
        }

        historyBox.innerHTML = '';
        
        data.forEach(item => {
            const card = document.createElement('div');
            card.className = 'glass-card history-item-card';
            card.id = `history-card-${item.query_id}`;

            const displayDate = new Date(item.created_at).toLocaleString();
            let typeLabel = '';
            let icon = '';
            
            switch (item.query_type) {
                case 'qna': typeLabel = 'Q&A Answer'; icon = 'fa-comments'; break;
                case 'explain': typeLabel = 'Simplified Concept'; icon = 'fa-lightbulb'; break;
                case 'quiz': typeLabel = 'Quiz MCQ'; icon = 'fa-circle-question'; break;
                case 'summary': typeLabel = 'Summarized Text'; icon = 'fa-file-invoice'; break;
                case 'roadmap': typeLabel = 'Learning Roadmap'; icon = 'fa-route'; break;
            }

            card.innerHTML = `
                <div class="history-item-header" onclick="toggleHistoryCollapse(${item.query_id})">
                    <div class="history-item-meta">
                        <span class="badge badge-accent"><i class="fa-solid ${icon}"></i> ${typeLabel}</span>
                        <h4 class="history-item-title" title="${item.query_text}">${item.query_text}</h4>
                        <span class="history-item-date">${displayDate}</span>
                    </div>
                    <div class="history-item-actions">
                        <button class="btn-history-delete" onclick="deleteHistoryItem(event, ${item.query_id})" title="Delete Query Log">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                        <i class="fa-solid fa-chevron-down toggle-arrow" id="history-arrow-${item.query_id}" style="color:var(--text-dark); transition: transform 0.3s ease;"></i>
                    </div>
                </div>
                <div class="history-item-body" id="history-body-${item.query_id}" style="display:none;">
                    <!-- Details will be formatted and loaded dynamically here -->
                </div>
            `;
            historyBox.appendChild(card);
            
            // pre-cache response formatting
            formatHistoryBody(item.query_id, item.query_type, item.response_data);
        });

    } catch (err) {
        historyBox.innerHTML = `
            <div class="empty-state">
                <i class="fa-solid fa-triangle-exclamation" style="color:var(--error);"></i>
                <h3>History Loading Failed</h3>
                <p>${err.message}</p>
            </div>
        `;
    }
}

function toggleHistoryCollapse(queryId) {
    const body = document.getElementById(`history-body-${queryId}`);
    const arrow = document.getElementById(`history-arrow-${queryId}`);
    if (body.style.display === 'none') {
        body.style.display = 'block';
        arrow.style.transform = 'rotate(180deg)';
    } else {
        body.style.display = 'none';
        arrow.style.transform = 'rotate(0deg)';
    }
}

// Formats detailed sub-response data in history item body
function formatHistoryBody(queryId, type, data) {
    const container = document.getElementById(`history-body-${queryId}`);
    if (!container || !data) return;

    let html = '';
    
    if (type === 'qna') {
        html = `
            <div class="qna-response-block">
                <div class="result-section">
                    <h4>Direct Answer</h4>
                    <p>${data.answer}</p>
                </div>
                <div class="result-section">
                    <h4>Detailed Explanation</h4>
                    <p>${data.explanation}</p>
                </div>
                <div class="result-section fact-box">
                    <h4>Fun Fact</h4>
                    <p>${data.interesting_fact}</p>
                </div>
            </div>
        `;
    } else if (type === 'explain') {
        let formulaBlock = '';
        if (data.formula && data.formula !== 'N/A') {
            formulaBlock = `<div class="result-section"><h4>Key Formula</h4><div class="formula-box">${data.formula}</div></div>`;
        }
        html = `
            <div class="qna-response-block">
                <div class="result-section"><h4>Definition</h4><p>${data.definition}</p></div>
                <div class="result-section"><h4>Simplified Concept</h4><p>${data.simple_explanation}</p></div>
                <div class="result-section"><h4>Example</h4><p>${data.example}</p></div>
                ${formulaBlock}
                <div class="result-section"><h4>Common Pitfalls</h4><p>${data.common_mistakes}</p></div>
                <div class="result-section fact-box"><h4>Summary Takeaway</h4><p><strong>${data.summary}</strong></p></div>
            </div>
        `;
    } else if (type === 'quiz') {
        html = `
            <div class="qna-response-block">
                ${data.questions.map((q, idx) => `
                    <div class="result-section">
                        <h4>Q${idx+1}: ${q.question}</h4>
                        <ul class="bullet-list" style="margin: 8px 0;">
                            <li>A) ${q.option_a} ${q.correct_answer === 'A' ? '✔' : ''}</li>
                            <li>B) ${q.option_b} ${q.correct_answer === 'B' ? '✔' : ''}</li>
                            <li>C) ${q.option_c} ${q.correct_answer === 'C' ? '✔' : ''}</li>
                            <li>D) ${q.option_d} ${q.correct_answer === 'D' ? '✔' : ''}</li>
                        </ul>
                        <p style="font-size:0.85rem; color:var(--text-muted);"><strong>Correct Option: ${q.correct_answer}</strong> | ${q.explanation}</p>
                    </div>
                `).join('')}
            </div>
        `;
    } else if (type === 'summary') {
        html = `
            <div class="summary-output">
                <div class="summary-block"><h4>Text Summary</h4><p>${data.summary}</p></div>
                <div class="summary-block">
                    <h4>Key Takeaways</h4>
                    <ul class="bullet-list">${data.bullet_points.map(bp => `<li>${bp}</li>`).join('')}</ul>
                </div>
                <div class="summary-block"><h4>Study Notes</h4><div class="study-notes-box">${data.revision_notes}</div></div>
                <div class="summary-block">
                    <h4>Keywords</h4>
                    <div class="keyword-tags">${data.keywords.map(kw => `<span class="tag">${kw}</span>`).join('')}</div>
                </div>
            </div>
        `;
    } else if (type === 'roadmap') {
        html = `
            <div class="roadmap-output">
                <h4>Roadmap duration: ${data.estimated_timeline}</h4>
                <div style="margin-top:12px; display:flex; flex-direction:column; gap:16px;">
                    <div><h5>Stage 1: Beginner</h5><p style="font-size:0.9rem; color:var(--text-muted); padding:10px; background:rgba(0,0,0,0.15); border-radius:6px; border:1px solid var(--glass-border); white-space:pre-line;">${data.beginner}</p></div>
                    <div><h5>Stage 2: Intermediate</h5><p style="font-size:0.9rem; color:var(--text-muted); padding:10px; background:rgba(0,0,0,0.15); border-radius:6px; border:1px solid var(--glass-border); white-space:pre-line;">${data.intermediate}</p></div>
                    <div><h5>Stage 3: Advanced</h5><p style="font-size:0.9rem; color:var(--text-muted); padding:10px; background:rgba(0,0,0,0.15); border-radius:6px; border:1px solid var(--glass-border); white-space:pre-line;">${data.advanced}</p></div>
                    <div><h5>Chronological Plan</h5><p style="font-size:0.9rem; color:var(--text-muted); padding:10px; background:rgba(0,0,0,0.15); border-radius:6px; border:1px solid var(--glass-border); white-space:pre-line;">${data.weekly_plan}</p></div>
                </div>
            </div>
        `;
    }

    container.innerHTML = html;
}

async function deleteHistoryItem(event, queryId) {
    event.stopPropagation(); // prevent collapsing/expanding click
    if (!confirm('Are you sure you want to delete this interaction log?')) return;

    try {
        const response = await fetch(`/history/${queryId}`, { method: 'DELETE' });
        const data = await response.json();
        
        if (!response.ok) throw new Error(data.detail || 'Delete failed');

        // Remove card from UI smoothly
        const card = document.getElementById(`history-card-${queryId}`);
        if (card) {
            card.style.transform = 'scale(0.9)';
            card.style.opacity = '0';
            setTimeout(() => {
                card.remove();
                // If history list is empty, trigger reload to show empty state
                const list = document.getElementById('history-list-box');
                if (list && list.children.length === 0) {
                    fetchHistory();
                }
            }, 300);
        }

    } catch (err) {
        alert(`Error deleting history log: ${err.message}`);
    }
}

// ========================================================
// 6. ADMIN PORTAL CONTROLLER (USER MONITORING & METRICS)
// ========================================================
async function fetchAdminData() {
    const userTableBody = document.getElementById('admin-users-table-body');
    const totalUsersEl = document.getElementById('admin-total-users');
    const totalQueriesEl = document.getElementById('admin-total-queries');
    const topServiceEl = document.getElementById('admin-top-service');
    const breakdownList = document.getElementById('admin-breakdown-list');

    try {
        // 1. Fetch Users
        const usersResponse = await fetch('/admin/users');
        const users = await usersResponse.json();
        
        // 2. Fetch Analytics
        const analyticsResponse = await fetch('/admin/analytics');
        const analytics = await analyticsResponse.json();

        if (!usersResponse.ok || !analyticsResponse.ok) {
            throw new Error('Failed to load administrative details');
        }

        // Fill Metrics
        totalUsersEl.innerText = analytics.total_users;
        totalQueriesEl.innerText = analytics.total_queries;
        
        // Find top feature
        let topType = 'N/A';
        let topCount = 0;
        for (const [type, count] of Object.entries(analytics.queries_by_type)) {
            if (count > topCount) {
                topCount = count;
                topType = type.toUpperCase();
            }
        }
        topServiceEl.innerText = topType !== 'N/A' ? `${topType} (${topCount})` : 'N/A';

        // Render Breakdown
        breakdownList.innerHTML = '';
        const typesMap = { 'qna': 'Q&A', 'explain': 'Explainer', 'quiz': 'Quiz', 'summary': 'Summarizer', 'roadmap': 'Roadmap' };
        for (const [type, count] of Object.entries(analytics.queries_by_type)) {
            breakdownList.innerHTML += `
                <li class="breakdown-item">
                    <span class="breakdown-name">${typesMap[type] || type} Service</span>
                    <span class="breakdown-count">${count} queries</span>
                </li>
            `;
        }

        // Render Users Table
        userTableBody.innerHTML = '';
        users.forEach(u => {
            const role = u.is_admin === 1 ? '<span class="tag" style="background:rgba(255,214,0,0.1); color:var(--warning); border-color:rgba(255,214,0,0.2);">Admin</span>' : '<span class="tag">Student</span>';
            const actionButton = u.is_admin === 1 ? '<span style="color:var(--text-dark); font-size:0.85rem;">Protected</span>' : `<button class="btn btn-secondary btn-sm" onclick="deleteUser(${u.user_id}, '${u.name}')" style="color:var(--error); border-color:rgba(255,82,82,0.25);"><i class="fa-solid fa-user-minus"></i> Delete</button>`;
            
            userTableBody.innerHTML += `
                <tr>
                    <td><strong>${u.name}</strong></td>
                    <td>${u.email}</td>
                    <td>${role}</td>
                    <td>${u.queries_count}</td>
                    <td>${actionButton}</td>
                </tr>
            `;
        });

    } catch (err) {
        userTableBody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:var(--error); padding:24px;">Failed to load admin panel data: ${err.message}</td></tr>`;
    }
}

async function deleteUser(userId, userName) {
    if (!confirm(`Warning: This will permanently delete the user account "${userName}" and all of their saved search queries, quizzes, summaries and roadmap histories. Are you sure you want to proceed?`)) return;

    try {
        const response = await fetch(`/admin/users/${userId}`, { method: 'DELETE' });
        const data = await response.json();

        if (!response.ok) throw new Error(data.detail || 'Delete failed');

        alert(`Successfully deleted user: ${userName}`);
        fetchAdminData(); // Refresh UI metrics and table

    } catch (err) {
        alert(`Error deleting user: ${err.message}`);
    }
}
