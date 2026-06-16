"""
EMobiles Checkout & Notifications Helper
Add these functions to your app.py
"""

from datetime import datetime
import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load from .env
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@emobiles.com")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")


def send_order_emails_and_telegram(order):
    """Send order confirmation to customer, admin, and Telegram"""
    
    order_id = order.get("order_id", "")
    customer_email = order.get("customer_email", "")
    customer_name = order.get("customer_name", "")
    total = order.get("total_amount", 0)
    items = order.get("items", [])
    address = order.get("delivery_address", "")
    phone = order.get("customer_phone", "")
    
    # Prepare order details
    items_text = "\n".join([f"  • {item.get('name', 'Product')} - ₹{item.get('price', 0)}" for item in items])
    
    # Email to Customer
    customer_subject = f"Order Confirmation - {order_id}"
    customer_body = f"""
Hello {customer_name},

Your order has been confirmed!

Order ID: {order_id}
Total Amount: ₹{total}
Payment: Cash on Delivery (COD)
Delivery Address: {address}
Phone: {phone}

Items:
{items_text}

We will contact you soon for delivery confirmation.

Thank you for shopping with EMobiles!

Best regards,
EMobiles Team
"""
    
    try:
        send_email(customer_email, customer_subject, customer_body)
        print(f"✓ Customer email sent to {customer_email}")
    except Exception as e:
        print(f"✗ Customer email failed: {e}")
    
    # Email to Admin
    admin_subject = f"NEW ORDER - {order_id}"
    admin_body = f"""
NEW ORDER RECEIVED!

Order ID: {order_id}
Customer Name: {customer_name}
Customer Email: {customer_email}
Customer Phone: {phone}

Delivery Address:
{address}

Items:
{items_text}

Total Amount: ₹{total}
Payment Method: COD (Cash on Delivery)
Order Status: {order.get('status', 'pending')}

Please process this order for delivery.
"""
    
    try:
        send_email(ADMIN_EMAIL, admin_subject, admin_body)
        print(f"✓ Admin email sent to {ADMIN_EMAIL}")
    except Exception as e:
        print(f"✗ Admin email failed: {e}")
    
    # Telegram to Admin
    telegram_message = f"""
🛍 NEW ORDER ALERT

Order ID: {order_id}
Customer: {customer_name}
Phone: {phone}

Items: {len(items)} products
Total: ₹{total}

Status: {order.get('status', 'pending')}

Action Required: Process for delivery
"""
    
    try:
        send_telegram_message(telegram_message)
        print(f"✓ Telegram message sent")
    except Exception as e:
        print(f"✗ Telegram failed: {e}")


def send_email(recipient, subject, body):
    """Send email via Gmail SMTP"""
    if not SENDER_EMAIL or not EMAIL_PASSWORD:
        print(f"⚠ Email credentials not configured. Skipping email to {recipient}")
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"✓ Email sent to {recipient}")
    except Exception as e:
        print(f"✗ Email send failed: {e}")
        raise


def send_telegram_message(message):
    """Send message to Telegram chat"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"⚠ Telegram credentials not configured. Skipping message")
        return
    
    try:
        import requests
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message
        }
        response = requests.post(url, json=data, timeout=5)
        
        if response.status_code == 200:
            print(f"✓ Telegram message sent")
        else:
            print(f"✗ Telegram error: {response.text}")
    except Exception as e:
        print(f"✗ Telegram send failed: {e}")
        raise
