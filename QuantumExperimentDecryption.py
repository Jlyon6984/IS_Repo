import math
import random



#Decrypts RSA encyrpted values
def rsa_decrypt_number(ciphertext, d, n):
    return pow(ciphertext, d, n)

#based on defined RSA n, calculates the max character space possible to have encrypted values < n
def calculate_max_chars(n):
    max_chars = int(math.sqrt(n + 1))

    # Verify this works
    max_block_value = (max_chars - 1) + (max_chars - 1) * max_chars
    if max_block_value >= n:
        max_chars -= 1

    return max_chars
#  Convert character to number (a=0, b=1, ..., up to max_chars-1)
def char_to_number(char, max_chars):

    char = char.lower()
    max_letter = chr(ord('a') + max_chars - 1)

    if char < 'a' or char > max_letter:
        raise ValueError(f"Character '{char}' must be a-{max_letter} only")
    return ord(char) - ord('a')


# Convert number to character (0=a, 1=b, ...)
def number_to_char(num, max_chars):
    if num < 0 or num >= max_chars:
        raise ValueError(f"Number {num} is out of range (must be 0-{max_chars-1})")
    return chr(num + ord('a'))





#Convert string representation back to blocks
def string_to_blocks(cipher_string, n):

    block_width = len(str(n - 1))
    blocks = []
    for i in range(0, len(cipher_string), block_width):
        block_str = cipher_string[i:i + block_width]
        blocks.append(int(block_str))
    return blocks


 # Unmix the characters using stored length
 #    First block is the original length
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

#Decrypt text using RSA
def rsa_decrypt_text(cipher_string, d, n, block_size=2):

    max_chars = calculate_max_chars(n)
    encrypted_blocks = string_to_blocks(cipher_string, n)
    decrypted_blocks = [rsa_decrypt_number(block, d, n) for block in encrypted_blocks]
    return blocks_to_text_mixed(decrypted_blocks, max_chars, block_size)

# Function that takes in p, q and e RSA values and uses them to calculate the private d value
def calculate_d_from_primes_and_e(p, q, e):
    n = p * q
    print(f"Step 1: Calculate n = p × q")
    print(f"        n = {p} × {q} = {n}")

    phi_n = (p - 1) * (q - 1)
    print(f"\nStep 2: Calculate φ(n) = (p-1)(q-1)")
    print(f"        φ(n) = ({p}-1)({q}-1) = {p - 1} × {q - 1} = {phi_n}")

    gcd_result = math.gcd(e, phi_n)
    print(f"\nStep 3: Verify e is coprime to φ(n)")
    print(f"        gcd(e, φ(n)) = gcd({e}, {phi_n}) = {gcd_result}")

    if gcd_result != 1:
        raise ValueError(f"e={e} is not coprime to φ(n)={phi_n}. Invalid RSA parameters!")
    print(f"e is valid!")

    d = pow(e, -1, phi_n)
    print(f"\nStep 4: Calculate d = e−1 mod φ(n)")
    print(f"        d = {e}−1 mod {phi_n} = {d}")

    print(f"\nStep 5: Verify (e × d) mod φ(n) = 1")
    verification = (e * d) % phi_n
    print(f"        ({e} × {d}) mod {phi_n} = {verification}")

    if verification == 1:
        print(f"Correct!")
    else:
        print(f"Error in calculation!")

    return d


#main run for decryption experiment
encrypted_message = "085092071106"
decrypted_text = rsa_decrypt_text(encrypted_message,103,209)
print("Decrypted Message is: ", decrypted_text)