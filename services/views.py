from django.shortcuts import render,get_object_or_404
from home.models import Service
from .models import SpecialService  # استيراد النموذج SpecialService
from django.contrib.auth.decorators import login_required
from .models import Booking,Category
from django.core.mail import send_mail

# Create your views here.

# Create your views here.
def services(request):
    
    service = Service.objects.filter(is_active=True)[:20]
    
    
    categories = Category.objects.all()


    return render(request, 'services/services.html',{'service': service,'categories': categories})


def services_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    services = category.services.all()
    return render(request, 'services/services_category.html', {
        'category': category,
        'services': services
    })

@login_required
def order_summary(request, service_slug):
    service = get_object_or_404(SpecialService, slug=service_slug)

    # نعمل booking جديد
    booking = Booking.objects.create(
        user=request.user,
        service=service,
        is_paid=False
    )

    request.session['booking_id'] = booking.id
    total_price = float(service.price)
    request.session['total_price'] = total_price

    context = {
        'doctor_name': service.owner.name if service.owner else "غير محدد",
        'service': service,
        'total_price': total_price,
    }
    return render(request, 'services/order_summary.html', context)
# services/views.py

import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
import requests
from .models import Payment  # نموذج الدفع الخاص بك

stripe.api_key = settings.STRIPE_SECRET_KEY

def get_exchange_rate(from_currency):
    try:
        response = requests.get(f'https://api.exchangerate.host/latest?base={from_currency}')
        data = response.json()
        return data['rates'].get('ILS', 1)
    except Exception:
        return 1

def payment(request):
    total_price_ils = request.session.get('total_price', 0)
    return render(request, 'services/payment.html', {
        'total_price': total_price_ils,
        'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY
    })

@csrf_exempt
def create_payment_intent(request):
    if request.method == 'POST':
        total_price_ils = request.session.get('total_price', 0)
        currency = request.POST.get('currency', 'USD')

        try:
            exchange_rate = get_exchange_rate(currency)
            amount_in_currency = round(total_price_ils / exchange_rate, 2)

            intent = stripe.PaymentIntent.create(
                amount=int(amount_in_currency * 100),
                currency=currency.lower(),
                metadata={"integration_check": "accept_a_payment"},
            )
            return JsonResponse({'clientSecret': intent.client_secret})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid request'}, status=400)

@csrf_exempt
def payment_success(request):
    if request.method == 'POST':
        total_price_ils = request.session.get('total_price', 0)
        payment_intent_id = request.POST.get('payment_intent_id')
        amount = request.POST.get('amount')
        currency = request.POST.get('currency')

        Payment.objects.create(
            user=request.user if request.user.is_authenticated else None,
            amount_usd=amount,
            amount_ils=total_price_ils,
            transaction_id=payment_intent_id,
            status='success'
        )

        return JsonResponse({'status': 'success'})


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        # التحقق من التوقيع للتحقق من أن الحدث جاء من Stripe
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except ValueError as e:
        return HttpResponse(status=400)  # خطأ في التحميل
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)  # خطأ في التوقيع

    # التعامل مع الحدث الخاص بالدفع الناجح
    if event['type'] == 'payment_intent.succeeded':
        intent = event['data']['object']
        print("✅ Payment succeeded:", intent['id'])

        # تحديث حالة الدفع في قاعدة البيانات أو فعل أي خطوة لازمة
        # هنا ممكن تستخدم بيانات مثل transaction_id و user
        # تأكد من تحديث حالة الدفع أو إرسال إشعار للمستخدم
        try:
            payment = Payment.objects.get(transaction_id=intent['id'])
            payment.status = 'success'
            payment.save()
        except Payment.DoesNotExist:
            print("Payment record not found")

    # التعامل مع حالة الفشل
    elif event['type'] == 'payment_intent.payment_failed':
        print("❌ Payment failed!")

    return HttpResponse(status=200)
def payment_reports(request):
    payments = Payment.objects.all().order_by('-created_at')
    return render(request, 'services/payment_reports.html', {'payments': payments})


# views.py

from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from .models import Payment


@login_required
def payment_success(request):
    booking_id = request.session.get('booking_id')

    if not booking_id:
        return render(request, 'services/payment_success.html', {'error': 'لم يتم العثور على حجز'})

    booking = Booking.objects.get(id=booking_id, user=request.user)

    # نحدث حالة الحجز إنه مدفوع
    booking.is_paid = True
    booking.save()

    # (اختياري) نبعت له إيميل
    send_mail(
        subject='تم تأكيد الحجز',
        message=f"تم تأكيد حجزك لخدمة: {booking.service.name}. برجاء اختيار موعد الحضور.",
        from_email='clinic@example.com',
        recipient_list=[request.user.email],
        fail_silently=True
    )

    return render(request, 'services/payment_success.html', {'booking': booking})


# views.py


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user, is_paid=True).order_by('-created_at')
    return render(request, 'services/my_bookings.html', {'bookings': bookings})



from django.utils.timezone import now
from datetime import date
@login_required
def book_service(request, service_slug):
    service = get_object_or_404(SpecialService, slug=service_slug)

    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        appointment_date = request.POST.get("date")

        Booking.objects.create(
            user=request.user if request.user.is_authenticated else None,
            service=service,
            name=name,
            phone=phone,
            appointment_date=appointment_date
        )

        return render(request, 'services/booking_done.html', {"service": service})

    return render(request, "services/book_service.html", {
        "service": service,
        "today": date.today().isoformat()
    })
