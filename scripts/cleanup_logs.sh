#!/bin/bash
# Script de nettoyage des vieux logs avec rotation

LOG_DIR="${1:-/var/log}"
DAYS_TO_KEEP="${2:-30}"
COMPRESS_DAYS="${3:-7}"

echo "🧹 Nettoyage des logs dans $LOG_DIR"
echo "   Conservation: $DAYS_TO_KEEP jours"
echo "   Compression après: $COMPRESS_DAYS jours"

# Trouve et supprime les fichiers de log plus anciens que X jours
echo "📦 Suppression des logs anciens (> $DAYS_TO_KEEP jours)..."
find "$LOG_DIR" -type f -name "*.log" -mtime +$DAYS_TO_KEEP -delete 2>/dev/null
find "$LOG_DIR" -type f -name "*.log.*.gz" -mtime +$DAYS_TO_KEEP -delete 2>/dev/null

# Trouve et compresse les logs entre 7 et 30 jours
echo "🗜️  Compression des logs ($COMPRESS_DAYS-$DAYS_TO_KEEP jours)..."
find "$LOG_DIR" -type f -name "*.log" -mtime +$COMPRESS_DAYS -mtime -$DAYS_TO_KEEP ! -name "*.gz" -exec gzip {} \; 2>/dev/null

# Nettoyage des logs système
if [ -d "/var/log/journal" ]; then
    echo "📋 Nettoyage du journal systemd..."
    journalctl --vacuum-time="${DAYS_TO_KEEP}d" >/dev/null 2>&1
fi

echo "✅ Nettoyage terminé"
echo "   Espace libéré: $(du -sh $LOG_DIR | cut -f1)"
