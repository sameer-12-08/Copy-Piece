from flask import Flask, render_template, request, jsonify
from algorithms import rabin_karp, lcs, measure_execution_time
from utils import extract_phrases, calculate_similarity_score, highlight_text

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    if not data or 'doc1' not in data or 'doc2' not in data:
        return jsonify({'error': 'Missing document content'}), 400

    doc1 = data['doc1']
    doc2 = data['doc2']

    # 1. Exact Match via Rabin-Karp
    # We will split doc1 into phrases and search for them in doc2
    phrases = extract_phrases(doc1, words_per_phrase=5)
    
    rabin_karp_matches = []
    
    def run_rabin_karp():
        matches = []
        for phrase in phrases:
            indices = rabin_karp(doc2, phrase)
            if indices:
                matches.append({
                    'pattern': phrase,
                    'indices': indices
                })
        return matches

    rk_time_ms, rabin_karp_matches = measure_execution_time(run_rabin_karp)

    # Highlight doc2 based on found phrases from doc1
    highlighted_doc2 = highlight_text(doc2, rabin_karp_matches)
    
    # Also find matches in doc1 to highlight them (where doc2 phrases are found in doc1)
    # For a symmetrical view, we search doc2's phrases in doc1
    doc2_phrases = extract_phrases(doc2, words_per_phrase=5)
    doc1_matches = []
    for phrase in doc2_phrases:
        indices = rabin_karp(doc1, phrase)
        if indices:
            doc1_matches.append({
                'pattern': phrase,
                'indices': indices
            })
    highlighted_doc1 = highlight_text(doc1, doc1_matches)

    # 2. Longest Common Subsequence
    # We will run LCS on the raw text (or we could run it on words to be more robust, 
    # but the prompt implies basic string matching)
    lcs_time_ms, (lcs_length, lcs_result) = measure_execution_time(lcs, doc1, doc2)

    # 3. Calculate Overall Score
    score = calculate_similarity_score(doc1, doc2, rabin_karp_matches, lcs_length)

    response = {
        "plagiarism_score": score,
        "rabin_karp_matches": rabin_karp_matches,
        "lcs_result": lcs_result,
        "execution_times": {
            "rabin_karp_ms": round(rk_time_ms, 2),
            "lcs_ms": round(lcs_time_ms, 2)
        },
        "highlighted_doc1": highlighted_doc1,
        "highlighted_doc2": highlighted_doc2
    }

    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)
