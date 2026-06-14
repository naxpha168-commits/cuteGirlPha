from flask import Flask, render_template, request, redirect, url_for, make_response
from collections import defaultdict
import json  # Required to turn your cart data into a string for the cookie
import requests  # Required to send data to the Telegram API
from product import DUMMY_PRODUCTS

app = Flask(__name__, template_folder='napnha/templates', static_folder='napnha/static')

# Look! No app.secret_key configuration here anymore. Clean and simple.


# --- MANUAL JSON COOKIE HELPER FUNCTIONS ---

def get_cart_from_cookies():
    """Retrieves the cart dictionary from a plain text cookie using JSON parsing."""
    # Read the text cookie named 'cart'
    cart_cookie = request.cookies.get('cart')
    if cart_cookie:
        try:
            # Safely transform the JSON text string back into a Python dictionary
            return json.loads(cart_cookie)
        except Exception:
            return {}
    return {}


def build_cart_display_data():
    """Cross-references IDs inside cookies against your DUMMY_PRODUCTS list."""
    cart_items = []
    cart_total = 0
    current_cart = get_cart_from_cookies()

    for prod_id_str, quantity in current_cart.items():
        product = next((p for p in DUMMY_PRODUCTS if str(p["id"]) == prod_id_str), None)
        if product:
            item_total = product["price"] * quantity
            cart_total += item_total
            cart_items.append({
                "product": product,
                "quantity": quantity
            })
    return cart_items, cart_total


# --- ENDPOINTS / ROUTES ---

@app.route('/')
def index():
    cart_items, _ = build_cart_display_data()
    return render_template(
        'index.html',
        featured_products=DUMMY_PRODUCTS[:3],
        best_sellers=DUMMY_PRODUCTS[4:7],
        cart_items=cart_items
    )


@app.route('/products')
def products():
    cart_items, _ = build_cart_display_data()
    return render_template('products.html', products=DUMMY_PRODUCTS, cart_items=cart_items)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = next((p for p in DUMMY_PRODUCTS if p["id"] == product_id), None)
    if not product:
        return "Product not found", 404

    similar_products = [p for p in DUMMY_PRODUCTS if p["id"] != product_id][:3]
    cart_items, _ = build_cart_display_data()

    return render_template(
        'product_detail.html',
        product=product,
        similar_products=similar_products,
        cart_items=cart_items
    )


@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    cart = get_cart_from_cookies()
    prod_id_str = str(product_id)

    if prod_id_str in cart:
        cart[prod_id_str] += 1
    else:
        cart[prod_id_str] = 1

    # To modify browser cookies without sessions, we must use a response object explicitly
    response = redirect(url_for('cart'))
    response.set_cookie('cart', json.dumps(cart), max_age=60*60*24*7) # Lasts 7 days
    return response


@app.route('/update_cart_quantity/<int:product_id>', methods=['POST'])
def update_cart_quantity(product_id):
    action = request.form.get('action')
    cart = get_cart_from_cookies()
    prod_id_str = str(product_id)

    if prod_id_str in cart:
        if action == 'increase':
            cart[prod_id_str] += 1
        elif action == 'decrease':
            cart[prod_id_str] -= 1
            if cart[prod_id_str] <= 0:
                cart.pop(prod_id_str, None)

    response = redirect(url_for('cart'))
    response.set_cookie('cart', json.dumps(cart), max_age=60*60*24*7)
    return response


@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart = get_cart_from_cookies()
    prod_id_str = str(product_id)

    cart.pop(prod_id_str, None)

    response = redirect(url_for('cart'))
    response.set_cookie('cart', json.dumps(cart), max_age=60*60*24*7)
    return response


@app.route('/cart')
def cart():
    cart_items, cart_total = build_cart_display_data()
    return render_template('cart.html', cart_items=cart_items, cart_total=cart_total)


@app.route('/checkout', methods=['POST'])
def checkout():
    cart_items, cart_total = build_cart_display_data()

    if not cart_items:
        return redirect(url_for('cart'))

    # 1. Grab user form data from the POST body
    username = request.form.get('username')
    phone = request.form.get('phone')
    email = request.form.get('email')
    location = request.form.get('location')
    address = request.form.get('address')
    notes = request.form.get('notes', '').strip() or "None"

    # Telegram Credentials
    BOT_TOKEN = "8594831001:AAGj02Nz5wgPLPvPN13V6VpfXkQHLESHedc"
    CHAT_ID = "-1004357576848"

    # 2. Construct Markdown formatted payload message
    message = "🛍️ **NEW ORDER RECEIVED!** 🛍️\n"
    message += "=============================\n\n"

    # Customer details section
    message += "👤 **CUSTOMER DETAILS:**\n"
    message += f"📝 Name: {username}\n"
    message += f"📞 Phone: {phone}\n"
    message += f"📧 Email: {email}\n"
    message += f"📍 Region: {location}\n"
    message += f"🏠 Address: {address}\n"
    message += f"💬 Notes: {notes}\n\n"

    message += "=============================\n"
    message += "📦 **ORDERED ITEMS:**\n\n"

    total_items_count = 0
    for item in cart_items:
        prod_name = item["product"]["name"]
        prod_price = item["product"]["price"]
        qty = item["quantity"]
        subtotal = prod_price * qty
        total_items_count += qty

        message += f"🔹 **{prod_name}**\n"
        message += f"   Qty: {qty} × ${prod_price:.2f} = **${subtotal:.2f}**\n\n"

    message += "=============================\n"
    message += f"🔢 **Total Items:** {total_items_count}\n"
    message += f"💰 **Total Amount:** ${cart_total:.2f}\n"
    message += "=============================\n"
    message += "✅ *Checkout processed via Native JSON Cookie Configuration.*"

    # 3. Post to Telegram API
    telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }

    try:
        response_tg = requests.post(telegram_url, json=payload)
        if response_tg.status_code != 200:
            print(f"Telegram API Error: {response_tg.text}")
    except Exception as e:
        print(f"Failed to reach Telegram servers: {e}")

    # 4. Wipe out the client's cart text cookie to reset the interface state
    response = redirect(url_for('index'))
    response.set_cookie('cart', '', max_age=0)
    return response

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        return redirect(url_for('index'))
    cart_items, _ = build_cart_display_data()
    return render_template('login.html', cart_items=cart_items)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        return redirect(url_for('index'))
    cart_items, _ = build_cart_display_data()
    return render_template('register.html', cart_items=cart_items)


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')


if __name__ == '__main__':
    app.run(debug=True)