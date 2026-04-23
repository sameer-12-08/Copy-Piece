import time

def rabin_karp(text, pattern, d=256, q=101):
    """
    Rabin-Karp algorithm for exact pattern matching.
    Returns a list of starting indices where pattern is found in text.
    """
    if not pattern or not text or len(pattern) > len(text):
        return []

    n = len(text)
    m = len(pattern)
    h = 1
    p = 0  # hash value for pattern
    t = 0  # hash value for text
    result = []

    # The value of h would be "pow(d, m-1)%q"
    for i in range(m - 1):
        h = (h * d) % q

    # Calculate the hash value of pattern and first window of text
    for i in range(m):
        p = (d * p + ord(pattern[i])) % q
        t = (d * t + ord(text[i])) % q

    # Slide the pattern over text one by one
    for i in range(n - m + 1):
        # Check the hash values of current window of text and pattern.
        # If the hash values match then only check for characters on by one
        if p == t:
            match = True
            for j in range(m):
                if text[i + j] != pattern[j]:
                    match = False
                    break
            if match:
                result.append(i)

        # Calculate hash value for next window of text: Remove leading digit,
        # add trailing digit
        if i < n - m:
            t = (d * (t - ord(text[i]) * h) + ord(text[i + m])) % q
            # We might get negative value of t, converting it to positive
            if t < 0:
                t = t + q

    return result

def lcs(X, Y):
    """
    Longest Common Subsequence using Dynamic Programming.
    Returns the length of LCS and the LCS string itself.
    """
    m = len(X)
    n = len(Y)

    if m == 0 or n == 0:
        return 0, ""

    # Create a table to store lengths of longest common suffixes of substrings
    # Note: L[i][j] contains length of LCS of X[0..i-1] and Y[0..j-1]
    L = [[0 for _ in range(n + 1)] for _ in range(m + 1)]

    # Build L[m+1][n+1] in bottom up fashion
    for i in range(m + 1):
        for j in range(n + 1):
            if i == 0 or j == 0:
                L[i][j] = 0
            elif X[i - 1] == Y[j - 1]:
                L[i][j] = L[i - 1][j - 1] + 1
            else:
                L[i][j] = max(L[i - 1][j], L[i][j - 1])

    # Following code is used to print LCS
    index = L[m][n]
    length = index
    
    # Create a character array to store the lcs string
    lcs_algo = [""] * (index + 1)
    lcs_algo[index] = ""

    # Start from the right-most-bottom-most corner and
    # one by one store characters in lcs_algo[]
    i = m
    j = n
    while i > 0 and j > 0:
        # If current character in X[] and Y are same, then
        # current character is part of LCS
        if X[i - 1] == Y[j - 1]:
            lcs_algo[index - 1] = X[i - 1]
            i -= 1
            j -= 1
            index -= 1
        # If not same, then find the larger of two and
        # go in the direction of larger value
        elif L[i - 1][j] > L[i][j - 1]:
            i -= 1
        else:
            j -= 1

    return length, "".join(lcs_algo)

def measure_execution_time(func, *args):
    """
    Measures the execution time of a given function in milliseconds.
    """
    start_time = time.perf_counter()
    result = func(*args)
    end_time = time.perf_counter()
    duration_ms = (end_time - start_time) * 1000
    return duration_ms, result
