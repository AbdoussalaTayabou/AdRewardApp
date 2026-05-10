# ============================================
# FICHIER : screens/home_screen.py
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.clock import Clock
import os

ON_ANDROID = 'ANDROID_ARGUMENT' in os.environ

if ON_ANDROID:
    from kivmob import KivMob
    AD_UNIT_ID = "ca-app-pub-7745835990809442/6726484621"
    APP_ID = "ca-app-pub-7745835990809442~7551557696"

# On utilise api.py
from api import crediter_solde, get_solde, ajouter_historique, get_stats_jour

GAIN_PAR_PUB = 50
DUREE_PUB = 30

BANNIERE_MESSAGES = [
    "📢 Regardez des pubs et gagnez de l'argent !",
    "💰 50 FCFA par publicité regardée !",
    "🎯 Retirez votre argent via Mobile Money !",
    "⚡ Plus vous regardez, plus vous gagnez !",
    "🏆 Invitez vos amis et gagnez plus !",
]


class HomeScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_id = None
        self.username = ""
        self.email = ""
        self.solde = 0.0
        self.compteur = 0
        self.clock_event = None
        self.banner_index = 0
        self.banner_event = None

        if ON_ANDROID:
            self.ads = KivMob(APP_ID)
            self.ads.new_rewarded(AD_UNIT_ID)
            self.ads.request_rewarded()
        else:
            self.ads = None

    def on_enter(self):
        self.demarrer_banniere()
        if self.user_id:
            self.mettre_a_jour_stats()

    def on_leave(self):
        if self.banner_event:
            self.banner_event.cancel()

    def demarrer_banniere(self):
        self.banner_event = Clock.schedule_interval(
            self.changer_banniere, 3
        )

    def changer_banniere(self, dt):
        self.banner_index = (
            self.banner_index + 1
        ) % len(BANNIERE_MESSAGES)
        self.ids.label_banner.text = (
            BANNIERE_MESSAGES[self.banner_index]
        )

    def mettre_a_jour_stats(self):
        nb_pubs, gain_jour = get_stats_jour(self.user_id)
        self.ids.label_nb_pubs.text = str(nb_pubs)
        self.ids.label_gain_jour.text = f"{gain_jour:.0f} FCFA"

    def afficher_infos(self, user_id, username, email, solde):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.solde = solde
        self.ids.label_username.text = f"Bonjour, {username} ! 👋"
        self.ids.label_solde.text = f"{solde:.2f} FCFA"
        self.mettre_a_jour_stats()

    def regarder_pub(self):
        if ON_ANDROID and self.ads is not None:
            if self.ads.is_rewarded_loaded():
                self.ads.show_rewarded()
                self._demarrer_compteur()
            else:
                Popup(
                    title="Patiente...",
                    content=Label(
                        text="La pub se charge...\nRéessaie dans quelques secondes !"
                    ),
                    size_hint=(0.75, 0.3)
                ).open()
                self.ads.request_rewarded()
        else:
            self._demarrer_compteur()

    def _demarrer_compteur(self):
        self.ids.btn_pub.disabled = True
        self.ids.btn_pub.text = "⏳ Publicité en cours..."
        self.compteur = DUREE_PUB
        self.ids.label_compteur.text = f"⏳ {self.compteur} secondes"
        self.clock_event = Clock.schedule_interval(
            self.mettre_a_jour_compteur, 1
        )

    def mettre_a_jour_compteur(self, dt):
        self.compteur -= 1
        self.ids.label_compteur.text = f"⏳ {self.compteur} secondes"

        if self.compteur <= 0:
            self.clock_event.cancel()
            crediter_solde(self.user_id, GAIN_PAR_PUB)
            ajouter_historique(self.user_id, GAIN_PAR_PUB)
            nouveau_solde = get_solde(self.user_id)
            self.solde = nouveau_solde
            self.ids.label_solde.text = f"{nouveau_solde:.2f} FCFA"
            self.ids.btn_pub.disabled = False
            self.ids.btn_pub.text = "▶  Regarder une publicité"
            self.ids.label_compteur.text = ""
            self.mettre_a_jour_stats()

            if ON_ANDROID and self.ads is not None:
                self.ads.request_rewarded()

            Popup(
                title="Félicitations ! 🎉",
                content=Label(
                    text=f"Tu as gagné {GAIN_PAR_PUB} FCFA !\nNouveau solde : {nouveau_solde:.2f} FCFA"
                ),
                size_hint=(0.75, 0.35)
            ).open()

    def aller_historique(self):
        self.manager.current = "history"
        history = self.manager.get_screen("history")
        history.user_id = self.user_id
        history.afficher_historique(self.user_id)

    def aller_retrait(self):
        self.manager.current = "withdraw"
        withdraw = self.manager.get_screen("withdraw")
        withdraw.afficher_retrait(self.user_id, self.solde)

    def aller_profil(self):
        self.manager.current = "profile"
        profile = self.manager.get_screen("profile")
        profile.afficher_profil(
            self.user_id, self.username,
            self.email, self.solde
        )

    def se_deconnecter(self):
        if self.banner_event:
            self.banner_event.cancel()
        self.user_id = None
        self.manager.current = "login"