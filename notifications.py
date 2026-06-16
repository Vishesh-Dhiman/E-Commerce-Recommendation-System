"""
Notification Service for EMobiles
Sends Email & Telegram alerts for orders
"""
import os
import json
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
import threading

from dotenv import load_dotenv

# Configuration from environment variables
load_dotenv()
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SENDER_EMAIL = os.getenv('SENDER_EMAIL', os.getenv('SMTP_USERNAME', 'your_email@gmail.com'))
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', os.getenv('SMTP_PASSWORD', 'your_app_password'))
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'your_bot_token')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', 'your_chat_id')
ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', os.getenv('ORDER_ALERT_MAIL', 'admin@emobiles.com'))

# Try to import telegram
try:
    import requests
    TELEGRAM_AVAILABLE = True
except:
    TELEGRAM_AVAILABLE = False


def send_email_async(to_email, subject, html_body):
    """Send email asynchronously"""
    def send():
        try:
            message = MIMEMultipart('alternative')
            message['Subject'] = subject
            message['From'] = SENDER_EMAIL
            message['To'] = to_email
            
            part = MIMEText(html_body, 'html')
            message.attach(part)
            
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(message)
            
            print(f"✓ Email sent to {to_email}")
        except Exception as e:
            print(f"✗ Error sending email to {to_email}: {e}")
    
    thread = threading.Thread(target=send)
    thread.daemon = True
    thread.start()


def send_telegram_async(message_text):
    """Send Telegram message asynchronously"""
    def send():
        if not TELEGRAM_AVAILABLE or not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            print("⚠ Telegram not configured")
            return
        
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'text': message_text,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, data=data, timeout=5)
            if response.status_code == 200:
                print("✓ Telegram message sent")
            else:
                print(f"✗ Telegram error: {response.text}")
        except Exception as e:
            print(f"✗ Error sending Telegram: {e}")
    
    thread = threading.Thread(target=send)
    thread.daemon = True
    thread.start()


def send_order_confirmation_to_customer(customer_email, customer_name, order):
    """Send order confirmation email to customer"""
    items_html = ""
    for item in order['items']:
        items_html += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #ddd;">{item['product_name']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: center;">{item['quantity']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹{item['unit_price']:,}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹{item['total']:,}</td>
        </tr>
        """
    
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0;">🎉 Order Confirmed!</h1>
                <p style="margin: 5px 0;">EMobiles</p>
            </div>
            
            <div style="padding: 20px; background: #f9f9f9;">
                <p>Hello <strong>{customer_name}</strong>,</p>
                <p>Your order has been successfully placed! 📱</p>
                
                <h3 style="color: #667eea;">Order Details</h3>
                <p><strong>Order ID:</strong> {order['order_id']}</p>
                <p><strong>Order Date:</strong> {order['created_at']}</p>
                <p><strong>Delivery Address:</strong> {order['delivery_address']}</p>
                <p><strong>Phone:</strong> {order['phone']}</p>
                
                <h3 style="color: #667eea;">Items Ordered</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background: #e9ecef;">
                            <th style="padding: 10px; text-align: left;">Product</th>
                            <th style="padding: 10px; text-align: center;">Qty</th>
                            <th style="padding: 10px; text-align: right;">Price</th>
                            <th style="padding: 10px; text-align: right;">Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items_html}
                    </tbody>
                </table>
                
                <div style="text-align: right; padding: 20px 0; border-top: 2px solid #667eea; margin-top: 20px;">
                    <h3 style="color: #667eea; margin: 0;">Total: ₹{order['total_price']:,}</h3>
                    <p style="margin: 5px 0; color: #666;">Payment Method: Cash on Delivery</p>
                </div>
                
                <p style="color: #666; font-size: 12px; margin-top: 20px;">
                    Your order will be processed and shipped soon. You'll receive a tracking update via email and SMS.
                </p>
                
                <p style="text-align: center; margin-top: 30px;">
                    <a href="http://emobiles.local/order/{order['order_id']}" style="background: #667eea; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                        Track Your Order
                    </a>
                </p>
                
                <div style="text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; color: #999; font-size: 12px;">
                    <p>© 2025 EMobiles. All rights reserved.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    send_email_async(customer_email, "✓ Order Confirmation - EMobiles", html_body)


def send_order_alert_to_admin(order, customer):
    """Send order alert to admin via Email and Telegram"""
    items_list = "\n".join([
        f"  • {item['product_name']} x{item['quantity']} - ₹{item['total']:,}"
        for item in order['items']
    ])
    
    # Email to Admin
    email_html = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="background: #ff6b6b; color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0;">🎉 New Order Received!</h1>
            </div>
            <div style="padding: 20px; background: #f9f9f9;">
                <p><strong>Order ID:</strong> {order['order_id']}</p>
                <p><strong>Customer:</strong> {customer.get('username', 'Unknown')}</p>
                <p><strong>Email:</strong> {customer.get('email', 'N/A')}</p>
                <p><strong>Phone:</strong> {order['phone']}</p>
                <p><strong>Delivery Address:</strong> {order['delivery_address']}</p>
                
                <h3>Items:</h3>
                <pre>{items_list}</pre>
                
                <h3 style="color: #ff6b6b;">Total Amount: ₹{order['total_price']:,}</h3>
                <p><strong>Payment:</strong> Cash on Delivery</p>
                
                <p style="margin-top: 20px;">
                    <a href="http://emobiles.local/admin/orders/{order['order_id']}" style="background: #ff6b6b; color: white; padding: 10px 20px; text-decoration: none;">
                        View Order
                    </a>
                </p>
            </div>
        </body>
    </html>
    """
    
    send_email_async(ADMIN_EMAIL, "🎉 New Order - " + order['order_id'], email_html)
    
    # Telegram to Admin
    telegram_message = f"""
🎉 <b>NEW ORDER ALERT!</b>

📦 Order ID: <code>{order['order_id']}</code>
👤 Customer: {customer.get('username', 'Unknown')}
📧 Email: {customer.get('email', 'N/A')}
📞 Phone: {order['phone']}
🏠 Address: {order.get('delivery_address', 'N/A')}
💰 Total: ₹{order['total_price']:,}

📱 Items:
{items_list}

💳 Payment: Cash on Delivery

<a href="http://emobiles.local/admin/orders/{order['order_id']}">View Order →</a>
    """
    
    send_telegram_async(telegram_message)


