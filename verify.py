#!/usr/bin/env python3
"""
EMobiles Startup Verification
Ensures all data is properly loaded before the Flask app starts
"""

import os
import sys
import json

def check_data():
    """Verify data files exist and are valid"""
    print("🔍 Verifying data files...")
    
    data_dir = "data/"
    
    # Check CSV
    csv_path = os.path.join(data_dir, "recommendation_system_dataset.csv")
    if not os.path.exists(csv_path):
        print(f"❌ CSV file missing: {csv_path}")
        return False
    print(f"✅ CSV found: {csv_path}")
    
    # Check/create products.json
    products_file = os.path.join(data_dir, "products.json")
    if not os.path.exists(products_file):
        print(f"⚠️  Products.json missing—will be created from CSV on app start")
    else:
        try:
            with open(products_file, 'r', encoding='utf-8') as f:
                products = json.load(f)
            print(f"✅ Products loaded: {len(products)} items")
        except Exception as e:
            print(f"❌ Invalid products.json: {e}")
            return False
    
    # Check users.json
    users_file = os.path.join(data_dir, "users.json")
    if os.path.exists(users_file):
        try:
            with open(users_file, 'r', encoding='utf-8') as f:
                users = json.load(f)
            print(f"✅ Users loaded: {len(users)} accounts")
        except Exception as e:
            print(f"❌ Invalid users.json: {e}")
            return False
    else:
        print(f"⚠️  Users.json will be created on app start")
    
    print("✅ Data verification complete!")
    return True


def check_dependencies():
    """Verify required Python packages"""
    print("\n🔍 Checking dependencies...")
    
    required = ['flask', 'pandas', 'numpy']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
            print(f"✅ {pkg}")
        except ImportError:
            print(f"❌ {pkg} missing")
            missing.append(pkg)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print(f"   Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies OK!")
    return True


def check_templates():
    """Verify template files exist"""
    print("\n🔍 Checking templates...")
    
    templates = [
        'templates/base.html',
        'templates/home.html',
        'templates/auth.html',
        'templates/admin.html',
        'templates/admin_login.html',
        'templates/product.html',
        'templates/cart.html',
        'templates/search.html'
    ]
    
    for tmpl in templates:
        if os.path.exists(tmpl):
            print(f"✅ {tmpl}")
        else:
            print(f"⚠️  Missing: {tmpl}")
    
    return True


def main():
    print("=" * 50)
    print("EMobiles - Startup Verification")
    print("=" * 50)
    
    ok = check_data()
    if not ok:
        sys.exit(1)
    
    ok = check_dependencies()
    if not ok:
        print("\n📦 Installing dependencies...")
        os.system("pip install -r requirements.txt")
    
    check_templates()
    
    print("\n" + "=" * 50)
    print("✅ Ready to start! Run:")
    print("   python -m flask --app app run --port 5000")
    print("=" * 50)


if __name__ == "__main__":
    main()
