document.addEventListener('DOMContentLoaded', () => {
    const searchBtn = document.getElementById('search-btn');
    const queryInput = document.getElementById('query-input');
    
    const loader = document.getElementById('loader');
    const errorContainer = document.getElementById('error-container');
    const resultsLayout = document.getElementById('results-layout');
    
    const aiExplanationEl = document.getElementById('ai-explanation');
    const confidenceBadge = document.getElementById('confidence-badge');
    const fundContextEl = document.getElementById('fund-context-container');
    const driversFeedEl = document.getElementById('drivers-feed');
    const newsCountEl = document.getElementById('news-count');
    const categoriesContainer = document.getElementById('categories-container');

    searchBtn.addEventListener('click', performAnalysis);
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performAnalysis();
    });

    async function performAnalysis() {
        const query = queryInput.value.trim();
        
        if (!query) {
            showError("Please enter a question to analyze.");
            return;
        }

        showLoader();

        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });
            
            const data = await response.json();
            
            if (data.error) {
                showError(data.error || data.response || "An error occurred.");
                return;
            }

            renderResults(data);
        } catch (err) {
            showError("Network error: Failed to fetch analysis data.");
            console.error(err);
        }
    }

    function renderResults(data) {
        hideLoader();
        resultsLayout.classList.remove('hidden');

        // Explanation
        aiExplanationEl.textContent = data.explanation;
        
        // Confidence
        confidenceBadge.textContent = `Confidence: ${data.analysis.confidence_score}%`;
        
        // ETF Card
        fundContextEl.innerHTML = '';
        const changeStr = String(data.analysis.change);
        const isPos = data.analysis.change > 0;
        const isFlat = data.analysis.change === 0;
        const perfClass = isPos ? 'text-bullish' : (isFlat ? 'text-neutral' : 'text-bearish');
        const icon = isPos ? 'fa-arrow-trend-up' : (isFlat ? 'fa-minus' : 'fa-arrow-trend-down');
        const sign = isPos ? '+' : '';
        
        fundContextEl.innerHTML = `
            <div class="fund-card">
                <div class="fund-info">
                    <span class="fund-symbol">${data.analysis.etf_name}</span>
                    <span class="fund-price">Price: $${data.analysis.price.toFixed(2)}</span>
                </div>
                <div class="fund-change ${perfClass}">
                    <i class="fa-solid ${icon}"></i> ${sign}${data.analysis.change.toFixed(2)}
                </div>
            </div>
        `;

        // News Signals
        driversFeedEl.innerHTML = '';
        newsCountEl.textContent = `${data.analysis.key_signals.news_counts} recent signals`;
        
        if (data.analysis.top_reasons && data.analysis.top_reasons.length > 0) {
            data.analysis.top_reasons.forEach(reason => {
                const div = document.createElement('div');
                div.className = 'news-item';
                div.innerHTML = `<h3>${reason}</h3>`;
                driversFeedEl.appendChild(div);
            });
        } else {
            driversFeedEl.innerHTML = '<p style="color: var(--text-secondary);">No recent market-moving news found.</p>';
        }

        // Categories
        categoriesContainer.innerHTML = '';
        const categories = data.analysis.key_signals.categories;
        for (const [cat, count] of Object.entries(categories)) {
            if (count > 0 || cat === "Macro" || cat === "Sector" || cat === "Market") {
                const iconMap = {
                    "Macro": "fa-globe",
                    "Sector": "fa-industry",
                    "Market": "fa-chart-line",
                    "General": "fa-newspaper"
                };
                const icon = iconMap[cat] || "fa-tag";
                
                const div = document.createElement('div');
                div.className = 'category-tag';
                div.innerHTML = `
                    <i class="fa-solid ${icon}" style="color: var(--accent-color); font-size: 1.25rem;"></i>
                    <span>${cat}</span>
                    <strong style="margin-left: auto;">${count}</strong>
                `;
                categoriesContainer.appendChild(div);
            }
        }
    }

    function showLoader() {
        loader.classList.remove('hidden');
        errorContainer.classList.add('hidden');
        resultsLayout.classList.add('hidden');
    }

    function hideLoader() {
        loader.classList.add('hidden');
    }

    function showError(msg) {
        hideLoader();
        errorContainer.textContent = msg;
        errorContainer.classList.remove('hidden');
    }
});
