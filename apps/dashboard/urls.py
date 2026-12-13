from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("", views.DashboardHomeView.as_view(), name="home"),
    path("theme/toggle/", views.toggle_theme, name="toggle_theme"),
    path("users/", views.UserListView.as_view(), name="user_list"),
    path("users/nouveau/", views.UserCreateView.as_view(), name="user_create"),
    path("users/<int:pk>/modifier/", views.UserEditView.as_view(), name="user_edit"),
    path("users/<int:pk>/bascule/", views.user_toggle, name="user_toggle"),
]
