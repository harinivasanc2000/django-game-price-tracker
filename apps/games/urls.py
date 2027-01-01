from . import about_view
from . import auth_view
from . import buy_guide_view
from . import console_lab_view
from . import health_view
from . import home_view
from . import library_view
from . import research_view
from . import search_view
from . import settings_view
from . import views
from . import views_export
from . import views_steam_detail

app_name = "games"

urlpatterns = [
    # --- main pages ---
    path("", home_view.home, name="home"),
    path("search/", search_view.steam_search, name="steam_search"),
    path("deals/", views.best_deals, name="best_deals"),
    path("guide/", buy_guide_view.buy_guide, name="buy_guide"),
    path("research/", research_view.research_lab, name="research"),
    path("experimental/consoles/", console_lab_view.console_lab, name="console_lab"),
    path("about/", about_view.about, name="about"),
    path("settings/", settings_view.appearance_settings, name="appearance"),
    path("history/", views.history_page, name="history"),
    path("profile/", views.profile, name="profile"),
    path("signup/", auth_view.signup, name="signup"),
    path("library/", library_view.library, name="library"),
