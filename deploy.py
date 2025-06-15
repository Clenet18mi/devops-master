#!/usr/bin/env python3
"""
Script de déploiement automatique sur serveur Linux
"""
import argparse
import subprocess
import sys
import os
from pathlib import Path
from datetime import datetime
import yaml

def deploy(server, app_path, local_path='.', config_file=None):
    """Déploie l'application sur le serveur distant"""
    print(f"🚀 Déploiement de {local_path} vers {server}:{app_path}")
    
    # Load config if provided
    config = {}
    if config_file and os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f) or {}
    
    # Exclude patterns
    excludes = config.get('excludes', ['.git', '__pycache__', '*.pyc', 'node_modules', '.env'])
    exclude_args = []
    for pattern in excludes:
        exclude_args.extend(['--exclude', pattern])
    
    # Synchronisation des fichiers
    rsync_cmd = [
        'rsync',
        '-avz',
        '--delete',
    ] + exclude_args + [
        f'{local_path}/',
        f'{server}:{app_path}/'
    ]
    
    try:
        result = subprocess.run(rsync_cmd, check=True, capture_output=True, text=True)
        print("✅ Fichiers synchronisés avec succès")
        
        # Run pre-deploy commands if any
        pre_deploy = config.get('pre_deploy', [])
        for cmd in pre_deploy:
            print(f"🔧 Exécution: {cmd}")
            subprocess.run(['ssh', server, cmd], check=True)
        
        # Restart service
        service_name = config.get('service_name') or Path(app_path).name
        restart_cmd = [
            'ssh',
            server,
            f'sudo systemctl restart {service_name}'
        ]
        subprocess.run(restart_cmd, check=True)
        print("✅ Service redémarré")
        
        # Run post-deploy commands if any
        post_deploy = config.get('post_deploy', [])
        for cmd in post_deploy:
            print(f"🔧 Exécution: {cmd}")
            subprocess.run(['ssh', server, cmd], check=True)
        
        print(f"✅ Déploiement terminé avec succès à {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors du déploiement: {e}")
        if e.stderr:
            print(f"   Détails: {e.stderr}")
        sys.exit(1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Déploiement automatique')
    parser.add_argument('--server', required=True, help='Serveur (user@host)')
    parser.add_argument('--app', required=True, help='Chemin de l\'application sur le serveur')
    parser.add_argument('--local', default='.', help='Chemin local')
    parser.add_argument('--config', help='Fichier de configuration YAML')
    
    args = parser.parse_args()
    deploy(args.server, args.app, args.local, args.config)
