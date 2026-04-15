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
    path('create-payment-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('payment-success/', views.payment_success_page, name='payment_success'),
    
    path('stripe/webhook/', views.stripe_webhook, name='stripe_webhook'),

    path('book/<slug:service_slug>/', views.book_service, name='book_service'),

   

    
]