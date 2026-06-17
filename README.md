# 🔐 Password Book — Gestionnaire de mots de passe sécurisé

Un gestionnaire de mots de passe en ligne de commande développé en Python, avec chiffrement Fernet, dérivation de clé PBKDF2 et hachage SHA-256.

---

## ✨ Fonctionnalités

- Génération de mots de passe aléatoires et sécurisés (20 caractères)
- Chiffrement des mots de passe avec Fernet (AES 128 bits)
- Protection par mot de passe maître haché en SHA-256
- Dérivation de clé sécurisée avec PBKDF2HMAC
- Affichage de tous les mots de passe ou recherche par service
- Modification du mot de passe maître avec vérification de l'ancien
- Suppression de mot de passe avec confirmation
- Stockage persistant en JSON

---

## ⚙️ Installation

### Prérequis
- Python 3.8 ou supérieur

### Installer les dépendances
```bash
pip install cryptography
```

---

## 🚀 Utilisation

```bash
python main.py
```

À la première utilisation, le programme te demandera de créer un mot de passe maître.
Ensuite, ce mot de passe sera demandé à chaque lancement pour accéder au gestionnaire.

### Menu principal

```
1 - Générer mot de passe
2 - Afficher mot de passe
3 - Modifier mot de passe maître
4 - Supprimer mot de passe
5 - Quitter
```

---

## 🔒 Sécurité

| Mécanisme | Description |
|-----------|-------------|
| **SHA-256** | Le mot de passe maître est haché avant d'être sauvegardé |
| **PBKDF2HMAC** | La clé de chiffrement est dérivée depuis le mot de passe maître — elle n'est jamais sauvegardée sur le disque |
| **Fernet (AES)** | Chaque mot de passe est chiffré avant d'être stocké dans `password.json` |
| **secrets** | La génération de mots de passe utilise le module `secrets` pour un aléatoire cryptographiquement sûr |

> ⚠️ La clé de chiffrement existe uniquement en mémoire pendant l'exécution. Sans le mot de passe maître, il est impossible de déchiffrer les mots de passe.

---

## 📁 Fichiers générés

| Fichier | Description |
|---------|-------------|
| `master.txt` | Hash SHA-256 du mot de passe maître |
| `sel.bin` | Sel aléatoire utilisé pour la dérivation de clé |
| `password.json` | Mots de passe chiffrés par service |

> ⚠️ Ne jamais partager ces fichiers. Ne pas les supprimer sans sauvegarde.

---

## 🛠️ Technologies utilisées

- Python 3
- `cryptography` — chiffrement Fernet et PBKDF2HMAC
- `hashlib` — hachage SHA-256
- `secrets` — génération sécurisée de mots de passe
- `getpass` — saisie masquée du mot de passe
- `json` — stockage persistant

---

## 👤 Auteur

Développé par **Ibrahima Diallo** — projet personnel dans le cadre de l'apprentissage de la cybersécurité.
