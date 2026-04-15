import math


# Function to define and calculate our values for RSA encryption
def find_rsa_exponents(p, q):
    n = p * q
    phi_n = (p - 1) * (q - 1)

    # Choose e (start with small odd numbers)
    e = 3
    while math.gcd(e, phi_n) != 1:
        e += 2

    # Calculate d (modular inverse of e mod phi_n)
    d = pow(e, -1, phi_n)

    return e, d, n


# Conducts RSA encryption
def rsa_encrypt_number(message, e, n):
    return pow(message, e, n)


# based on defined RSA n, calculates the max character space possible to have encrypted values < n
def calculate_max_chars(n):
    max_chars = int(math.sqrt(n + 1))

    # Verify this works
    max_block_value = (max_chars - 1) + (max_chars - 1) * max_chars
    if max_block_value >= n:
        max_chars -= 1

    return max_chars


# Convert character to number (a=0, b=1, ..., up to max_chars-1)
def char_to_number(char, max_chars):
    char = char.lower()
    max_letter = chr(ord('a') + max_chars - 1)

    if char < 'a' or char > max_letter:
        raise ValueError(f"Character '{char}' must be a-{max_letter} only")
    return ord(char) - ord('a')


# Convert number to character (0=a, 1=b, ...)
def number_to_char(num, max_chars):
    if num < 0 or num >= max_chars:
        raise ValueError(f"Number {num} is out of range (must be 0-{max_chars - 1})")
    return chr(num + ord('a'))

    # Mix two characters using formula: char1 + char2 * max_chars
    # First block stores the original text length


def text_to_blocks_mixed(text, n, max_chars, block_size=2):
    blocks = []

    # Store original length as first block
    original_length = len(text)
    blocks.append(original_length)

    # Pad with 'a' if necessary
    if len(text) % block_size != 0:
        padding_needed = block_size - (len(text) % block_size)
        text += 'a' * padding_needed

    # Process characters in groups of block_size
    for i in range(0, len(text), block_size):
        char1 = char_to_number(text[i], max_chars)
        char2 = char_to_number(text[i + 1], max_chars)

        # Mix them: block = char1 + char2 * max_chars
        block_value = char1 + char2 * max_chars

        # Safety check
        if block_value >= n:
            raise ValueError(f"Block value {block_value} exceeds n={n}")

        blocks.append(block_value)

    return blocks
    # Unmix the characters using stored length
    # First block is the original length


def blocks_to_text_mixed(blocks, max_chars, block_size=2):
    if len(blocks) == 0:
        return ''

    # First block is the original length
    original_length = blocks[0]

    text = ''
    # Process remaining blocks (skip first block which is length)
    for block in blocks[1:]:
        char2 = block // max_chars
        char1 = block % max_chars

        text += number_to_char(char1, max_chars)
        text += number_to_char(char2, max_chars)

    # Trim to original length
    return text[:original_length]


# Convert blocks to string representation
def blocks_to_string(blocks, n):
    block_width = len(str(n - 1))
    block_strings = [str(block).zfill(block_width) for block in blocks]
    return ''.join(block_strings)


# Convert string representation back to blocks
def string_to_blocks(cipher_string, n):
    block_width = len(str(n - 1))
    blocks = []
    for i in range(0, len(cipher_string), block_width):
        block_str = cipher_string[i:i + block_width]
        blocks.append(int(block_str))
    return blocks


# Encrypt text using RSA
def rsa_encrypt_text(plaintext, e, n, block_size=2):
    max_chars = calculate_max_chars(n)
    blocks = text_to_blocks_mixed(plaintext, n, max_chars, block_size)
    encrypted_blocks = [rsa_encrypt_number(block, e, n) for block in blocks]
    return blocks_to_string(encrypted_blocks, n)


# define used primes
p = 11
q = 19

# Main run of encryption portion of experiment
e, d, n = find_rsa_exponents(p, q)
max_chars = calculate_max_chars(n)
max_letter = chr(ord('a') + max_chars - 1)

print(f"n = {n}")
print(f"Public key (e, n): ({e}, {n})")
print(f"Private key (d, n): ({d}, {n})")
print(f"Character set: a-{max_letter} ({max_chars} characters)")

message = "hideme"
print(f"Message: {message}")
cipher = rsa_encrypt_text(message, e, n)
print(cipher)