# DevOps-Master

Collection de scripts d'automatisation pour le déploiement et la maintenance de serveurs Linux.

## 🚀 Features

- ✅ Déploiement automatique sur serveur Linux via SSH
- ✅ Vérification de santé des services (Healthchecks)
- ✅ Nettoyage des vieux logs avec rotation
- ✅ Monitoring des services avec alertes
- ✅ Backup automatique avec compression
- ✅ Notifications par email
- ✅ Configuration YAML
- ✅ Logs détaillés avec rotation

## 📋 Prérequis

- Python 3.10+
- Bash
- Linux/Unix system
- SSH access
- Systemd (pour les services)

## 🔧 Installation

```bash
pip install -r requirements.txt
chmod +x scripts/*.sh
```

## 🏃 Utilisation

```bash
python deploy.py --server user@host --app myapp --path /var/www
python healthcheck.py --service nginx --url http://localhost
bash scripts/cleanup_logs.sh /var/log 30
bash scripts/backup.sh /backup /var/www
```

## 📦 Technologies

- Python 3.10+
- Bash
- SSH/SCP
- Systemd
- Cron
- YAML