def send_shipping_notification(customer_email, customer_name, order, tracking_number):
    """Send shipping notification to customer"""
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0;">📦 Order Shipped!</h1>
            </div>
            
            <div style="padding: 20px; background: #f9f9f9;">
                <p>Hello <strong>{customer_name}</strong>,</p>
                <p>Your order has been shipped! 🚚</p>
                
                <h3 style="color: #667eea;">Tracking Information</h3>
                <p><strong>Order ID:</strong> {order['order_id']}</p>
                <p><strong>Tracking Number:</strong> <code>{tracking_number}</code></p>
                <p><strong>Delivery Address:</strong> {order['delivery_address']}</p>
                
                <p style="background: #e7f3ff; padding: 10px; border-left: 4px solid #667eea;">
                    Your package will arrive within 5-7 business days.
                </p>
                
                <p style="text-align: center; margin-top: 30px;">
                    <a href="http://emobiles.local/track/{tracking_number}" style="background: #667eea; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                        Track Package
                    </a>
                </p>
            </div>
        </body>
    </html>
    """
    
    send_email_async(customer_email, "📦 Your Order Has Been Shipped - EMobiles", html_body)


def send_delivery_notification(customer_email, customer_name, order):
    """Send delivery confirmation to customer"""
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center;">
                <h1 style="margin: 0;">✅ Order Delivered!</h1>
            </div>
            
            <div style="padding: 20px; background: #f9f9f9;">
                <p>Hello <strong>{customer_name}</strong>,</p>
                <p>Your order has been delivered! 🎉</p>
                
                <p><strong>Order ID:</strong> {order['order_id']}</p>
                
                <p style="background: #d4edda; padding: 10px; border-left: 4px solid #28a745; margin: 20px 0;">
                    Thank you for your purchase! Enjoy your new phone! 📱
                </p>
                
                <p style="color: #666; font-size: 12px;">
                    If you have any issues with your order, please contact our support team.
                </p>
            </div>
        </body>
    </html>
    """
    
    send_email_async(customer_email, "✅ Order Delivered - EMobiles", html_body)


# Configuration instructions
CONFIG_INSTRUCTIONS = """
📧 EMAIL SETUP (Gmail):
1. Enable 2-factor authentication on your Gmail account
2. Generate an app password: https://myaccount.google.com/apppasswords
3. Set environment variables:
   - SENDER_EMAIL: your_email@gmail.com
   - SENDER_PASSWORD: generated_app_password
   - SMTP_SERVER: smtp.gmail.com
   - SMTP_PORT: 587

🤖 TELEGRAM SETUP:
1. Create a bot on Telegram: @BotFather
2. Get your Bot Token
3. Create a Telegram group or channel
4. Add your bot to the group
5. Get Chat ID (send message and use getUpdates API)
6. Set environment variables:
   - TELEGRAM_BOT_TOKEN: your_bot_token
   - TELEGRAM_CHAT_ID: your_chat_id

Create a .env file in project root with these variables!
"""

if __name__ == "__main__":
    print(CONFIG_INSTRUCTIONS)
