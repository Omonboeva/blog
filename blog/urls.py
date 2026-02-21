from django.urls import path
from . import views

urlpatterns = [
    # Asosiy sahifalar
    path('', views.index, name='index'),
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    path('kategoriyalar/', views.category_list, name='category_list'),
    path('haqida/', views.about, name='about'),
    path('boglanish/', views.contact, name='contact'),
    path('obuna/', views.subscribe, name='subscribe'),

    # Autentifikatsiya
    path('royxatdan-otish/', views.register_view, name='register'),
    path('kirish/', views.login_view, name='login'),
    path('chiqish/', views.logout_view, name='logout'),

    # Profil
    path('profil/', views.profile_view, name='profile'),
    path('profil/tahrirlash/', views.profile_edit, name='profile_edit'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/<slug:slug>/', views.wishlist_toggle, name='wishlist_toggle'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/maqola/yangi/', views.post_create, name='post_create'),
    path('dashboard/maqola/<slug:slug>/tahrirlash/', views.post_edit, name='post_edit'),
    path('dashboard/maqola/<slug:slug>/ochirish/', views.post_delete, name='post_delete'),
]