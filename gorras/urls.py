from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('nosotros/', views.about, name='about'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # CRUD gorras
    path('gorras/', views.gorra_list, name='gorra_list'),
    path('gorras/crear/', views.gorra_create, name='gorra_create'),
    path('gorras/<int:pk>/', views.gorra_detail, name='gorra_detail'),
    path('gorras/<int:pk>/editar/', views.gorra_update, name='gorra_update'),
    path('gorras/<int:pk>/eliminar/', views.gorra_delete, name='gorra_delete'),
]
