# home/paymob.py
import requests
from django.conf import settings

BASE_URL = "https://accept.paymob.com/api"


def get_auth_token():
    response = requests.post(
        f"{BASE_URL}/auth/tokens",
        json={"api_key": settings.PAYMOB_API_KEY}
    )
    return response.json()["token"]


def create_paymob_order(token, amount, merchant_order_id):
    response = requests.post(
        f"{BASE_URL}/ecommerce/orders",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "amount_cents": int(amount * 100),
            "currency": "EGP",
            "merchant_order_id": str(merchant_order_id),
        }
    )
    return response.json()

def create_payment_key(token, paymob_order_id, amount, integration_id):
    response = requests.post(
        f"{BASE_URL}/acceptance/payment_keys",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "amount_cents": int(amount * 100),
            "currency": "EGP",
            "order_id": paymob_order_id,
            "integration_id": int(integration_id),
            "expiration": 3600,

            "redirect_url": "http://127.0.0.1:8000/payment/result/",

            "billing_data": {
                "apartment": "NA",
                "email": "test@test.com",
                "floor": "NA",
                "first_name": "Test",
                "street": "NA",
                "building": "NA",
                "phone_number": "01000000000",
                "shipping_method": "PKG",
                "postal_code": "00000",
                "city": "Cairo",
                "country": "EG",
                "last_name": "User",
                "state": "Cairo"
            }
        }

    )

    data = response.json()

    if "token" not in data:
        raise Exception(f"Paymob payment_key error: {data}")

    return data["token"]
