# home


from django.urls import path

from . import views

app_name = 'home'

urlpatterns = [
    path('', views.home, name='home'),
 

    path('order-summary/<int:service_id>/', views.order_summary, name='order_summary'),
 
     path('book/<slug:service_slug>/', views.book_service, name='book_service'),
   
]
