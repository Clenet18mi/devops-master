#!/bin/bash
# Script de monitoring des services avec alertes

SERVICES=("nginx" "mysql" "postgresql" "redis")
ALERT_EMAIL="${ALERT_EMAIL:-admin@example.com}"

echo "🔍 Monitoring des services..."
echo "=============================="

FAILED_SERVICES=()

for service in "${SERVICES[@]}"; do
    if systemctl is-active --quiet "$service"; then
        echo "✅ $service: ACTIF"
    else
        echo "❌ $service: INACTIF"
        FAILED_SERVICES+=("$service")
    fi
done

if [ ${#FAILED_SERVICES[@]} -gt 0 ]; then
    echo ""
    echo "⚠️  Services en échec: ${FAILED_SERVICES[*]}"
    
    # Envoyer une alerte par email si mail est configuré
    if command -v mail &> /dev/null; then
        echo "Services en échec: ${FAILED_SERVICES[*]}" | mail -s "Alerte Services" "$ALERT_EMAIL"
    fi
    
    exit 1
else
    echo ""
    echo "✅ Tous les services sont actifs"
    exit 0
fi
