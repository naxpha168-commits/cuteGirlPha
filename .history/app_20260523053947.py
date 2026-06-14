from flask import Flask, render_template, request, redirect, url_for
# Import the dummy data structures from your product.py file
from product import DUMMY_PRODUCTS, DUMMY_CART

app = Flask(__name__, template_folder='napnha/templates', static_folder='napnha/static')

def get_cart_total():
    return sum(item["product"]["price"] * item["quantity"] for item in DUMMY_CART)

@app.route('/')
def index():
    return render_template(
        'index.html', 
        featured_products=DUMMY_PRODUCTS[:3], 
        best_sellers=DUMMY_PRODUCTS[4:7],
        cart_items=DUMMY_CART
    )

@app.route('/products')
def products():
    return render_template('products.html', products=DUMMY_PRODUCTS, cart_items=DUMMY_CART)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = next((p for p in DUMMY_PRODUCTS if p["id"] == product_id), None)
    if not product:
        return "Product not found", 404

    # Get similar products (all products except the current one)
    # You can slice it with [:3] if you only want to display up to 3 items
    similar_products = [p for p in DUMMY_PRODUCTS if p["id"] != product_id][:3]

    return render_template(
        'product_detail.html',
        product=product,
        similar_products=similar_products,  # <-- Added this
        cart_items=DUMMY_CART
    )

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    # Quick dummy implementation to actually add items dynamically
    product = next((p for p in DUMMY_PRODUCTS if p["id"] == product_id), None)
    if product:
        # Check if product already in cart
        cart_item = next((item for item in DUMMY_CART if item["product"]["id"] == product_id), None)
        if cart_item:
            cart_item["quantity"] += 1
        else:
            DUMMY_CART.append({"product": product, "quantity": 1})
    return redirect(url_for('cart'))

@app.route('/update_cart_quantity/<int:product_id>', methods=['POST'])
def update_cart_quantity(product_id):
    action = request.form.get('action') # 'increase' or 'decrease'
    cart_item = next((item for item in DUMMY_CART if item["product"]["id"] == product_id), None)
    if cart_item:
        if action == 'increase':
            cart_item["quantity"] += 1
        elif action == 'decrease':
            cart_item["quantity"] -= 1
            if cart_item["quantity"] <= 0:
                DUMMY_CART.remove(cart_item)
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart_item = next((item for item in DUMMY_CART if item["product"]["id"] == product_id), None)
    if cart_item:
        DUMMY_CART.remove(cart_item)
    return redirect(url_for('cart'))


@app.route('/cart')
def cart():
    return render_template('cart.html', cart_items=DUMMY_CART, cart_total=get_cart_total())

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        # Clear the cart upon successful "checkout"
        DUMMY_CART.clear()
        return redirect(url_for('index'))
    return render_template('checkout.html', cart_items=DUMMY_CART, cart_total=get_cart_total())

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        return redirect(url_for('index'))
    return render_template('login.html', cart_items=DUMMY_CART)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        return redirect(url_for('index'))
    return render_template('register.html', cart_items=DUMMY_CART)

if __name__ == '__main__':
    app.run(debug=True)