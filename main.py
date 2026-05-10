# ============================================
# FICHIER : main.py
# ============================================

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, NoTransition
from screens.login_screen import LoginScreen
from screens.register_screen import RegisterScreen
from screens.home_screen import HomeScreen
from screens.history_screen import HistoryScreen
from screens.profile_screen import ProfileScreen
from screens.withdraw_screen import WithdrawScreen

# On importe Supabase au lieu de database
from supabase_config import initialiser_supabase
from database import initialiser_base


class AdRewardApp(App):

    def build(self):
        # On initialise la base locale (backup)
        initialiser_base()

        # On initialise Supabase
        initialiser_supabase()

        sm = ScreenManager(transition=NoTransition())
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(RegisterScreen(name="register"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(HistoryScreen(name="history"))
        sm.add_widget(ProfileScreen(name="profile"))
        sm.add_widget(WithdrawScreen(name="withdraw"))
        return sm


if __name__ == "__main__":
    AdRewardApp().run()