from flask import Flask, render_template, request, redirect, url_for, session
import requests
from datetime import datetime
import math

app = Flask(__name__)
app.secret_key = "secret_uas_flask"

API = "https://dummyjson.com/products"
USD_TO_IDR = 15500

def rupiah(angka):
    return f"Rp {int(angka * USD_TO_IDR):,}".replace(",", ".")

@app.before_request
def init_cart():
    if "cart" not in session:
        session["cart"] = {}

# ================= HOME =================
@app.route("/")
def index():
    search = request.args.get("search", "").lower()
    category = request.args.get("category", "")
    page = int(request.args.get("page", 1))
    per_page = 12

    products = requests.get(API).json()["products"]

    if category:
        products = [p for p in products if p["category"] == category]

    if search:
        products = [p for p in products if search in p["title"].lower()]

    categories = sorted(set(p["category"] for p in requests.get(API).json()["products"]))

    total_products = len(products)
    total_pages = math.ceil(total_products / per_page)
    start = (page - 1) * per_page
    end = start + per_page

    return render_template(
        "index.html",
        products=products[start:end],
        categories=categories,
        current_page=page,
        total_pages=total_pages,
        rupiah=rupiah,
        search_val=search,
        selected_category=category
    )

# ================= DETAIL =================
@app.route("/product/<int:id>")
def detail(id):
    product = requests.get(f"{API}/{id}").json()
    return render_template("detail.html", product=product, rupiah=rupiah)

# ================= CART =================
@app.route("/add-to-cart/<int:id>")
def add_to_cart(id):
    product = requests.get(f"{API}/{id}").json()
    cart = session["cart"]
    if str(id) in cart:
        cart[str(id)]["qty"] += 1
    else:
        cart[str(id)] = {
            "id": id,
            "title": product["title"],
            "price": product["price"],
            "qty": 1,
            "image": product["thumbnail"]
        }
    session.modified = True
    return redirect(url_for("cart"))

@app.route("/cart")
def cart():
    cart = session["cart"]
    subtotal = sum(item["price"] * item["qty"] for item in cart.values())

    if subtotal == 0:
        shipping = 0
        shipping_label = "Gratis Ongkir!"
    elif subtotal * USD_TO_IDR > 500_000:
        shipping = 0
        shipping_label = "Gratis Ongkir!"
    else:
        shipping = sum(item["qty"] * 5 for item in cart.values())  # 5 USD per item
        shipping_label = rupiah(shipping)

    tax = subtotal * 0.10
    total = subtotal + tax + shipping

    return render_template(
        "cart.html",
        cart=cart,
        subtotal=subtotal,
        tax=tax,
        shipping=shipping,
        shipping_label=shipping_label,
        total=total,
        rupiah=rupiah
    )

@app.route("/remove/<id>")
def remove(id):
    session["cart"].pop(id, None)
    session.modified = True
    return redirect(url_for("cart"))

# ================= CHECKOUT =================
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session["cart"]
    if not cart:
        return redirect(url_for("index"))

    if request.method == "POST":
        subtotal = sum(i["price"] * i["qty"] for i in cart.values())
        tax = subtotal * 0.10

        if subtotal * USD_TO_IDR > 500_000 or subtotal == 0:
            shipping = 0
            shipping_label = "Gratis Ongkir!"
        else:
            shipping = sum(i["qty"] * 5 for i in cart.values())
            shipping_label = rupiah(shipping)

        total = subtotal + tax + shipping

        order = {
            "id": f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "name": request.form["name"],
            "email": request.form["email"],
            "address": request.form["address"],
            "cart_items": cart,
            "subtotal": subtotal,
            "tax": tax,
            "shipping": shipping,
            "total": total,
            "date": datetime.now().strftime("%d-%m-%Y %H:%M")
        }

        session["order"] = order
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("order_confirmation"))

    subtotal = sum(i["price"] * i["qty"] for i in cart.values())
    tax = subtotal * 0.10
    if subtotal * USD_TO_IDR > 500_000 or subtotal == 0:
        shipping = 0
        shipping_label = "Gratis Ongkir!"
    else:
        shipping = sum(i["qty"] * 5 for i in cart.values())
        shipping_label = rupiah(shipping)

    total = subtotal + tax + shipping

    return render_template(
        "checkout.html",
        cart=cart,
        subtotal=subtotal,
        tax=tax,
        shipping=shipping,
        shipping_label=shipping_label,
        total=total,
        rupiah=rupiah
    )

# ================= ORDER CONFIRMATION =================
@app.route("/order-confirmation")
def order_confirmation():
    order = session.get("order")
    if not order:
        return redirect(url_for("index"))

    if order["subtotal"] * USD_TO_IDR > 500_000 or order["subtotal"] == 0:
        shipping_label = "Gratis Ongkir!"
    else:
        shipping_label = rupiah(order["shipping"])

    return render_template(
        "order_confirmation.html",
        order=order,
        rupiah=rupiah,
        shipping_label=shipping_label
    )

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
