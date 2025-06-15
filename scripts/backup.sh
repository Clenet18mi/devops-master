#!/bin/bash
# Script de backup automatique avec compression et vérification

BACKUP_DIR="${1:-/backup}"
SOURCE_DIR="${2:-/var/www}"
RETENTION_DAYS="${3:-7}"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="backup_${DATE}.tar.gz"

echo "💾 Création du backup de $SOURCE_DIR"
echo "   Destination: $BACKUP_DIR"

# Créer le répertoire de backup s'il n'existe pas
mkdir -p "$BACKUP_DIR"

# Vérifier l'espace disque disponible
AVAILABLE_SPACE=$(df "$BACKUP_DIR" | tail -1 | awk '{print $4}')
SOURCE_SIZE=$(du -sm "$SOURCE_DIR" | cut -f1)

if [ "$AVAILABLE_SPACE" -lt "$((SOURCE_SIZE * 2))" ]; then
    echo "⚠️  Attention: Espace disque limité"
fi

# Créer le backup avec compression
echo "📦 Compression en cours..."
tar -czf "$BACKUP_DIR/$BACKUP_NAME" \
    --exclude='node_modules' \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.log' \
    "$SOURCE_DIR"

if [ $? -eq 0 ]; then
    BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_NAME" | cut -f1)
    echo "✅ Backup créé: $BACKUP_NAME ($BACKUP_SIZE)"
    
    # Vérification de l'intégrité
    echo "🔍 Vérification de l'intégrité..."
    if tar -tzf "$BACKUP_DIR/$BACKUP_NAME" >/dev/null 2>&1; then
        echo "✅ Backup vérifié avec succès"
    else
        echo "❌ Erreur: Backup corrompu!"
        rm -f "$BACKUP_DIR/$BACKUP_NAME"
        exit 1
    fi
    
    # Supprime les backups plus anciens que X jours
    echo "🗑️  Suppression des anciens backups (> $RETENTION_DAYS jours)..."
    find "$BACKUP_DIR" -name "backup_*.tar.gz" -mtime +$RETENTION_DAYS -delete
    
    echo "✅ Backup terminé avec succès"
else
    echo "❌ Erreur lors de la création du backup"
    exit 1
fi
