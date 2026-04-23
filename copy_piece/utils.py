import re

def extract_phrases(text, words_per_phrase=5):
    """
    Extracts consecutive phrases of a certain word count from text for exact matching.
    """
    # Clean text to normalize whitespace but keep punctuation for exact matching context
    words = re.findall(r'\S+', text)
    phrases = []
    
    if len(words) < words_per_phrase:
        # If the text is shorter than the phrase length, just use the whole text if it has any words
        if words:
             phrases.append(" ".join(words))
        return phrases

    for i in range(len(words) - words_per_phrase + 1):
        phrase = " ".join(words[i:i + words_per_phrase])
        phrases.append(phrase)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_phrases = []
    for p in phrases:
        if p not in seen:
            seen.add(p)
            unique_phrases.append(p)
            
    return unique_phrases

def calculate_similarity_score(doc1, doc2, exact_matches, lcs_length, exact_weight=0.6, paraphrase_weight=0.4):
    """
    Calculates the final plagiarism score.
    """
    if not doc1 or not doc2:
        return 0.0

    len1 = len(doc1)
    len2 = len(doc2)
    min_len = min(len1, len2)
    max_len = max(len1, len2)
    
    if max_len == 0:
        return 0.0
        
    # Calculate coverage of exact matches
    # This is a simplification. To be perfectly accurate, we'd need to merge overlapping intervals.
    # We will estimate based on the length of matched phrases.
    exact_match_chars = 0
    # Create a boolean array to track matched characters to avoid counting overlaps twice
    matched_chars_mask = [False] * len2
    
    for match in exact_matches:
        pattern = match['pattern']
        for start_idx in match['indices']:
            for i in range(start_idx, min(start_idx + len(pattern), len2)):
                matched_chars_mask[i] = True
                
    exact_match_chars = sum(matched_chars_mask)
    
    normalized_rabin_karp = (exact_match_chars / min_len) * 100 if min_len > 0 else 0
    
    # Normalized LCS
    normalized_lcs = (lcs_length / max_len) * 100 if max_len > 0 else 0
    
    # Cap at 100%
    normalized_rabin_karp = min(100.0, normalized_rabin_karp)
    normalized_lcs = min(100.0, normalized_lcs)

    plagiarism_score = (exact_weight * normalized_rabin_karp) + (paraphrase_weight * normalized_lcs)
    
    return min(100.0, round(plagiarism_score, 2))

def highlight_text(text, matches, css_class="highlight-exact"):
    """
    Wraps matched substrings in HTML span tags for highlighting.
    Needs to handle overlapping matches carefully.
    """
    if not text or not matches:
        return text

    # Flatten all matches into a list of intervals [start, end]
    intervals = []
    for match in matches:
        pattern_len = len(match['pattern'])
        for start_idx in match['indices']:
            intervals.append([start_idx, start_idx + pattern_len])
            
    if not intervals:
        return text

    # Merge overlapping intervals
    intervals.sort(key=lambda x: x[0])
    merged_intervals = [intervals[0]]
    for current in intervals[1:]:
        previous = merged_intervals[-1]
        if current[0] <= previous[1]:
            previous[1] = max(previous[1], current[1])
        else:
            merged_intervals.append(current)

    # Reconstruct string with highlights
    result = []
    last_idx = 0
    
    for start, end in merged_intervals:
        result.append(text[last_idx:start])
        result.append(f'<span class="{css_class}">')
        result.append(text[start:end])
        result.append('</span>')
        last_idx = end
        
    result.append(text[last_idx:])
    return "".join(result)
