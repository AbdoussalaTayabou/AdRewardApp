# ============================================
# FICHIER : api.py
# Toutes les fonctions de communication
# avec Supabase (remplace database.py)
# ============================================

import hashlib
from datetime import datetime
from supabase_config import get_supabase


def chiffrer_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ============================================
# AUTHENTIFICATION
# ============================================

def creer_utilisateur(username, email, password):
    try:
        supabase = get_supabase()
        password_chiffre = chiffrer_password(password)
        result = supabase.table("utilisateurs").insert({
            "username": username,
            "email": email,
            "password": password_chiffre,
            "solde": 0.0
        }).execute()
        return True
    except Exception as e:
        print(f"Erreur création utilisateur: {e}")
        return False


def connecter_utilisateur(email, password):
    try:
        supabase = get_supabase()
        password_chiffre = chiffrer_password(password)
        result = supabase.table("utilisateurs")\
            .select("id, username, email, solde")\
            .eq("email", email)\
            .eq("password", password_chiffre)\
            .execute()

        if result.data and len(result.data) > 0:
            return result.data[0]
        return None
    except Exception as e:
        print(f"Erreur connexion: {e}")
        return None


# ============================================
# SOLDE
# ============================================

def get_solde(user_id):
    try:
        supabase = get_supabase()
        result = supabase.table("utilisateurs")\
            .select("solde")\
            .eq("id", user_id)\
            .execute()
        if result.data:
            return result.data[0]["solde"]
        return 0.0
    except Exception as e:
        print(f"Erreur get_solde: {e}")
        return 0.0


def crediter_solde(user_id, montant):
    try:
        supabase = get_supabase()
        solde_actuel = get_solde(user_id)
        nouveau_solde = solde_actuel + montant
        supabase.table("utilisateurs")\
            .update({"solde": nouveau_solde})\
            .eq("id", user_id)\
            .execute()
        return True
    except Exception as e:
        print(f"Erreur crédit solde: {e}")
        return False


# ============================================
# HISTORIQUE
# ============================================

def ajouter_historique(user_id, montant):
    try:
        supabase = get_supabase()
        date = datetime.now().strftime("%d/%m/%Y %H:%M")
        supabase.table("historique").insert({
            "user_id": user_id,
            "montant": montant,
            "date": date
        }).execute()
        return True
    except Exception as e:
        print(f"Erreur historique: {e}")
        return False


def get_historique(user_id):
    try:
        supabase = get_supabase()
        result = supabase.table("historique")\
            .select("montant, date")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .execute()
        if result.data:
            return [(r["montant"], r["date"]) for r in result.data]
        return []
    except Exception as e:
        print(f"Erreur get_historique: {e}")
        return []


def get_stats_jour(user_id):
    try:
        supabase = get_supabase()
        aujourd_hui = datetime.now().strftime("%d/%m/%Y")
        result = supabase.table("historique")\
            .select("montant")\
            .eq("user_id", user_id)\
            .like("date", f"{aujourd_hui}%")\
            .execute()
        if result.data:
            nb_pubs = len(result.data)
            gain_jour = sum(r["montant"] for r in result.data)
            return nb_pubs, gain_jour
        return 0, 0.0
    except Exception as e:
        print(f"Erreur stats_jour: {e}")
        return 0, 0.0


# ============================================
# RETRAITS
# ============================================

def demander_retrait(user_id, montant, numero, operateur):
    try:
        supabase = get_supabase()
        supabase.table("retraits").insert({
            "user_id": user_id,
            "montant": montant,
            "numero": numero,
            "operateur": operateur,
            "statut": "en_attente"
        }).execute()
        return True
    except Exception as e:
        print(f"Erreur retrait: {e}")
        return False