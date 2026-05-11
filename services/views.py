import json
import requests
import stripe

from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from .models import SpecialService
from home.models import Service

from .models import (
    SpecialService,
    Booking,
    Category,
    Payment
)

from .paymob import (
    get_auth_token,
    create_paymob_order,
    create_payment_key
)

stripe.api_key = settings.STRIPE_SECRET_KEY

User = get_user_model()


# =========================
# Services
# =========================

def services(request):

    service = Service.objects.filter(
        is_active=True
    )[:20]

    categories = Category.objects.all()

    return render(
        request,
        'services/services.html',
        {
            'service': service,
            'categories': categories
        }
    )


def services_by_category(request, category_slug):

    category = get_object_or_404(
        Category,
        slug=category_slug
    )

    services = category.services.all()

    return render(
        request,
        'services/services_category.html',
        {
            'category': category,
            'services': services
        }
    )


# =========================
# Order Summary
# =========================

@login_required
def order_summary(request, service_slug):

    service = get_object_or_404(
        SpecialService,
        slug=service_slug
    )

    request.session['service_id'] = service.id
    request.session['total_price'] = float(service.price)

    return render(
        request,
        'services/order_summary.html',
        {
            'doctor_name': (
                service.owner.name
                if service.owner
                else "غير محدد"
            ),

            'service': service,
            'total_price': service.price,
        }
    )


# =========================
# Payment Page
# =========================

@login_required
def payment(request):

    service_id = request.session.get(
        'service_id'
    )

    if not service_id:
        return redirect(
            'services:services'
        )

    service = get_object_or_404(
        SpecialService,
        id=service_id
    )

    return render(
        request,
        'services/payment.html',
        {
            'service': service,
            'total_price': request.session.get(
                'total_price'
            ),
            'STRIPE_PUBLIC_KEY': (
                settings.STRIPE_PUBLIC_KEY
            )
        }
    )

# =========================
# Stripe Payment Intent
# =========================

@csrf_exempt
@login_required
def create_payment_intent(request):

    if request.method != 'POST':

        return JsonResponse(
            {
                'error': 'Invalid request'
            },
            status=400
        )

    service_id = request.session.get(
        'service_id'
    )

    total_price = request.session.get(
        'total_price'
    )

    if not service_id or not total_price:

        return JsonResponse(
            {
                'error': 'Missing service'
            },
            status=400
        )

    try:

        service = SpecialService.objects.get(
            id=service_id
        )

        # إنشاء Payment أولاً
        payment = Payment.objects.create(

            user=request.user,

            service=service,

            amount_usd=total_price,

            amount_ils=total_price,

            status='pending',

            transaction_id=''
        )

        # إنشاء Stripe Intent
        intent = stripe.PaymentIntent.create(

            amount=int(
                float(total_price) * 100
            ),

            currency='usd',

            metadata={

                'service_id': service_id,

                'user_id': request.user.id,

                'payment_id': payment.id
            }
        )

        return JsonResponse(
            {
                'clientSecret':
                intent.client_secret
            }
        )

    except Exception as e:

        return JsonResponse(
            {
                'error': str(e)
            },
            status=400
        )


# =========================
# Stripe Webhook
# =========================

@csrf_exempt
def stripe_webhook(request):

    payload = request.body

    sig_header = request.META.get(
        'HTTP_STRIPE_SIGNATURE'
    )

    try:

        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            settings.STRIPE_WEBHOOK_SECRET
        )

    except Exception as e:

        print("Stripe Error:", e)

        return HttpResponse(status=400)

    # Payment Success
    if event['type'] == 'payment_intent.succeeded':

        intent = event['data']['object']

        try:

            payment_id = intent['metadata'].get(
                'payment_id'
            )

            payment = Payment.objects.get(
                id=payment_id
            )

            payment.transaction_id = intent['id']

            payment.status = 'success'

            payment.save()

            booking_exists = Booking.objects.filter(
                user=payment.user,
                service=payment.service,
                is_paid=True
            ).exists()

            if not booking_exists:

                Booking.objects.create(

                    user=payment.user,

                    service=payment.service,

                    name=payment.user.username,

                    phone="Not Provided",

                    is_paid=True
                )

        except Exception as e:

            print(
                "Stripe Webhook Error:",
                e
            )

    # Payment Failed
    elif event['type'] == 'payment_intent.payment_failed':

        intent = event['data']['object']

        try:

            payment_id = intent['metadata'].get(
                'payment_id'
            )

            payment = Payment.objects.get(
                id=payment_id
            )

            payment.status = 'failed'

            payment.transaction_id = intent['id']

            payment.save()

        except Exception as e:

            print(
                "Stripe Failed Error:",
                e
            )

    return HttpResponse(status=200)


# =========================
# Paymob Callback
# =========================

@csrf_exempt
def paymob_callback(request):

    data = json.loads(
        request.body
    )

    print(
        "PAYMOB CALLBACK:",
        data
    )

    callback_type = data.get(
        "type"
    )

    if callback_type != "TRANSACTION":

        return HttpResponse(status=200)

    obj = data.get(
        "obj",
        {}
    )

    order_data = obj.get(
        "order"
    )

    if not order_data:

        return HttpResponse(status=200)

    merchant_order_id = order_data.get(
        "merchant_order_id"
    )

    success = obj.get(
        "success"
    )

    try:

        payment = Payment.objects.get(
            id=merchant_order_id
        )

    except Payment.DoesNotExist:

        return HttpResponse(status=200)

    # نجاح الدفع
    if str(success).lower() == "true":

        payment.status = "success"

        payment.transaction_id = str(
            obj.get("id")
        )

        payment.save()

        booking_exists = Booking.objects.filter(
            user=payment.user,
            service=payment.service,
            is_paid=True
        ).exists()

        if not booking_exists:

            Booking.objects.create(

                user=payment.user,

                service=payment.service,

                name=payment.user.username,

                phone="Not Provided",

                is_paid=True
            )

    # فشل الدفع
    else:

        payment.status = "failed"

        payment.transaction_id = str(
            obj.get("id")
        )

        payment.save()

    return HttpResponse(status=200)


