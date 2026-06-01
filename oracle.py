#!/usr/bin/env python3
import os
import sys

BLOCK_SIZE = 512

def read_oracle(source="/dev/urandom"):
    try:
        with open(source, "rb") as f:
            if source not in ("/dev/urandom", "/dev/random"):
                # Для диска — прыгаем в случайное место
                import random
                size = os.path.getsize(source) if os.path.isfile(source) else 1024 * 1024 * 1024
                offset = random.randint(0, max(0, size - BLOCK_SIZE))
                offset -= offset % 512  # выравнивание по сектору
                f.seek(offset)
            data = f.read(BLOCK_SIZE)
    except PermissionError:
        print(f"Нет доступа к {source}. Попробуй запустить через sudo.")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Устройство {source} не найдено.")
        sys.exit(1)
    return data

def display(data):
    print("\n" + "="*64)
    print("           О Р А К У Л   Г О В О Р И Т")
    print("="*64 + "\n")
    
    line = ""
    for byte in data:
        ch = chr(byte)
        if ch.isprintable() and ch != '\x7f':
            line += ch
        else:
            line += '.'
        if len(line) == 64:
            print(line)
            line = ""
    if line:
        print(line)
    
    print("\n" + "="*64 + "\n")

if __name__ == "__main__":
    source = sys.argv[1] if len(sys.argv) > 1 else "/dev/urandom"
    print(f"Источник: {source}")
    data = read_oracle(source)
    display(data)
