# Déploiement d'une Application Conteneurisée en Production (VPS, Docker, Nginx, HTTPS)

Ce projet présente l'architecture et la mise en production complète d'une application web conteneurisée sur un serveur VPS Ubuntu, exposée via un Reverse Proxy Nginx sécurisé en HTTPS avec Let's Encrypt.

---

## 🏗️ Architecture & Flux Réseau

```text
[Visiteur / Navigateur]
         │
         ▼  HTTPS (Port 443)
[DNS - Zone A (projet1.harakatops.online)]
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│  VPS Ubuntu LTS                                          │
│                                                          │
│  [Pare-feu UFW] ──► Autorise : 22 (SSH), 80, 443         │
│                 ──► Bloque   : 8000 (Accès direct)       │
│         │                                                │
│         ▼                                                │
│  [Nginx Reverse Proxy + SSL Let's Encrypt]               │
│     • Redirection automatique HTTP (80) -> HTTPS (443)   │
│     • Proxy vers http://127.0.0.1:8000                   │
│         │                                                │
│         ▼                                                │
│  [Docker Compose - Conteneur Application]                │
│     • Écoute en local sur 127.0.0.1:8000                 │
│     • Endpoint de santé : /health -> HTTP 200 "OK"       │
└──────────────────────────────────────────────────────────┘
```

---

## 📁 Structure du Projet

```text
projet1/
├── app/
│   ├── app.py              # Serveur HTTP Python (/health)
│   └── Dockerfile          # Image Docker de l'application
├── nginx/
│   └── app.conf            # Configuration Reverse Proxy & SSL Nginx
├── docs/
│   └── images/             # Captures d'écran des tests et diagnostics
├── compose.yaml            # Orchestration Docker Compose
└── README.md               # Documentation technique
```

---

## 🚀 Installation et Déploiement

### 1. Prérequis serveur

- Un VPS Ubuntu Server LTS sécurisé (utilisateur `devops` avec privilèges `sudo`, authentification par clé SSH, pare-feu UFW actif sur les ports `22`, `80` et `443`).
- Docker et le plugin Docker Compose installés.
- Un enregistrement DNS de type **A** pointant le sous-domaine vers l'adresse IP publique du VPS.

### 2. Cloner et démarrer l'application

```bash
git clone <URL_DU_DEPOT> projet1
cd projet1
sudo docker compose up -d --build
```

### 3. Configurer Nginx (Reverse Proxy)

```bash
sudo apt update && sudo apt install -y nginx
sudo cp nginx/app.conf /etc/nginx/sites-available/app
sudo ln -s /etc/nginx/sites-available/app /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### 4. Activer HTTPS avec Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d projet1.harakatops.online --redirect
sudo certbot renew --dry-run
```

---

## 🛠️ Commandes de Diagnostic

| Objectif                            | Commande                               |
| :---------------------------------- | :------------------------------------- |
| Vérifier l'état des conteneurs      | `sudo docker compose ps`               |
| Consulter les logs de l'application | `sudo docker compose logs -f`          |
| Tester l'application en local (VPS) | `curl -i http://127.0.0.1:8000/health` |
| Tester l'accès public HTTPS         | `curl -I https://harakatops.online`    |
| Vérifier la syntaxe Nginx           | `sudo nginx -t`                        |
| Vérifier les règles du pare-feu     | `sudo ufw status verbose`              |
| Vérifier la propagation DNS         | `dig +short projet1.harakatops.online` |

---

## 🧪 Tests de Résilience et Gestion des Pannes

### 1. Redémarrage complet du serveur (`sudo reboot`)

- **Scénario :** Redémarrage à froid du VPS.
- **Comportement :** Grâce à la directive `restart: unless-stopped` dans `compose.yaml` et aux services systemd (`docker`, `nginx`), l'application redémarre automatiquement sans intervention humaine.

### 2. Arrêt du conteneur applicatif (`Erreur 502 Bad Gateway`)

- **Scénario :** Exécution de `sudo docker compose stop` alors que Nginx reste actif.
- **Diagnostic :** Nginx ne parvient plus à joindre `127.0.0.1:8000` et renvoie une erreur `502 Bad Gateway`. Consultation des logs via `sudo docker compose logs`.
- **Résolution :** Redémarrage du conteneur avec `sudo docker compose start`.
- **Preuve visuelle :** _(Ajouter `![Erreur 502](docs/images/502-error.png)`)_

### 3. Erreur de syntaxe dans Nginx

- **Scénario :** Suppression volontaire d'un point-virgule (`;`) dans `/etc/nginx/sites-available/app`.
- **Diagnostic :** La commande `sudo nginx -t` détecte immédiatement l'erreur et indique le numéro de ligne fautive, bloquant tout rechargement risqué en production.
- **Résolution :** Correction du `;` et application via `sudo systemctl reload nginx`.

### 4. Isolation du port applicatif (`8000`)

- **Scénario :** Tentative d'accès direct à `http://<IP_DU_VPS>:8000` depuis un poste externe.
- **Résolution :** Connexion refusée / expirée. Le conteneur est lié uniquement à `127.0.0.1:8000` et protégé par UFW, forçant tout trafic externe à passer par Nginx en HTTPS.
