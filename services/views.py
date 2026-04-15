from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.core.mail import send_mail

from home.models import Service
from .models import SpecialService, Booking, Category, Payment

import stripe
from datetime import date

stripe.api_key = settings.STRIPE_SECRET_KEY


# =========================
# Services
# =========================

def services(request):
    service = Service.objects.filter(is_active=True)[:20]
    categories = Category.objects.all()
    return render(request, 'services/services.html', {
        'service': service,
        'categories': categories
    })


def services_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    services = category.services.all()
    return render(request, 'services/services_category.html', {
        'category': category,
        'services': services
    })


# =========================
# Booking & Order
# =========================

@login_required
def order_summary(request, service_slug):
    service = get_object_or_404(SpecialService, slug=service_slug)

    booking = Booking.objects.create(
        user=request.user,
        service=service,
        is_paid=False
    )

    request.session['booking_id'] = booking.id
    request.session['total_price'] = float(service.price)

    return render(request, 'services/order_summary.html', {
        'doctor_name': service.owner.name if service.owner else "غير محدد",
        'service': service,
        'total_price': service.price,
    })


@login_required
def payment(request):
    if not request.session.get('booking_id'):
        return redirect('services:services')

    return render(request, 'services/payment.html', {
        'total_price': request.session.get('total_price'),
        'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY
    })



# =========================
# Stripe
# =========================

@csrf_exempt
def create_payment_intent(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request'}, status=400)

    booking_id = request.session.get('booking_id')
    total_price = request.session.get('total_price')

    if not booking_id or not total_price:
        return JsonResponse({'error': 'Missing booking'}, status=400)

    try:
        intent = stripe.PaymentIntent.create(
            amount=int(float(total_price) * 100),
            currency='usd',
            metadata={
                'booking_id': booking_id,
                'user_id': request.user.id
            }
        )
        return JsonResponse({'clientSecret': intent.client_secret})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception:
        return HttpResponse(status=400)

    if event['type'] == 'payment_intent.succeeded':
        intent = event['data']['object']
        booking_id = intent['metadata'].get('booking_id')

        if booking_id:
            booking = Booking.objects.get(id=booking_id)
            booking.is_paid = True
            booking.save()

            Payment.objects.create(
                user=booking.user,
                transaction_id=intent['id'],
                amount_usd=intent['amount'] / 100,
                amount_ils=intent['amount'] / 100,
                status='success'
            )

    return HttpResponse(status=200)


# =========================
# Success Pages & Reports
# =========================

@login_required
def payment_success_page(request):
    booking_id = request.session.get('booking_id')

    if not booking_id:
        return render(request, 'services/payment_success.html', {
            'error': 'لم يتم العثور على حجز'
        })

    booking = Booking.objects.get(id=booking_id, user=request.user)

    send_mail(
        subject='تم تأكيد الحجز',
        message=f"تم تأكيد حجزك لخدمة: {booking.service.name}",
        from_email='clinic@example.com',
        recipient_list=[request.user.email],
        fail_silently=True
    )

    return render(request, 'services/payment_success.html', {
        'booking': booking
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(
        user=request.user,
        is_paid=True
    ).order_by('-created_at')

    return render(request, 'services/my_bookings.html', {
        'bookings': bookings
    })


@login_required
def payment_reports(request):
    payments = Payment.objects.all().order_by('-created_at')
    return render(request, 'services/payment_reports.html', {
        'payments': payments
    })


# =========================
# Manual Booking (Optional)
# =========================

@login_required
def book_service(request, service_slug):
    service = get_object_or_404(SpecialService, slug=service_slug)

    if request.method == "POST":
        Booking.objects.create(
            user=request.user,
            service=service,
            name=request.POST.get("name"),
            phone=request.POST.get("phone"),
            appointment_date=request.POST.get("date")
        )
        return render(request, 'services/booking_done.html', {
            "service": service
        })

    return render(request, "services/book_service.html", {
        "service": service,
        "today": date.today().isoformat()
    })
