# home


from django.urls import path

from . import views

app_name = 'services'

urlpatterns = [
    path('', views.services, name='services'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    path('category/<slug:category_slug>/', views.services_by_category, name='services_by_category'),
    

    path('order-summary/<slug:service_slug>/', views.order_summary, name='order_summary'),
    path('payment/', views.payment, name='payment'),
    path('payment-success/', views.payment_success, name='payment_success'),

   

    
]