import secrets
import string
import hashlib
import os
import json
import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import base64

# Hache un mot de passe avec SHA-256 et retourne le resultat en hexadécimal
def hachage(mot_de_passe):
    hash_obj = hashlib.new("sha256", mot_de_passe.encode("utf-8"))
    resultat_hash = hash_obj.hexdigest()
    return resultat_hash

# Demande un mot de passe à l'utilisateur et rejette les champs vides
def gerer_erreur_input():
    mot_de_passe = ""
    while mot_de_passe == "":
        mot_de_passe = getpass.getpass("Mot de passe: ")
        if mot_de_passe == "":
            print("ERREUR: Le champ est vide")
    return mot_de_passe

# Demande un service à l'utilisateur et rejette les champs vides
def gerer_erreur_service(message):
    valeur = ""
    while valeur == "":
        valeur = input(message).lower()
        if valeur == "":
            print("ERREUR: Le champ est vide")
    return valeur

# Génère un mot de passe aléatoire securisé avec secrets
def generer_mot_de_passe(longueur_mot_de_passe):
    caracteres = string.ascii_uppercase + string.ascii_lowercase + string.digits + string.punctuation
    mot_de_passe = ""
    for i in range(longueur_mot_de_passe):
        mot_de_passe += secrets.choice(caracteres)
    return mot_de_passe

# Chiffre un mot de passe avec Fernet et le sauvegarde dans password.json
def sauvegarder_mot_de_passe(service,mot_de_passe,cle_fernet):
    if os.path.exists("password.json"):
        with open("password.json", "r") as file:
            data = json.load(file)
    else:
        data = {}
    fernet = Fernet(cle_fernet)
    mot_de_passe_chiffre = fernet.encrypt(mot_de_passe.encode("utf-8")).decode()
    data[service] = mot_de_passe_chiffre
    with open("password.json", "w") as file:
        json.dump(data, file, indent=4)

# Dérive une clé Fernet depuis le mot de passe maître et le sel
def deriver_cle(mot_de_passe, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(mot_de_passe.encode()))

sel = None

# Vérifie si c'est la première utilisation - Crée le mot de passe maître si nécessaire
if not os.path.exists("master.txt"):
    print("\nChoisissez un mot de passe fort pour protéger votre gestionnaire.")
    mot_de_passe_maitre = gerer_erreur_input()
    print("Mot de passe bien créé")
    hash_maitre = hachage(mot_de_passe_maitre)
    with open("master.txt", "w") as file:
        file.write(hash_maitre)
    sel = os.urandom(16)
    with open("sel.bin", "wb") as file:
        file.write(sel)
else:
    with open("sel.bin", "rb") as file:
        sel = file.read()

# Boucle d'authentification - Bloque l'accès jusqu'au bon mot de passe
while True:
    print("\nEntrez votre mot de passe maître pour accéder à votre gestionnaire.")
    demander_mot_de_passe = getpass.getpass("Mot de passe: ")
    hash_a_verifier = hachage(demander_mot_de_passe)
    with open("master.txt", "r") as file:
        contenu = file.read()
    if hash_a_verifier != contenu:
        print("Le mot de passe est incorrect")
    else:
        cle = deriver_cle(demander_mot_de_passe, sel)
        break

# Menu principal - Tourne en boucle jusqu'à ce que l'utilisateur quitte
while True:
    print("__WELCOME TO THE PASSWORD BOOK__\n")
    print("1 - Générer mot de passe")
    print("2 - Afficher mot de passe")
    print("3 - Modifier mot de passe maître")
    print("4 - Supprimer mot de passe")
    print("5 - Quitter\n")
    choix = ""
    while choix not in ["1", "2", "3", "4", "5"]:
        choix = input("Votre choix: ")
        if choix not in ["1", "2", "3", "4", "5"]:
            print("ERREUR: choix invalide")
    if choix == "1":
        demander_service = gerer_erreur_service("Entrez le nom du service(ex: Gmail, Facebook) ? ")
        password = generer_mot_de_passe(20)
        sauvegarder_mot_de_passe(demander_service, password,cle)
        print(demander_service,":",password)
    elif choix == "2":
        if not os.path.exists("password.json"):
            print("Aucun mot de passe enregistré.")
        else:
            print("1 - Afficher tous les mots de passe")
            print("2 - Chercher un service spécifique")
            reponse = ""
            while reponse not in ["1", "2"]:
                reponse = input("Votre choix: ")
                if reponse not in ["1", "2"]:
                    print("ERREUR: choix invalide")
            if reponse == "1":
                with open("password.json", "r") as file:
                    donnees = json.load(file)
                f = Fernet(cle)
                for service , mot_de_passe_chiffre in donnees.items():
                    mot_de_passe_dechiffre = f.decrypt(mot_de_passe_chiffre.encode()).decode()
                    print(service,":",mot_de_passe_dechiffre)
            elif reponse == "2":
                service_specifique = gerer_erreur_service("Le nom du service: ").lower()
                trouve = False
                with open("password.json", "r") as file:
                    donnees = json.load(file)
                f = Fernet(cle)
                for service, mot_de_passe_chiffre in donnees.items():
                    if service == service_specifique:
                        trouve = True
                        mot_de_passe_dechiffre = f.decrypt(mot_de_passe_chiffre.encode()).decode()
                        print(service,":",mot_de_passe_dechiffre)
                if not trouve:
                    print("ERREUR: service invalide")
    elif choix == "3":
        print("Entrez d'abord votre mot de passe actuel.")
        ancien = gerer_erreur_input()
        with open("master.txt", "r") as file:
            contenu = file.read()
        if hachage(ancien) != contenu:
            print("Mot de passe incorrect.")
            continue
        print("\nChoisissez un mot de passe fort pour protéger votre gestionnaire.")
        modifier_mot_de_passe_maitre = gerer_erreur_input()
        cle = deriver_cle(modifier_mot_de_passe_maitre, sel)
        print("Mot de passe modifié avec succès")
        hash_modifier = hachage(modifier_mot_de_passe_maitre)
        with open("master.txt", "w") as file:
            file.write(hash_modifier)
    elif choix == "4":
        if not os.path.exists("password.json"):
            print("Aucun mot de passe enregistré.")
        else:
            supprimer_service = gerer_erreur_service("Entrez le nom du service à supprimer(ex: Gmail, Facebook) ? ")
            with open("password.json", "r") as file:
                donnees = json.load(file)
            if supprimer_service in donnees:
                confirmation = gerer_erreur_service(f"Confirmer la suppression de '{supprimer_service}' ? (Y/N): ").lower()
                if confirmation.lower() != "y":
                    print("Suppression annulée.")
                else:
                    del donnees[supprimer_service]
                    with open("password.json", "w") as file:
                        json.dump(donnees, file, indent=4)
                    print("Service supprimé avec succès")
            else:
                print("Service introuvable")
    elif choix == "5":
        break
    print("\n" + "=" * 40)