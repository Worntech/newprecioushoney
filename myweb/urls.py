from django.urls import path
from . import views

app_name = 'myweb'

urlpatterns = [
    # path('', views.homemyweb, name='homemyweb'),
    # path("about/", views.about, name="about"),
    
    path('', views.homemyweb, name='home'),    # au 'homemyweb' kama unapendelea
    path('about/', views.about, name='about'),
    path("contact/", views.contact, name="contact"),
    
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_create, name='product_create'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
]
