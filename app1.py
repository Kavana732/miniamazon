from flask import Flask, render_template, session, redirect, url_for, request
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price INTEGER,
        description TEXT
    )
    ''')

    conn.commit()
    conn.close()

# ---------- GET PRODUCTS ----------
def get_products():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    conn.close()
    return products

# ---------- HOME ----------
@app.route('/')
def home():
    products = get_products()
    return render_template('index.html', products=products)

# ---------- ADD TO CART ----------
@app.route('/add/<int:id>')
def add_to_cart(id):
    if 'cart' not in session:
        session['cart'] = {}

    cart = session['cart']

    if str(id) in cart:
        cart[str(id)] += 1
    else:
        cart[str(id)] = 1

    session['cart'] = cart
    return redirect(url_for('home'))

# ---------- CART ----------
@app.route('/cart')
def cart():
    products = get_products()
    cart = session.get('cart', {})

    cart_items = []
    total = 0

    for product in products:
        pid = str(product[0])
        if pid in cart:
            qty = cart[pid]
            subtotal = qty * product[2]
            total += subtotal
            cart_items.append({
                'id': product[0],
                'name': product[1],
                'price': product[2],
                'qty': qty,
                'subtotal': subtotal
            })

    return render_template('cart.html', cart_items=cart_items, total=total)

# ---------- REMOVE ITEM ----------
@app.route('/remove/<int:id>')
def remove(id):
    cart = session.get('cart', {})
    cart.pop(str(id), None)
    session['cart'] = cart
    return redirect(url_for('cart'))

# ---------- CHECKOUT ----------
@app.route('/checkout')
def checkout():
    session.pop('cart', None)
    return render_template('checkout.html')

# ---------- ADMIN PANEL ----------
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        desc = request.form['description']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO products (name, price, description) VALUES (?, ?, ?)",
                       (name, price, desc))
        conn.commit()
        conn.close()

    products = get_products()
    return render_template('admin.html', products=products)

# ---------- DELETE PRODUCT ----------
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

# ---------- RUN ----------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)