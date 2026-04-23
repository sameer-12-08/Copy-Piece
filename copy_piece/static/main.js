document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyze-btn');
    const doc1Input = document.getElementById('doc1');
    const doc2Input = document.getElementById('doc2');
    const loadingDiv = document.getElementById('loading');
    const resultsSection = document.getElementById('results-section');

    // Result elements
    const similarityScoreEl = document.getElementById('similarity-score');
    const rkTimeEl = document.getElementById('rk-time');
    const lcsTimeEl = document.getElementById('lcs-time');
    const doc1HighlightedEl = document.getElementById('doc1-highlighted');
    const doc2HighlightedEl = document.getElementById('doc2-highlighted');
    const lcsLengthEl = document.getElementById('lcs-length');
    const lcsTextEl = document.getElementById('lcs-text');

    analyzeBtn.addEventListener('click', async () => {
        const doc1Text = doc1Input.value.trim();
        const doc2Text = doc2Input.value.trim();

        if (!doc1Text || !doc2Text) {
            alert('Please enter text in both document fields.');
            return;
        }

        // Show loading, hide results
        analyzeBtn.disabled = true;
        loadingDiv.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    doc1: doc1Text,
                    doc2: doc2Text
                })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();
            displayResults(data);

        } catch (error) {
            console.error('Analysis failed:', error);
            alert('An error occurred during analysis. Check the console for details.');
        } finally {
            analyzeBtn.disabled = false;
            loadingDiv.classList.add('hidden');
        }
    });

    function displayResults(data) {
        // Update Score
        const score = data.plagiarism_score;
        similarityScoreEl.textContent = `${score}%`;
        
        similarityScoreEl.className = 'score-value'; // Reset
        if (score >= 70) {
            similarityScoreEl.classList.add('score-high');
        } else if (score >= 30) {
            similarityScoreEl.classList.add('score-medium');
        } else {
            similarityScoreEl.classList.add('score-low');
        }

        // Update Times
        rkTimeEl.textContent = data.execution_times.rabin_karp_ms;
        lcsTimeEl.textContent = data.execution_times.lcs_ms;

        // Update Highlights
        doc1HighlightedEl.innerHTML = data.highlighted_doc1 || doc1Input.value;
        doc2HighlightedEl.innerHTML = data.highlighted_doc2 || doc2Input.value;

        // Update LCS details
        lcsLengthEl.textContent = data.lcs_result.length;
        lcsTextEl.textContent = data.lcs_result;

        // Show results
        resultsSection.classList.remove('hidden');
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
});
