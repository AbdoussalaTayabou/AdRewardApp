# ============================================
# FICHIER : screens/register_screen.py
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.clock import Clock

# On utilise api.py
from api import creer_utilisateur


class RegisterScreen(Screen):

    def sinscrire(self):
        username = self.ids.username_input.text.strip()
        email = self.ids.email_input.text.strip()
        password = self.ids.password_input.text.strip()
        confirm = self.ids.confirm_input.text.strip()

        if username == "" or email == "" or password == "" or confirm == "":
            Popup(
                title="Erreur",
                content=Label(text="Remplis tous les champs !"),
                size_hint=(0.75, 0.3)
            ).open()
            return

        if password != confirm:
            Popup(
                title="Erreur",
                content=Label(text="Les mots de passe\nne correspondent pas !"),
                size_hint=(0.75, 0.3)
            ).open()
            return

        if len(password) < 6:
            Popup(
                title="Erreur",
                content=Label(text="Mot de passe trop court !\n(6 caractères minimum)"),
                size_hint=(0.75, 0.3)
            ).open()
            return

        succes = creer_utilisateur(username, email, password)

        if succes:
            Popup(
                title="Succès !",
                content=Label(text=f"Compte créé !\nBienvenue {username} !"),
                size_hint=(0.75, 0.3)
            ).open()
            self.ids.username_input.text = ""
            self.ids.email_input.text = ""
            self.ids.password_input.text = ""
            self.ids.confirm_input.text = ""
            Clock.schedule_once(lambda dt: self.aller_connexion(), 2)
        else:
            Popup(
                title="Erreur",
                content=Label(text="Cet email est déjà utilisé !"),
                size_hint=(0.75, 0.3)
            ).open()

    def aller_connexion(self):
        self.manager.current = "login"