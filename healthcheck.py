#!/usr/bin/env python3
"""
Vérification de santé des services
"""
import argparse
import subprocess
import sys
import requests
from datetime import datetime
import json

def check_service(service_name):
    """Vérifie l'état d'un service systemd"""
    try:
        result = subprocess.run(
            ['systemctl', 'is-active', service_name],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.stdout.strip() == 'active'
    except subprocess.TimeoutExpired:
        print(f"⚠️  Timeout lors de la vérification du service {service_name}")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def check_http_endpoint(url, expected_status=200, timeout=5):
    """Vérifie la disponibilité d'un endpoint HTTP"""
    try:
        response = requests.get(url, timeout=timeout)
        return response.status_code == expected_status
    except requests.exceptions.Timeout:
        print(f"⚠️  Timeout lors de la vérification de {url}")
        return False
    except Exception as e:
        print(f"❌ Erreur HTTP: {e}")
        return False

def check_port(host, port, timeout=5):
    """Vérifie si un port est ouvert"""
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Healthcheck des services')
    parser.add_argument('--service', help='Nom du service systemd')
    parser.add_argument('--url', help='URL à vérifier')
    parser.add_argument('--port', type=int, help='Port à vérifier')
    parser.add_argument('--host', default='localhost', help='Host pour vérification de port')
    parser.add_argument('--json', action='store_true', help='Output en JSON')
    
    args = parser.parse_args()
    
    results = {}
    all_healthy = True
    
    if args.service:
        status = check_service(args.service)
        results['service'] = {
            'name': args.service,
            'status': 'healthy' if status else 'unhealthy',
            'active': status
        }
        if not status:
            all_healthy = False
        if not args.json:
            if status:
                print(f"✅ Service {args.service} est actif")
            else:
                print(f"❌ Service {args.service} n'est pas actif")
    
    if args.url:
        status = check_http_endpoint(args.url)
        results['http'] = {
            'url': args.url,
            'status': 'healthy' if status else 'unhealthy',
            'reachable': status
        }
        if not status:
            all_healthy = False
        if not args.json:
            if status:
                print(f"✅ Endpoint {args.url} répond correctement")
            else:
                print(f"❌ Endpoint {args.url} ne répond pas")
    
    if args.port:
        status = check_port(args.host, args.port)
        results['port'] = {
            'host': args.host,
            'port': args.port,
            'status': 'healthy' if status else 'unhealthy',
            'open': status
        }
        if not status:
            all_healthy = False
        if not args.json:
            if status:
                print(f"✅ Port {args.port} sur {args.host} est ouvert")
            else:
                print(f"❌ Port {args.port} sur {args.host} n'est pas ouvert")
    
    if args.json:
        results['overall'] = 'healthy' if all_healthy else 'unhealthy'
        results['timestamp'] = datetime.now().isoformat()
        print(json.dumps(results, indent=2))
    
    if not args.service and not args.url and not args.port:
        print("❌ Spécifiez --service, --url ou --port")
        sys.exit(1)
    
    sys.exit(0 if all_healthy else 1)

if __name__ == '__main__':
    main()
