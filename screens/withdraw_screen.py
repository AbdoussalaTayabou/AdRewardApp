# ============================================
# FICHIER : screens/withdraw_screen.py
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from api import get_solde, demander_retrait

RETRAIT_MINIMUM = 500


class WithdrawScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_id = None
        self.solde = 0.0

    def afficher_retrait(self, user_id, solde):
        self.user_id = user_id
        self.solde = solde
        self.ids.label_solde_dispo.text = f"Solde disponible : {solde:.2f} FCFA"

        if solde < RETRAIT_MINIMUM:
            self.ids.btn_retirer.disabled = True
            self.ids.label_info.text = (
                f"Minimum requis : {RETRAIT_MINIMUM} FCFA\n"
                f"Il te manque {RETRAIT_MINIMUM - solde:.2f} FCFA"
            )
            self.ids.label_info.color = [0.8, 0.2, 0.1, 1]
        else:
            self.ids.btn_retirer.disabled = False
            self.ids.label_info.text = "Tu peux effectuer un retrait !"
            self.ids.label_info.color = [0.1, 0.8, 0.3, 1]

    def valider_retrait(self):
        numero = self.ids.input_numero.text.strip()
        operateur = self.ids.input_operateur.text.strip()

        if numero == "" or operateur == "":
            Popup(
                title="Erreur",
                content=Label(text="Remplis tous les champs !"),
                size_hint=(0.75, 0.3)
            ).open()
            return

        if len(numero) < 8:
            Popup(
                title="Erreur",
                content=Label(text="Numéro de téléphone invalide !"),
                size_hint=(0.75, 0.25)
            ).open()
            return

        solde_actuel = get_solde(self.user_id)

        if solde_actuel < RETRAIT_MINIMUM:
            Popup(
                title="Solde insuffisant",
                content=Label(
                    text=f"Solde insuffisant !\nMinimum : {RETRAIT_MINIMUM} FCFA"
                ),
                size_hint=(0.75, 0.3)
            ).open()
            return

        # On enregistre la demande sur Supabase
        succes = demander_retrait(
            self.user_id, solde_actuel,
            numero, operateur
        )

        if succes:
            Popup(
                title="Demande envoyée ! ✅",
                content=Label(
                    text=(
                        f"Demande enregistrée !\n\n"
                        f"Montant : {solde_actuel:.2f} FCFA\n"
                        f"Numéro : {numero}\n"
                        f"Opérateur : {operateur}\n\n"
                        f"Délai : 24-48h"
                    ),
                    halign="center"
                ),
                size_hint=(0.8, 0.5)
            ).open()
        else:
            Popup(
                title="Erreur",
                content=Label(text="Erreur réseau.\nRéessaie plus tard !"),
                size_hint=(0.75, 0.3)
            ).open()

    def aller_historique(self):
        self.manager.current = "history"
        history = self.manager.get_screen("history")
        history.afficher_historique(self.user_id)

    def aller_profil(self):
        home = self.manager.get_screen("home")
        self.manager.current = "profile"
        profile = self.manager.get_screen("profile")
        profile.afficher_profil(
            home.user_id, home.username,
            home.email, home.solde
        )

    def retour(self):
        self.manager.current = "home"