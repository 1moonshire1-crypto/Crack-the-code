import random
import os
import string

# ---------- File utilities ----------
def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write_file(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

# ---------- Character shift (Caesar) ----------
def shift_char(c, shift):
    """
    Shift a single character by 'shift' positions.
    This shifts letters A-Z and a-z. Non-letters are returned unchanged.
    'shift' can be negative for decrypting.
    """
    if 'A' <= c <= 'Z':
        base = ord('A')
        # use modulo to wrap around alphabet
        return chr((ord(c) - base + shift) % 26 + base)
    elif 'a' <= c <= 'z':
        base = ord('a')
        return chr((ord(c) - base + shift) % 26 + base)
    else:
        return c

# ---------- Encryption ----------
def encrypt_text(plaintext):
    # choose a random key between 1 and 25
    key = random.randint(1, 25)
    # build ciphertext using a for loop and a list
    out_chars = []
    for ch in plaintext:
        out_chars.append(shift_char(ch, key))
    ciphertext = "".join(out_chars)
    return key, ciphertext

# ---------- Decryption with known key ----------
def decrypt_with_key(ciphertext, key):
    # decrypt by shifting by -key
    out_chars = []
    for ch in ciphertext:
        out_chars.append(shift_char(ch, -key))
    return "".join(out_chars)

# ---------- Brute-force attack (try all 25 keys) ----------
def brute_force(ciphertext):
    # Try keys 1..25 (0 would be identity)
    candidates = []
    for k in range(1, 26):
        candidate = decrypt_with_key(ciphertext, k)
        candidates.append((k, candidate))
    return candidates

# ---------- Frequency analysis ----------
def frequency_analysis(ciphertext):
    # Count letter frequencies A-Z (case-insensitive)
    counts = [0] * 26  # list of 26 zeros
    for ch in ciphertext:
        if 'A' <= ch <= 'Z':
            idx = ord(ch) - ord('A')
            counts[idx] += 1
        elif 'a' <= ch <= 'z':
            idx = ord(ch) - ord('a')
            counts[idx] += 1
        # else: ignore non-letters

    # find index of most frequent letter
    max_count = -1
    max_idx = 0
    for i in range(26):  # use a for loop to find max
        if counts[i] > max_count:
            max_count = counts[i]
            max_idx = i

    # ciphertext letter with highest freq:
    cipher_most = chr(max_idx + ord('A'))

    # assume cipher_most corresponds to plaintext 'E'
    # key = (cipher_letter - plaintext_letter) mod 26
    assumed_plain = 'E'
    key_guess = (max_idx - (ord(assumed_plain) - ord('A'))) % 26

    # decrypt using guessed key
    guessed_plaintext = decrypt_with_key(ciphertext, key_guess)

    # Return details
    freq_list = [(chr(i + ord('A')), counts[i]) for i in range(26)]
    return {
        'counts': freq_list,
        'most_common_cipher_letter': cipher_most,
        'guessed_key': key_guess,
        'guessed_plaintext': guessed_plaintext,
        'most_count': max_count
    }

# ---------- Main lab flow ----------
def main():
    plaintext_path = 'plaintext.txt'
    ciphertext_path = 'ciphertext.txt'
    bruteforce_output_path = 'bruteforce_results.txt'

    # If plaintext file doesn't exist, create a simple example so user can run immediately.
    if not os.path.isfile(plaintext_path):
        sample = ("This is a sample secret message. "
                  "Use this file to test the Caesar cipher program.")
        write_file(plaintext_path, sample)
        print(f"No '{plaintext_path}' found — created a sample file for you.")

    # 1) Read plaintext
    plaintext = read_file(plaintext_path)
    print("Plaintext loaded from", plaintext_path)
    print("Plaintext preview:", repr(plaintext[:80]) + ('...' if len(plaintext) > 80 else ''))

    # 2) Encrypt with random key and save ciphertext
    key_used, ciphertext = encrypt_text(plaintext)
    write_file(ciphertext_path, ciphertext)
    print(f"Encrypted text saved to '{ciphertext_path}'. (Secret key was {key_used})")

    # 3) Brute-force: try all keys and save results
    candidates = brute_force(ciphertext)
    # write all candidates to file with labels
    lines = []
    for k, cand in candidates:
        label = f"Key {k:2d} => {cand}"
        lines.append(label)
    write_file(bruteforce_output_path, "\n\n".join(lines))
    print(f"Brute-force candidates written to '{bruteforce_output_path}'.")
    print("Brute-force candidates (first 6 shown):")
    for k, cand in candidates[:6]:
        print(f"  Key {k:2d} => {cand[:60]}{'...' if len(cand) > 60 else ''}")
    print("... (check the results file to see all 25 candidates)")

    # 4) Frequency analysis (assume most common cipher letter -> 'E')
    freq_result = frequency_analysis(ciphertext)
    print("\nFrequency analysis results:")
    print("Most common ciphertext letter:", freq_result['most_common_cipher_letter'],
          "count:", freq_result['most_count'])
    print("Guessed key (assuming that maps to 'E'):", freq_result['guessed_key'])
    print("Decryption using guessed key (preview):")
    print(freq_result['guessed_plaintext'][:300] + ('...' if len(freq_result['guessed_plaintext']) > 300 else ''))

    # Extra helpful info: show several most common plaintext letters you might try
    # (If single-pass freq-analysis fails, you can try mapping to other common letters)
    common_plain_letters = ['E','T','A','O','I','N']  # common English letters
    print("\nOptional: Try mapping the most common ciphertext letter to other common plaintext letters:")
    for p in common_plain_letters:
        k_try = (ord(freq_result['most_common_cipher_letter']) - ord(p)) % 26
        out_try = decrypt_with_key(ciphertext, k_try)
        print(f" Map to {p}: key={k_try:2d} => {out_try[:120]}{'...' if len(out_try) > 120 else ''}")

    # Final note to user
    print("\nDone. Files created/updated:")
    print(" - plaintext:", plaintext_path)
    print(" - ciphertext:", ciphertext_path)
    print(" - brute-force candidates:", bruteforce_output_path)
    print("\nNotes:")
    print(" - Brute-force will always produce the correct plaintext among the 25 candidates.")
    print(" - Frequency analysis may fail for short messages or unusual text because E might not be the most common letter.")

if __name__ == '__main__':
    main()
