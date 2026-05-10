# ============================================
# FICHIER : screens/profile_screen.py
# Écran profil utilisateur
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from database import get_solde


class ProfileScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Informations de l'utilisateur connecté
        self.user_id = None
        self.username = ""
        self.email = ""

    def afficher_profil(self, user_id, username, email, solde):
        # On sauvegarde les infos
        self.user_id = user_id
        self.username = username
        self.email = email

        # On met à jour l'affichage
        # Les initiales servent de "photo de profil"
        # On prend la première lettre du nom
        initiale = username[0].upper() if username else "?"
        self.ids.label_initiale.text = initiale
        self.ids.label_username.text = username
        self.ids.label_email.text = email
        self.ids.label_solde.text = f"{solde:.2f} FCFA"

    def se_deconnecter(self):
        # On confirme la déconnexion avec un popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.button import Button

        # On crée un popup de confirmation
        box = BoxLayout(
            orientation="vertical",
            spacing=10,
            padding=10
        )

        label = Label(
            text="Tu veux vraiment te déconnecter ?",
            font_size=16
        )

        # Boutons Oui / Non
        btns = BoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=0.4
        )

        btn_oui = Button(
            text="Oui",
            background_color=[0.8, 0.2, 0.1, 1]
        )
        btn_non = Button(
            text="Non",
            background_color=[0.2, 0.2, 0.2, 1]
        )

        btns.add_widget(btn_oui)
        btns.add_widget(btn_non)
        box.add_widget(label)
        box.add_widget(btns)

        popup = Popup(
            title="Déconnexion",
            content=box,
            size_hint=(0.75, 0.35)
        )

        # Si oui → on déconnecte
        btn_oui.bind(on_press=lambda x: self._confirmer_deconnexion(popup))
        # Si non → on ferme le popup
        btn_non.bind(on_press=popup.dismiss)

        popup.open()

    def _confirmer_deconnexion(self, popup):
        popup.dismiss()
        # On remet tout à zéro
        self.user_id = None
        self.username = ""
        self.email = ""
        # On retourne à l'écran de connexion
        self.manager.current = "login"
    
    def aller_accueil(self):
        self.manager.current = "home"

    def aller_historique(self):
        self.manager.current = "history"
        history = self.manager.get_screen("history")
        history.afficher_historique(self.user_id)

    def aller_retrait(self):
        self.manager.current = "withdraw"
        withdraw = self.manager.get_screen("withdraw")
        withdraw.afficher_retrait(self.user_id, get_solde(self.user_id))