import secrets
import string

def generate_password(length=16, use_upper=True, use_lower=True,
                      use_digits=True, use_symbols=False):
    pool = ''
    if use_upper:   pool += string.ascii_uppercase
    if use_lower:   pool += string.ascii_lowercase
    if use_digits:  pool += string.digits
    if use_symbols: pool += '!@#$%^&*()-_=+[]{}|;:,.<>?'

    if not pool:
        raise ValueError("Выберите хотя бы один тип символов")

    return ''.join(secrets.choice(pool) for _ in range(length))

print(generate_password(length=20, use_symbols=True))