# EMobiles - E-Commerce Recommendation System

## ✅ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python -m flask --app app run --port 5000
```

### 3. Access the website
- **Main app**: http://localhost:5000
- **Admin panel**: http://localhost:5000/admin

---

## 🔐 Demo Credentials

**Regular User:**
- Username: `demo`
- Password: `demo123`

**Admin:**
- Username: `admin`
- Password: `admin123`

Or create a new account on the signup page.

---

## 📦 Project Structure

```
├── app.py                    ← Flask main application
├── db_manager.py            ← Database (JSON) management
├── notifications.py         ← Email & Telegram alerts
├── requirements.txt         ← Python dependencies
├── data/
│   ├── products.json        ← Products database
│   ├── users.json           ← Users database
│   └── orders.json          ← Orders database
├── templates/               ← HTML pages
├── static/
│   ├── css/                 ← Stylesheets
│   └── js/                  ← JavaScript
└── Dockerfile               ← Docker configuration
```

---

## 🚀 Features

✅ User login/signup (no interests required)  
✅ Product browsing with filters & search  
✅ Shopping cart & checkout (COD)  
✅ Order management & tracking  
✅ Admin dashboard with stats  
✅ Multi-factor recommendations (Budget, Specs, Brand, Rating, Popularity)  
✅ Telegram & Email notifications  

---

## ⚙️ Environment Setup (Optional)

Create `.env` file for email/Telegram:

```
SENDER_EMAIL=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

Without these, the app still works—notifications just won't send.

---

## 🔧 Production Deployment

Use `run.bat` (Windows) or `run.sh` (Linux/Mac):

```bash
./run.bat      # Windows
./run.sh       # Linux/Mac
```

Or with Gunicorn:
```bash
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

---

## 📝 Notes

- **Lightweight mode**: No ML model training required. Recommendations use rule-based scoring.
- **Data**: All data is stored in `data/*.json` files (JSON database).
- **Static files**: CSS/JS cached in browser—clear cache if styles don't update.

---

**Questions?** Check `app.py` for API endpoints or review templates for frontend.
