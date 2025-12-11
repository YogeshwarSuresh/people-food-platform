"""
Minimal PayPal client using REST calls (no SDK required).
Provides: get_access_token(), create_order(), capture_order(), verify_webhook_signature()
"""
import json
from typing import Dict, Any
from config import PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET, PAYPAL_MODE, PAYPAL_WEBHOOK_ID

if PAYPAL_MODE == "live":
    PAYPAL_API_BASE = "https://api.paypal.com"
else:
    PAYPAL_API_BASE = "https://api.sandbox.paypal.com"


def get_access_token() -> str:
    if not PAYPAL_CLIENT_ID or not PAYPAL_CLIENT_SECRET:
        raise RuntimeError("PayPal credentials not configured")
    # import requests lazily to avoid hard dependency at import time
    import requests
    from requests.auth import HTTPBasicAuth
    resp = requests.post(
        f"{PAYPAL_API_BASE}/v1/oauth2/token",
        auth=HTTPBasicAuth(PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET),
        data={"grant_type": "client_credentials"},
        headers={"Accept": "application/json"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def create_order(amount: str, currency: str = "USD", return_url: str = "", cancel_url: str = "") -> Dict[str, Any]:
    """Create a PayPal order (intent=CAPTURE). Returns the order JSON including approve link."""
    token = get_access_token()
    url = f"{PAYPAL_API_BASE}/v2/checkout/orders"
    
    # Use default URLs if not provided
    if not return_url:
        return_url = "https://people-food-platform-f23dd8d086fb.herokuapp.com"
    if not cancel_url:
        cancel_url = "https://people-food-platform-f23dd8d086fb.herokuapp.com"
    
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{"amount": {"currency_code": currency, "value": amount}}],
        "application_context": {"return_url": return_url, "cancel_url": cancel_url}
    }
    # import requests lazily
    import requests
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    resp = requests.post(url, json=payload, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()


def capture_order(order_id: str) -> Dict[str, Any]:
    """Capture a previously approved PayPal order."""
    token = get_access_token()
    url = f"{PAYPAL_API_BASE}/v2/checkout/orders/{order_id}/capture"
    import requests
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    resp = requests.post(url, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()


def verify_webhook_signature(transmission_id: str, transmission_time: str, cert_url: str, auth_algo: str,
                             transmission_sig: str, webhook_id: str, webhook_event: Dict[str, Any]) -> Dict[str, Any]:
    """Verify incoming webhook signature using PayPal API."""
    token = get_access_token()
    url = f"{PAYPAL_API_BASE}/v1/notifications/verify-webhook-signature"
    payload = {
        "transmission_id": transmission_id,
        "transmission_time": transmission_time,
        "cert_url": cert_url,
        "auth_algo": auth_algo,
        "transmission_sig": transmission_sig,
        "webhook_id": webhook_id or PAYPAL_WEBHOOK_ID,
        "webhook_event": webhook_event,
    }
    import requests
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    resp = requests.post(url, json=payload, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()