# =========================
# Paymob Card
# =========================

@login_required
def pay_with_card(request, service_id):

    service = get_object_or_404(
        SpecialService,
        id=service_id
    )

    payment = Payment.objects.create(

        user=request.user,

        service=service,

        amount_usd=service.price,

        amount_ils=service.price,

        status='pending',

        transaction_id=''
    )

    token = get_auth_token()

    paymob_order = create_paymob_order(
        token,
        service.price,
        payment.id
    )

    payment_token = create_payment_key(

        token,

        paymob_order["id"],

        service.price,

        settings.PAYMOB_INTEGRATION_ID_CARD
    )

    iframe_url = (

        f"https://accept.paymob.com/api/"
        f"acceptance/iframes/"
        f"{settings.PAYMOB_IFRAME_ID}"
        f"?payment_token={payment_token}"
    )

    return render(

        request,

        "services/pay_iframe.html",

        {
            "iframe_url": iframe_url,
            "payment": payment
        }
    )


# =========================
# Vodafone Cash
# =========================

@login_required
def pay_with_vodafone(
    request,
    service_id
):

    service = get_object_or_404(
        SpecialService,
        id=service_id
    )

    payment = Payment.objects.create(

        user=request.user,

        service=service,

        amount_usd=service.price,

        amount_ils=service.price,

        status='pending',

        transaction_id=''
    )

    token = get_auth_token()

    paymob_order = create_paymob_order(
        token,
        service.price,
        payment.id
    )

    payment_token = create_payment_key(

        token,

        paymob_order["id"],

        service.price,

        settings.PAYMOB_INTEGRATION_ID_WALLET
    )

    response = requests.post(

        "https://accept.paymob.com/"
        "api/acceptance/payments/pay",

        headers={
            "Authorization": (
                f"Bearer {token}"
            )
        },

        json={

            "source": {

                "identifier": request.POST.get(
                    "phone"
                ),

                "subtype": "WALLET"
            },

            "payment_token": payment_token
        }
    )

    response_data = response.json()

    print(response_data)

    if "redirect_url" in response_data:

        return redirect(
            response_data["redirect_url"]
        )

    payment.status = "failed"

    payment.save()

    return JsonResponse(
        {
            "error": response_data
        }
    )


# =========================
# Payment Result
# =========================

@login_required
def payment_result(request):

    success = request.GET.get(
        "success"
    )

    pending = request.GET.get(
        "pending"
    )

    merchant_order_id = request.GET.get(
        "merchant_order_id"
    )

    if success == "true":

        try:

            payment = Payment.objects.get(
                id=merchant_order_id
            )

            payment.status = "success"

            payment.transaction_id = request.GET.get(
                "id"
            )

            payment.save()

            booking_exists = Booking.objects.filter(
                user=payment.user,
                service=payment.service,
                is_paid=True
            ).exists()

            if not booking_exists:

               Booking.objects.create(

                    user=payment.user,

                    service=payment.service,

                    name=payment.user.username,

                    phone="Not Provided",

                    is_paid=True
                )

        except Exception as e:

            print(
                "Payment Result Error:",
                e
            )

        return redirect(
            'services:payment_success'
        )

    elif pending == "true":

        return render(
            request,
            "services/payment_pending.html"
        )

    return render(
        request,
        "services/payment_failed.html"
    )
    
    
    
# =========================
# Payment Success
# =========================

@login_required
def payment_success_page(request):

    latest_booking = Booking.objects.filter(
        user=request.user,
        is_paid=True
    ).order_by('-created_at').first()

    if not latest_booking:

        return render(
            request,
            'services/payment_success.html',
            {
                'error': (
                    'لم يتم العثور على حجز'
                )
            }
        )

    send_mail(

        subject='تم تأكيد الحجز',

        message=(
            f"تم تأكيد حجزك "
            f"لخدمة: "
            f"{latest_booking.service.name}"
        ),

        from_email='clinic@example.com',

        recipient_list=[
            request.user.email
        ],

        fail_silently=True
    )

    return render(
        request,
        'services/payment_success.html',
        {
            'booking': latest_booking
        }
    )


# =========================
# Payment Status
# =========================

@login_required
def check_payment_status(
    request,
    payment_id
):

    payment = get_object_or_404(
        Payment,
        id=payment_id
    )

    return JsonResponse({
        "status": payment.status
    })
    
# =========================
# My Bookings
# =========================

@login_required
def my_bookings(request):

    bookings = Booking.objects.filter(
        user=request.user,
        is_paid=True
    ).order_by('-created_at')

    return render(
        request,
        'services/my_bookings.html',
        {
            'bookings': bookings
        }
    )
    
# =========================
# Payment Reports
# =========================

@login_required
def payment_reports(request):

    payments = Payment.objects.all().order_by(
        '-created_at'
    )

    return render(
        request,
        'services/payment_reports.html',
        {
            'payments': payments
        }
    )