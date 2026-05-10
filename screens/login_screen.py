# ============================================
# FICHIER : screens/login_screen.py
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label

# On utilise api.py au lieu de database.py
from api import connecter_utilisateur


class LoginScreen(Screen):

    def se_connecter(self):
        email = self.ids.email_input.text.strip()
        password = self.ids.password_input.text.strip()

        if email == "" or password == "":
            Popup(
                title="Erreur",
                content=Label(text="Remplis tous les champs !"),
                size_hint=(0.75, 0.3)
            ).open()
            return

        # On vérifie en ligne sur Supabase
        utilisateur = connecter_utilisateur(email, password)

        if utilisateur:
            self.ids.email_input.text = ""
            self.ids.password_input.text = ""
            self.manager.current = "home"
            home = self.manager.get_screen("home")
            home.afficher_infos(
                utilisateur["id"],
                utilisateur["username"],
                utilisateur["email"],
                utilisateur["solde"]
            )
        else:
            Popup(
                title="Erreur",
                content=Label(text="Email ou mot de passe incorrect !"),
                size_hint=(0.75, 0.3)
            ).open()

    def sinscrire(self):
        self.manager.current = "register"