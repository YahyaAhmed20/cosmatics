# home


from django.urls import path

from . import views


app_name = 'services'

urlpatterns = [

    path('', views.services, name='services'),

    path(
        'my-bookings/',
        views.my_bookings,
        name='my_bookings'
    ),

    path(
        'category/<slug:category_slug>/',
        views.services_by_category,
        name='services_by_category'
    ),

    path(
        'order-summary/<slug:service_slug>/',
        views.order_summary,
        name='order_summary'
    ),

    path(
        'payment/',
        views.payment,
        name='payment'
    ),

    path(
        'create-payment-intent/',
        views.create_payment_intent,
        name='create_payment_intent'
    ),

    path(
        'payment-success/',
        views.payment_success_page,
        name='payment_success'
    ),

    path(
        'stripe/webhook/',
        views.stripe_webhook,
        name='stripe_webhook'
    ),

    path(
        'pay/card/<int:service_id>/',
        views.pay_with_card,
        name='pay_card'
    ),

    path(
        'pay/vodafone/<int:service_id>/',
        views.pay_with_vodafone,
        name='pay_vodafone'
    ),

    # Paymob Callback
    path(
        'payment/callback/',
        views.paymob_callback,
        name='paymob_callback'
    ),

    # Paymob Redirect Result
    path(
        'payment/result/',
        views.payment_result,
        name='payment_result'
    ),

    path(
        'payment-status/<str:payment_id>/',
        views.check_payment_status,
        name='payment_status'
    ),

]