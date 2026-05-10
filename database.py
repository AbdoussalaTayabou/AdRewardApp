# ============================================
# FICHIER : database.py
# Ce fichier gère toute la base de données
# de notre application
# ============================================

# sqlite3 est un module intégré à Python
# Il permet de créer et manipuler des bases
# de données sans rien installer
import sqlite3

# hashlib permet de chiffrer le mot de passe
# On ne stocke JAMAIS un mot de passe en clair
# dans une base de données !
import hashlib


# Cette fonction crée la base de données
# et la table utilisateurs si elle n'existe pas encore
def initialiser_base():

    # sqlite3.connect() crée le fichier "adreward.db"
    # si il n'existe pas, ou l'ouvre s'il existe déjà
    # "conn" est la connexion à la base de données
    conn = sqlite3.connect("adreward.db")

    # "cursor" est l'outil qui exécute
    # les commandes SQL dans la base de données
    cursor = conn.cursor()

    # On exécute une commande SQL pour créer la table
    # "IF NOT EXISTS" évite une erreur si la table
    # existe déjà
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            solde REAL DEFAULT 0.0
        )
    """)

    # On crée aussi la table historique
    creer_table_historique(cursor)
    
    # INTEGER PRIMARY KEY AUTOINCREMENT → numéro unique auto
    # TEXT NOT NULL → texte obligatoire
    # UNIQUE → deux utilisateurs ne peuvent pas avoir
    #           le même email
    # REAL DEFAULT 0.0 → nombre décimal, 0 par défaut

    # On sauvegarde les changements dans le fichier
    conn.commit()

    # On ferme la connexion proprement
    conn.close()


# Cette fonction chiffre un mot de passe
# Elle retourne une version chiffrée du mot de passe
def chiffrer_password(password):

    # sha256 est un algorithme de chiffrement
    # Il transforme n'importe quel texte en une
    # suite de caractères impossible à déchiffrer
    # encode() convertit le texte en bytes (obligatoire)
    # hexdigest() retourne le résultat en texte lisible
    return hashlib.sha256(password.encode()).hexdigest()


# Cette fonction crée un nouvel utilisateur
# Elle retourne True si succès, False si échec
def creer_utilisateur(username, email, password):

    try:
        conn = sqlite3.connect("adreward.db")
        cursor = conn.cursor()

        # On chiffre le mot de passe avant de le stocker
        password_chiffre = chiffrer_password(password)

        # On insère le nouvel utilisateur dans la table
        # "?" sont des paramètres sécurisés
        # Ils évitent les attaques SQL injection
        cursor.execute("""
            INSERT INTO utilisateurs (username, email, password)
            VALUES (?, ?, ?)
        """, (username, email, password_chiffre))

        conn.commit()
        conn.close()

        # Tout s'est bien passé
        return True

    except sqlite3.IntegrityError:
        # Cette erreur survient si l'email existe déjà
        # grâce à la contrainte UNIQUE qu'on a définie
        return False


# Cette fonction vérifie les identifiants
# Elle retourne l'utilisateur si trouvé, None sinon
def connecter_utilisateur(email, password):

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    # On chiffre le mot de passe saisi
    # pour le comparer à celui stocké
    password_chiffre = chiffrer_password(password)

    # On cherche un utilisateur avec cet email
    # et ce mot de passe chiffré
    cursor.execute("""
        SELECT id, username, email, solde
        FROM utilisateurs
        WHERE email = ? AND password = ?
    """, (email, password_chiffre))

    # fetchone() récupère le premier résultat trouvé
    # Retourne None si aucun résultat
    utilisateur = cursor.fetchone()

    conn.close()

    return utilisateur

# Cette fonction met à jour le solde d'un utilisateur
# Elle ajoute le montant gagné au solde existant
def crediter_solde(user_id, montant):

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    # On ajoute le montant au solde actuel
    # "solde = solde + ?" est une opération SQL
    # qui additionne directement dans la base
    cursor.execute("""
        UPDATE utilisateurs
        SET solde = solde + ?
        WHERE id = ?
    """, (montant, user_id))

    conn.commit()
    conn.close()


# Cette fonction récupère le solde actuel
# d'un utilisateur depuis la base de données
def get_solde(user_id):

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT solde FROM utilisateurs
        WHERE id = ?
    """, (user_id,))
    # Note : (user_id,) avec une virgule est obligatoire
    # pour créer un tuple avec un seul élément en Python

    resultat = cursor.fetchone()
    conn.close()

    # On retourne le solde ou 0 si non trouvé
    return resultat[0] if resultat else 0.0

# Cette fonction crée la table historique
# Elle est appelée dans initialiser_base()
def creer_table_historique(cursor):

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historique (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            montant REAL NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES utilisateurs(id)
        )
    """)
    # FOREIGN KEY lie chaque entrée historique
    # à un utilisateur existant dans la table utilisateurs
    # date TEXT stocke la date sous forme de texte


# Cette fonction enregistre un gain dans l'historique
def ajouter_historique(user_id, montant):

    # datetime permet de récupérer la date
    # et l'heure actuelles
    from datetime import datetime

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    # On récupère la date et heure actuelles
    # strftime formate la date en texte lisible
    # "%d/%m/%Y %H:%M" → "02/05/2026 14:30"
    date = datetime.now().strftime("%d/%m/%Y %H:%M")

    cursor.execute("""
        INSERT INTO historique (user_id, montant, date)
        VALUES (?, ?, ?)
    """, (user_id, montant, date))

    conn.commit()
    conn.close()


# Cette fonction récupère tout l'historique
# d'un utilisateur
def get_historique(user_id):

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT montant, date FROM historique
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))
    # ORDER BY id DESC → les plus récents en premier

    resultats = cursor.fetchall()
    conn.close()

    return resultats

# Cette fonction récupère les stats du jour
# pour un utilisateur donné
def get_stats_jour(user_id):

    from datetime import datetime

    conn = sqlite3.connect("adreward.db")
    cursor = conn.cursor()

    # On récupère la date d'aujourd'hui
    aujourd_hui = datetime.now().strftime("%d/%m/%Y")

    # On compte les pubs vues aujourd'hui
    # et on calcule le gain du jour
    cursor.execute("""
        SELECT COUNT(*), SUM(montant)
        FROM historique
        WHERE user_id = ?
        AND date LIKE ?
    """, (user_id, f"{aujourd_hui}%"))
    # LIKE avec % cherche toutes les entrées
    # qui commencent par la date d'aujourd'hui

    resultat = cursor.fetchone()
    conn.close()

    # On retourne le nombre de pubs et le gain
    # Si aucun résultat, on retourne 0
    nb_pubs = resultat[0] if resultat[0] else 0
    gain_jour = resultat[1] if resultat[1] else 0.0

    return nb_pubs, gain_jour