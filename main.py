import secrets
import string
import hashlib
import os
import json
import getpass
from cryptography.fernet import Fernet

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

# Génére ou charge la clé de chiffrement Fernet depuis cle.key
def generer_cle_chiffrement():
    key = None
    if not os.path.exists("cle.key"):
        key = Fernet.generate_key()
        with open("cle.key", "wb") as file:
            file.write(key)
    else:
        with open("cle.key", "rb") as file:
            key = file.read()
    return key

# Vérifie si c'est la premiére utilisation - Crée le mot de passe maître si nécessaire
if not os.path.exists("master.txt"):
    print("\nChoisissez un mot de passe fort pour protéger votre gestionnaire.")
    mot_de_passe_maitre = gerer_erreur_input()
    print("Mot de passe bien créé")
    hash_maitre = hachage(mot_de_passe_maitre)
    with open("master.txt", "w") as file:
        file.write(hash_maitre)

# Charge ou génére la clé de chiffrement Fernet
cle = generer_cle_chiffrement()

# Boucle d'authentification - Bloque l'accès jusqu'au bon mot de passe
while True:
    print("\nEntrez votre mot de passe maître pour accéder à votre gestionnaire.")
    demander_mot_de_passe = getpass.getpass("Mot de passe: ")
    hash_a_verifier = hachage(demander_mot_de_passe)
    with open("master.txt", "r") as file:
        contenu = file.read()
    if hash_a_verifier != contenu:
        print("Le mot de passe est incorrecte")
    else:
        break

# Menu principal - Tourne en boucle jusqu'à ce que l'utilisateur quitte
while True:
    print("__WELCOME TO THE PASSWORD BOOK__\n")
    print("1 - Générer mot de passe")
    print("2 - Afficher mot de passe")
    print("3 - Modifier mot de passe maitre")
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
            with open("password.json", "r") as file:
                donnees = json.load(file)
            for service , mot_de_passe_chiffre in donnees.items():
                f = Fernet(cle)
                mot_de_passe_dechiffre = f.decrypt(mot_de_passe_chiffre.encode()).decode()
                print(service,":",mot_de_passe_dechiffre)
    elif choix == "3":
        print("\nChoisissez un mot de passe fort pour protéger votre gestionnaire.")
        modifier_mot_de_passe_maitre = gerer_erreur_input()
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
                del donnees[supprimer_service]
                with open("password.json", "w") as file:
                    json.dump(donnees, file, indent=4)
                print("Service supprimé avec succès")
            else:
                print("Service introuvable")
    elif choix == "5":
        break