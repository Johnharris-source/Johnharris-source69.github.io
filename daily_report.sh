#!/bin/bash

# ─── НАСТРОЙКИ ────────────────────────────────────────────────────────────────
VAULT="$HOME/Documents/Obsidian Vault"
NOTES_DIR="$VAULT/Дневник"
HISTFILE_ZSH="$HOME/.zsh_history"
PACMAN_LOG="/var/log/pacman.log"
DATE=$(date '+%Y-%m-%d')
YESTERDAY=$(date -d yesterday '+%Y-%m-%d')
OUT="$NOTES_DIR/$DATE.md"

mkdir -p "$NOTES_DIR"

# ─── HELPERS ──────────────────────────────────────────────────────────────────

section() { echo -e "\n## $1\n"; }
item()    { echo "- $1"; }

# ─── НАЧАЛО ФАЙЛА ─────────────────────────────────────────────────────────────

{
echo "---"
echo "date: $DATE"
echo "tags: [дневник, авто]"
echo "---"
echo ""
echo "# 📋 Отчёт за $DATE"
echo ""
echo "> Автоматически сгенерировано daily_report.sh"

# ─── PACMAN: установка/удаление ───────────────────────────────────────────────
section "📦 Пакеты"

if [[ -f "$PACMAN_LOG" ]]; then
    INSTALLED=$(grep "^\[$DATE" "$PACMAN_LOG" | grep "\[ALPM\] installed" | sed 's/.*installed \(.*\) (.*/\1/')
    REMOVED=$(grep "^\[$DATE" "$PACMAN_LOG" | grep "\[ALPM\] removed" | sed 's/.*removed \(.*\) (.*/\1/')
    UPGRADED=$(grep "^\[$DATE" "$PACMAN_LOG" | grep "\[ALPM\] upgraded" | sed 's/.*upgraded \(.*\) (.*/\1/')

    if [[ -n "$INSTALLED" ]]; then
        echo "### Установлено"
        echo "$INSTALLED" | while read -r p; do item "✅ $p"; done
    fi
    if [[ -n "$UPGRADED" ]]; then
        echo "### Обновлено"
        echo "$UPGRADED" | while read -r p; do item "🔄 $p"; done
    fi
    if [[ -n "$REMOVED" ]]; then
        echo "### Удалено"
        echo "$REMOVED" | while read -r p; do item "❌ $p"; done
    fi
    if [[ -z "$INSTALLED$REMOVED$UPGRADED" ]]; then
        item "Никаких изменений пакетов"
    fi
else
    item "pacman.log не найден"
fi

# ─── ZSH ИСТОРИЯ ──────────────────────────────────────────────────────────────
section "⌨️ Активность в терминале"

# zsh extended history формат: ': timestamp:elapsed;command'
# Берём команды за сегодня по timestamp
TODAY_TS=$(date -d "$DATE 00:00:00" +%s)
TOMORROW_TS=$(date -d "$DATE 23:59:59" +%s)

# Парсим extended history
CMDS=$(grep -oP '(?<=;).*' "$HISTFILE_ZSH" 2>/dev/null | grep -v '^$')
# Если нет timestamp — берём просто последние 200 команд за неимением лучшего
if ! grep -q '^: [0-9]' "$HISTFILE_ZSH" 2>/dev/null; then
    CMDS=$(tail -200 "$HISTFILE_ZSH" | grep -v '^$')
fi

if [[ -n "$CMDS" ]]; then
    echo "### Топ команд"
    echo "$CMDS" | awk '{print $1}' | sort | uniq -c | sort -rn | head -15 | \
        while read -r count cmd; do
            item "\`$cmd\` — $count раз"
        done

    echo ""
    echo "### Редактировал файлы"
    echo "$CMDS" | grep -E '^(vim|nvim|nano|code|hx|micro)\s' | \
        sed 's/^[^ ]* //' | sort -u | \
        while read -r f; do item "\`$f\`"; done || item "Ничего не редактировал"

    echo ""
    echo "### Запускал скрипты/программы"
    echo "$CMDS" | grep -E '^(python|python3|node|cargo|make|gcc|g\+\+|go|bash|sh)\s' | \
        head -20 | while read -r cmd; do item "\`$cmd\`"; done || item "—"

    echo ""
    echo "### git активность"
    echo "$CMDS" | grep '^git ' | sort | uniq -c | sort -rn | head -10 | \
        while read -r count cmd; do item "\`$cmd\` — $count раз"; done || item "git не использовался"
else
    item "История zsh не найдена или пуста"
fi

# ─── ФАЙЛЫ ────────────────────────────────────────────────────────────────────
section "📁 Изменённые файлы"

MODIFIED=$(find "$HOME" \
    -not -path "$HOME/.cache/*" \
    -not -path "$HOME/.local/share/Steam/*" \
    -not -path "$HOME/.mozilla/*" \
    -not -path "$HOME/.config/chromium/*" \
    -not -path "*/.git/*" \
    -newer "$HOME/.zsh_history" \
    -type f \
    -newer /tmp/daily_report_mark 2>/dev/null | head -30)

if [[ -n "$MODIFIED" ]]; then
    echo "$MODIFIED" | while read -r f; do
        item "\`${f/$HOME\//~/}\`"
    done
else
    item "Нет данных (запусти скрипт повторно для следующего дня)"
fi

# ─── СИСТЕМНАЯ СТАТИСТИКА ─────────────────────────────────────────────────────
section "💻 Система"

UPTIME=$(uptime -p)
item "Аптайм: $UPTIME"

# Сколько памяти использовалось
MEM=$(free -h | awk '/^Mem:/ {print "Использовано: "$3" из "$2}')
item "RAM: $MEM"

# Дисковое пространство
DISK=$(df -h "$HOME" | awk 'NR==2 {print "Использовано "$3" из "$2" ("$5")"}')
item "Диск: $DISK"

# ─── КОНЕЦ ────────────────────────────────────────────────────────────────────
section "📝 Заметки"
echo ""
echo "<!-- Сюда можно дописать вручную -->"
echo ""

} > "$OUT"

# Метка времени для следующего запуска
touch /tmp/daily_report_mark

echo "✅ Отчёт сохранён: $OUT"
