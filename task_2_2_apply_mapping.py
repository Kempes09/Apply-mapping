#task_2_2_apply_mapping.py
def read_ciphertext(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return f.read()

def read_mapping(filename):

    mapping = {}
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split()
            if len(parts) >= 2 and len(parts[0]) == 1 and len(parts[1]) == 1:
                cipher_char = parts[0].upper()
                plain_char = parts[1].upper()
                if cipher_char.isalpha() and plain_char.isalpha():
                    mapping[cipher_char] = plain_char
    return mapping


def apply_mapping(ciphertext, mapping):
    result = []
    for char in ciphertext:
        if char.isalpha():
            cipher = char.upper()
            if cipher in mapping:
                result.append(mapping[cipher].lower())
            else:
                result.append('_')
        else:
            result.append(char)
    return ''.join(result)

    
def write_plaintext(filename, text):
    """Write decrypted text to output file."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text)

def main():
    ciphertext = read_ciphertext('ciphertext.txt')
    mapping = read_mapping('mapping_file.txt')
    
    print(f"Loaded {len(mapping)} character mappings")
    print("Mapping:", mapping)

    plaintext = apply_mapping(ciphertext, mapping)
    write_plaintext('plaintext.txt', plaintext)

    print("\nDecryption complete. Output written to plaintext.txt\n")
    print("First 500 characters of plaintext:")
    print("-" * 50)
    print(plaintext[:500])
    print("-" * 50)

if __name__ == "__main__":
    main()
   