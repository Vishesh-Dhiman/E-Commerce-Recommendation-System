"""
Database initialization and management for EMobiles
Converts CSV to JSON with order tracking
"""
import json
import os
import re
import pandas as pd
from datetime import datetime

DATA_DIR = "data/"

def ensure_data_dir():
    """Create data directory if it doesn't exist"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def extract_brand(name):
    """Extract a phone brand from the product name."""
    if not name:
        return "Other"
    name = str(name).strip()
    known_brands = [
        "APPLE", "SAMSUNG", "REDMI", "POCO", "ONEPLUS", "VIVO", "OPPO",
        "MOTOROLA", "REALME", "NOKIA", "IQOO", "INFINIX", "TECNO",
        "LAVA", "LENOVO", "ASUS", "HONOR", "MICROSOFT", "BLACKBERRY"
    ]
    tokens = [t.strip() for t in re.split(r"[\s\-\/]+", name) if t.strip()]
    for token in tokens[:3]:
        token_clean = re.sub(r"[^A-Za-z0-9]", "", token).upper()
        if token_clean in known_brands:
            return token_clean.title()
    first = tokens[0] if tokens else "Other"
    return first.title()


def normalize_product_row(row, pid):
    """Convert a CSV row into a normalized product dictionary."""
    name = str(row.get('name', '') or '').strip()
    price_raw = str(row.get('price', '0') or '0').strip()
    price_clean = int(re.sub(r'[^0-9]', '', price_raw) or 0)
    rating = 0.0
    try:
        rating = float(str(row.get('ratings', '0') or '0').strip())
    except ValueError:
        rating = 0.0
    img = str(row.get('imgURL', '') or '').strip()
    corpus = str(row.get('corpus', '') or '').strip()
    brand = extract_brand(name)
    purchase_count = int(str(row.get('purchase_count', '0') or '0').strip() or 0)
    reviews = int(str(row.get('reviews', '0') or '0').strip() or 0)
    popularity_raw = str(row.get('popularity', '') or '').strip()
    popularity = int(re.sub(r'[^0-9]', '', popularity_raw) or 0)
    if popularity == 0:
        popularity = int(rating * 100 + purchase_count * 5 + reviews)
    discount = int(str(row.get('discount', '0') or '0').strip() or 0)
    description = str(row.get('description', '') or '').strip()
    if not description:
        description = f"High-quality {brand} phone. Storage: {name}. Price: ₹{price_clean}. Rating: {rating}/5 by verified customers."
    tags_raw = str(row.get('tags', '') or '').strip()
    tags = tags_raw.split(',') if tags_raw else [brand, 'phone', brand.lower()]
    tags = [t.strip() for t in tags if t.strip()][:5]
    mrp = price_clean + int(discount * price_clean // 100) if discount > 0 else price_clean

    return {
        'id': pid,
        'name': name or 'Unknown Phone',
        'brand': brand,
        'category': brand,
        'subcategory': 'Phone',
        'price': price_clean,
        'price_text': f"₹{price_clean:,}",
        'rating': rating,
        'ratings': rating,
        'imgURL': img,
        'corpus': corpus,
        'purchase_count': purchase_count,
        'reviews': reviews,
        'discount': discount,
        'popularity': popularity,
        'color_hex': '#f8f9fa',
        'description': description,
        'tags': tags,
        'mrp': mrp
    }


def load_products_from_csv():
    """Load products directly from the CSV dataset."""
    csv_path = DATA_DIR + "recommendation_system_dataset.csv"
    if not os.path.exists(csv_path):
        return []

    try:
        df = pd.read_csv(csv_path, keep_default_na=False, dtype=str)
        products = []
        for idx, row in df.iterrows():
            products.append(normalize_product_row(row, int(idx)))
        return products
    except Exception as e:
        print(f"✗ Error loading products from CSV: {e}")
        return []


def initialize_products_from_csv():
    """Load products from CSV and optionally cache them as JSON."""
    products = load_products_from_csv()
    if products:
        try:
            with open(DATA_DIR + "products.json", "w", encoding="utf-8") as f:
                json.dump(products, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"✗ Failed to write products.json cache: {e}")
    print(f"✓ Loaded {len(products)} products from CSV")
    return products


def initialize_users():
    """Create empty users JSON file"""
    users_file = DATA_DIR + "users.json"
    
    if not os.path.exists(users_file):
        users = [
            {
                'id': 'admin_001',
                'username': 'admin',
                'email': 'admin@emobiles.com',
                'password': 'admin123',  # Change this in production!
                'phone': '+91-9999999999',
                'is_admin': True,
                'created_at': datetime.now().isoformat(),
                'preferences': {},
                'viewed_products': [],
                'cart': [],
                'wishlist': [],
                'orders': []
            }
        ]
        
        with open(users_file, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
        
        print("✓ Created users database")


def initialize_orders():
    """Create empty orders JSON file"""
    orders_file = DATA_DIR + "orders.json"
    
    if not os.path.exists(orders_file):
        orders = []
        
        with open(orders_file, "w", encoding="utf-8") as f:
            json.dump(orders, f, indent=2, ensure_ascii=False)
        
        print("✓ Created orders database")


def initialize_all():
    """Initialize all database files"""
    ensure_data_dir()
    initialize_products_from_csv()
    initialize_users()
    initialize_orders()
    print("✓ Database initialization complete!")


def load_products():
    """Load products from CSV if available, otherwise fallback to JSON."""
    csv_path = DATA_DIR + "recommendation_system_dataset.csv"
    if os.path.exists(csv_path):
        return load_products_from_csv()
    try:
        with open(DATA_DIR + "products.json", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def load_users():
    """Load users from JSON"""
    try:
        with open(DATA_DIR + "users.json", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_users(users):
    """Save users to JSON"""
    with open(DATA_DIR + "users.json", "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_orders():
    """Load orders from JSON"""
    try:
        with open(DATA_DIR + "orders.json", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_orders(orders):
    """Save orders to JSON"""
    with open(DATA_DIR + "orders.json", "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)


def create_order(user_id, items, address, phone):
    """Create a new order"""
    orders = load_orders()
    users = load_users()
    products = load_products()
    
    # Generate order ID
    order_id = f"ORD_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(orders)}"
    
    # Calculate total
    total_price = 0
    order_items = []
    
    for item in items:
        product_id = item.get('id')
        quantity = int(item.get('quantity', 1) or 1)
        
        product = next((p for p in products if p['id'] == product_id), None)
        if product:
            raw_price = product.get('price', 0)
            if isinstance(raw_price, str):
                raw_price = int(str(raw_price).replace('₹', '').replace(',', '').strip() or 0)
            price = int(raw_price)
            item_total = price * quantity
            total_price += item_total
            
            order_items.append({
                'product_id': product_id,
                'product_name': product['name'],
                'quantity': quantity,
                'unit_price': price,
                'total': item_total,
                'image': product.get('imgURL', '')
            })
    
    # Create order object
    order = {
        'order_id': order_id,
        'user_id': user_id,
        'items': order_items,
        'total_price': total_price,
        'delivery_address': address,
        'phone': phone,
        'status': 'pending',  # pending, confirmed, shipped, delivered, cancelled
        'payment_method': 'cod',  # Cash on Delivery
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    # Add order to database
    orders.append(order)
    save_orders(orders)
    
    # Update user's orders
    for user in users:
        if user['id'] == user_id:
            user.setdefault('orders', []).append(order_id)
            user.setdefault('cart', [])
            user['cart'] = []
            break
    
    save_users(users)
    
    return order


def update_order_status(order_id, status):
    """Update order status"""
    orders = load_orders()
    
    for order in orders:
        if order['order_id'] == order_id:
            order['status'] = status
            order['updated_at'] = datetime.now().isoformat()
            break
    
    save_orders(orders)


def get_user_orders(user_id):
    """Get all orders for a user"""
    orders = load_orders()
    return [o for o in orders if o['user_id'] == user_id]


if __name__ == "__main__":
    initialize_all()
