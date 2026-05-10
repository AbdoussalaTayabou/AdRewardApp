# ============================================
# FICHIER : screens/history_screen.py
# ============================================

from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from api import get_historique, get_solde


class HistoryScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_id = None

    def afficher_historique(self, user_id):
        self.user_id = user_id
        historique = get_historique(user_id)
        self.ids.liste_historique.clear_widgets()

        if len(historique) == 0:
            self.ids.liste_historique.add_widget(
                Label(
                    text="Aucun gain pour l'instant.\nRegarde une publicité !",
                    font_size=16,
                    halign="center",
                    size_hint_y=None,
                    height=80
                )
            )
            self.ids.label_total.text = "Total gagné : 0.00 FCFA"
            return

        total = sum(ligne[0] for ligne in historique)
        self.ids.label_total.text = f"Total gagné : {total:.2f} FCFA"

        for ligne in historique:
            montant = ligne[0]
            date = ligne[1]

            row = BoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=55,
                padding=[15, 5, 15, 5]
            )

            # Fond de chaque ligne
            from kivy.graphics import Color, RoundedRectangle
            with row.canvas.before:
                Color(0.15, 0.15, 0.15, 1)
                row.rect = RoundedRectangle(
                    pos=row.pos,
                    size=row.size,
                    radius=[8]
                )
            row.bind(
                pos=lambda i, v: setattr(i.rect, 'pos', v),
                size=lambda i, v: setattr(i.rect, 'size', v)
            )

            label_date = Label(
                text=date,
                font_size=13,
                color=[0.7, 0.7, 0.7, 1],
                size_hint_x=0.6,
                halign="left",
                valign="middle"
            )
            label_date.bind(
                size=lambda i, v: setattr(i, 'text_size', v)
            )

            label_montant = Label(
                text=f"+{montant:.0f} FCFA",
                font_size=16,
                bold=True,
                color=[1, 0.5, 0, 1],
                size_hint_x=0.4,
                halign="right",
                valign="middle"
            )
            label_montant.bind(
                size=lambda i, v: setattr(i, 'text_size', v)
            )

            row.add_widget(label_date)
            row.add_widget(label_montant)
            self.ids.liste_historique.add_widget(row)

    def retour(self):
        self.manager.current = "home"

    def aller_retrait(self):
        self.manager.current = "withdraw"
        withdraw = self.manager.get_screen("withdraw")
        solde = get_solde(self.user_id)
        withdraw.afficher_retrait(self.user_id, solde)

    def aller_profil(self):
        home = self.manager.get_screen("home")
        self.manager.current = "profile"
        profile = self.manager.get_screen("profile")
        profile.afficher_profil(
            home.user_id, home.username,
            home.email, home.solde
        )