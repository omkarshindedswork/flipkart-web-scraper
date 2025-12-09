# FlipScrape – Flipkart Product Scraper with MongoDB

FlipScrape is a **full-stack web application** that allows users to search products on **Flipkart** and view real-time product details such as **price, rating, description, and direct product link**. All scraped data is automatically stored in **MongoDB Atlas** for future use.

This project is built using **Flask, BeautifulSoup, MongoDB, and a modern frontend with HTML, CSS, and JavaScript**.

---

## 📌 Key Features

- 🔍 Live Flipkart product scraping  
- 📦 Displays:
  - Product Name  
  - Price  
  - Rating  
  - Description  
  - Direct Verify Link  
- 💾 Automatic data storage in **MongoDB Atlas**
- ♻️ Avoids duplicate entries using upsert
- 🌐 REST API for searching and viewing saved products
- 💻 Advanced responsive UI
- 🇮🇳 Full support for ₹ (Indian Rupee) currency encoding
- ⚡ Fast and lightweight backend

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Web Scraping | Requests, BeautifulSoup |
| Database | MongoDB Atlas |
| API | Flask REST API |
| Environment Management | python-dotenv |

---

## 📂 Project Structure

```
flipscrape/
│
├── app.py
├── .env
├── requirements.txt
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/flipscrape.git
cd flipscrape
```

---

### 2️⃣ Install Dependencies

```bash
pip install flask flask-cors beautifulsoup4 requests pymongo python-dotenv
```

---

### 3️⃣ Setup MongoDB Atlas

Create a `.env` file in the project root and add:

```env
MONGODB_URI=mongodb+srv://USERNAME:PASSWORD@cluster0.mongodb.net/flipscrape?retryWrites=true&w=majority
```

⚠️ **Never upload your real MongoDB password to GitHub.**

---

### 4️⃣ Run the Application

```bash
python app.py
```

Open in browser:

```
http://localhost:5000
```

---

## 🔗 API Endpoints

### 🔎 Search Products

```
POST /api/search
```

**Request Body:**
```json
{
  "query": "iPhone 13",
  "max_reviews": 10
}
```

---

### 💾 View Saved Products

```
GET /api/saved
```

Returns all stored products from MongoDB.

---

## ✅ Sample Output (JSON)

```json
{
  "product_name": "Apple iPhone 13 (Starlight, 128 GB)",
  "price": "₹41,999",
  "rating": 4.6,
  "description": "128 GB ROM | 15.49 cm Display | A15 Bionic",
  "product_link": "https://www.flipkart.com/..."
}
```

---

## 🔐 Security Best Practices

- Use `.env` to store all sensitive credentials
- Never commit MongoDB credentials to GitHub
- Enable IP Whitelisting in MongoDB Atlas
- Use HTTPS when deploying publicly

---

## 🚀 Future Enhancements

- ✅ User Authentication (Login & Signup)
- ✅ Admin Dashboard
- ✅ CSV / Excel Export
- ✅ Product Sorting & Filtering
- ✅ Graphs & Analytics Dashboard
- ✅ Cloud Deployment (Render / Railway / Vercel)

---

## 🧑‍💻 Author

**Omkar Shinde**  
B.Tech – Electronics & Computer Science Engineering  
India 🇮🇳  

---

## ⭐ Support

If you like this project, please consider giving it a ⭐ on GitHub to support the work.

---

## 📜 License

This project is licensed under the **MIT License**.
