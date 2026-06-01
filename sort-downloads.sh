#!/bin/bash

DOWNLOADS="$HOME/Downloads"

# Файлы которые нельзя трогать
PROTECTED=(
    "amx0becnh1jy.png"
    "d6a823380920b4cc838e52682d80ba72.png"
    "f05b4bd0cec74ee4f62af4667551d411.jpg"
    "f403f063a3e152ca445cbb59dc9751ec.png"
)

is_protected() {
    local filename="$1"
    for p in "${PROTECTED[@]}"; do
        if [[ "$filename" == "$p" ]]; then
            return 0
        fi
    done
    return 1
}

move_file() {
    local file="$1"
    local filename=$(basename "$file")

    # Пропускаем защищённые файлы
    if is_protected "$filename"; then
        return
    fi

    # Пропускаем папки
    if [[ -d "$file" ]]; then
        return
    fi

    local ext="${filename##*.}"
    ext="${ext,,}" # lowercase
    local dest=""

    case "$ext" in
        jpg|jpeg|png|gif|webp|bmp|svg|ico|tiff|heic)
            dest="$DOWNLOADS/Images" ;;
        mp4|mkv|avi|mov|wmv|flv|webm|m4v|3gp)
            dest="$DOWNLOADS/Videos" ;;
        pdf|doc|docx|txt|odt|xls|xlsx|ppt|pptx|csv|md|rtf)
            dest="$DOWNLOADS/Documents" ;;
        zip|tar|gz|bz2|xz|rar|7z|tgz|zst)
            dest="$DOWNLOADS/Archives" ;;
        mp3|flac|ogg|wav|aac|m4a|opus|wma)
            dest="$DOWNLOADS/Music" ;;
        appimage|deb|exe|rpm|flatpakref|msi)
            dest="$DOWNLOADS/Apps" ;;
        *)
            dest="$DOWNLOADS/Other" ;;
    esac

    mkdir -p "$dest"

    # Если файл с таким именем уже есть — добавляем timestamp
    if [[ -e "$dest/$filename" ]]; then
        local base="${filename%.*}"
        local ts=$(date +%s)
        mv "$file" "$dest/${base}_${ts}.${ext}"
    else
        mv "$file" "$dest/$filename"
    fi

    echo "$(date): moved $filename → $dest"
}

# Сортируем все текущие файлы в Downloads
for file in "$DOWNLOADS"/*; do
    move_file "$file"
done
