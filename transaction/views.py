import requests
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST


def buy(request):
    items = [
        {
            "name": "Burger Meal",
            "price": "5.00",
            "image": "images/burger.png"
        },
        {
            "name": "Pizza Slice",
            "price": "3.50",
            "image": "images/pizza.png"
        },
    ]

    total = sum(float(item["price"]) for item in items)

    return render(request, "buy.html", {
        "items": items,
        "total": total
    })


@require_POST
def pay_cash(request):
    return render(request, "cash_success.html", {
        "message": "Your order has been placed. Please pay at the counter."
    })


def get_paypal_token():
    url = f"{settings.PAYPAL_BASE_URL}/v1/oauth2/token"

    response = requests.post(
        url,
        headers={"Accept": "application/json"},
        data={"grant_type": "client_credentials"},
        auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_SECRET),
    )
    print("paypal token response: ", response.json())
    return response.json()["access_token"]


def pay_paypal(request):
    access_token = get_paypal_token()

    url = f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }

    data = {
        "intent": "CAPTURE",
        "purchase_units": [{
            "amount": {
                "currency_code": "USD",
                "value": "8.50"
            }
        }],
        "application_context": {
            "return_url": "http://localhost:8000/paypal/return/",
            "cancel_url": "http://localhost:8000/paypal/cancel/"
        }
    }

    response = requests.post(url, json=data, headers=headers)
    order = response.json()

    for link in order["links"]:
        if link["rel"] == "approve":
            return redirect(link["href"])

    return JsonResponse(order)


def paypal_return(request):
    order_id = request.GET.get("token")

    access_token = get_paypal_token()

    url = f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders/{order_id}/capture"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.post(url, headers=headers)
    paypal_response = response.json()

    payer = paypal_response.get("payer", {})
    payer_name = payer.get("name", {})
    purchase_units = paypal_response.get("purchase_units", [])

    capture = None
    amount = None
    currency = None
    capture_id = None

    if purchase_units:
        payments = purchase_units[0].get("payments", {})
        captures = payments.get("captures", [])
        if captures:
            capture = captures[0]
            capture_id = capture.get("id")
            amount_data = capture.get("amount", {})
            amount = amount_data.get("value")
            currency = amount_data.get("currency_code")

    context = {
        "order_id": paypal_response.get("id"),
        "status": paypal_response.get("status"),
        "payer_full_name": f"{payer_name.get('given_name', '')} {payer_name.get('surname', '')}".strip(),
        "payer_email": payer.get("email_address"),
        "amount": amount,
        "currency": currency,
        "capture_id": capture_id,
    }

    return render(request, "paypal_success.html", context)


def paypal_cancel(request):
    return render(request, "paypal_cancel.html")