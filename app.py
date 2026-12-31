from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'demandecommerce_secret_key'

# Database connection function
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="demandecommerce_2025"
    )
    return connection

# Home page
@app.route('/')
def home():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get featured products (newest products)
    cursor.execute("SELECT * FROM products ORDER BY created_at DESC LIMIT 8")
    featured_products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    # Get personalized recommendations
    from recommendation import get_recommendation_system
    recommendation_system = get_recommendation_system()
    
    # Get personalized recommendations for logged-in users
    recommended_products = []
    if 'user_id' in session:
        recommended_products = recommendation_system.get_user_recommendations(session['user_id'], n=4)
    
    # Get popular products for all users
    popular_products = recommendation_system.get_popular_products(n=4)
    
    return render_template('home.html', 
                          featured_products=featured_products,
                          recommended_products=recommended_products,
                          popular_products=popular_products)

# User registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = 'user'  # Default role is user
        address = request.form.get('address', '')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Check if username or email already exists
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, email))
        user = cursor.fetchone()
        
        if user:
            flash('Username or email already exists!')
            return redirect(url_for('register'))
        
        # Insert new user with name and address
        cursor.execute(
            "INSERT INTO users (username, name, email, password, role, address) VALUES (%s, %s, %s, %s, %s, %s)",
            (username, name, email, password, role, address)
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

# Vendor registration
@app.route('/vendor/register', methods=['GET', 'POST'])
def vendor_register():
    if request.method == 'POST':
        username = request.form['username']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = 'vendor'
        address = request.form.get('address', '')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Check if username or email already exists
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, email))
        user = cursor.fetchone()
        
        if user:
            flash('Username or email already exists!')
            return redirect(url_for('vendor_register'))
        
        # Insert new vendor with name and address
        cursor.execute(
            "INSERT INTO users (username, name, email, password, role, address) VALUES (%s, %s, %s, %s, %s, %s)",
            (username, name, email, password, role, address)
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Vendor registration successful! Please login.')
        return redirect(url_for('vendor_login'))
    
    return render_template('vendor_register.html')

# User login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s AND role = 'user'", (email, password))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['name'] = user['name']
            session['role'] = user['role']
            session['email'] = user['email']
            session['address'] = user['address']
            flash('Login successful!')
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password!')
    
    return render_template('login.html')

# Vendor login
@app.route('/vendor/login', methods=['GET', 'POST'])
def vendor_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s AND role = 'vendor'", (email, password))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['name'] = user['name']
            session['role'] = user['role']
            session['email'] = user['email']
            session['address'] = user['address']
            flash('Vendor login successful!')
            return redirect(url_for('vendor_dashboard'))
        else:
            flash('Invalid email or password!')
    
    return render_template('vendor_login.html')

# Admin login
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s AND role = 'admin'", (email, password))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Admin login successful!')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password!')
    
    return render_template('admin_login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('home'))

# Products page
@app.route('/products')
def products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all products
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('products.html', products=products)

# Product detail page
@app.route('/product/<int:product_id>')
def product_detail(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get product details
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    
    # Get product feedback
    cursor.execute("""
        SELECT f.*, u.username 
        FROM feedback f 
        JOIN users u ON f.user_id = u.id 
        WHERE f.product_id = %s
    """, (product_id,))
    feedback = cursor.fetchall()
    
    # Variables to control feedback form display
    can_review = False
    has_purchased = False
    already_reviewed = False
    
    # Record product view for logged-in users and check if they can review
    if 'user_id' in session:
        user_id = session['user_id']
        
        # Check if user has already reviewed this product
        cursor.execute("""
            SELECT COUNT(*) as review_count
            FROM feedback
            WHERE user_id = %s AND product_id = %s
        """, (user_id, product_id))
        result = cursor.fetchone()
        already_reviewed = result and result['review_count'] > 0
        
        # Check if user has purchased this product
        cursor.execute("""
            SELECT COUNT(*) as purchase_count
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id
            WHERE o.user_id = %s AND oi.product_id = %s AND o.status = 'delivered'
        """, (user_id, product_id))
        result = cursor.fetchone()
        has_purchased = result and result['purchase_count'] > 0
        
        # User can review if they've purchased the product and haven't already reviewed it
        can_review = has_purchased and not already_reviewed
        
        # Record view
        cursor.execute("""
            SELECT * FROM product_views 
            WHERE user_id = %s AND product_id = %s
        """, (user_id, product_id))
        view = cursor.fetchone()
        
        if view:
            # Update existing view count
            cursor.execute("""
                UPDATE product_views 
                SET view_count = view_count + 1, last_viewed = NOW() 
                WHERE user_id = %s AND product_id = %s
            """, (user_id, product_id))
        else:
            # Insert new view record
            cursor.execute("""
                INSERT INTO product_views (user_id, product_id) 
                VALUES (%s, %s)
            """, (user_id, product_id))
        
        conn.commit()
    
    cursor.close()
    conn.close()
    
    if not product:
        flash('Product not found!')
        return redirect(url_for('products'))
    
    # Get product recommendations
    from recommendation import get_recommendation_system
    recommendation_system = get_recommendation_system()
    
    # Get similar products based on product features
    similar_products = recommendation_system.get_similar_products(product_id, n=4)
    
    # Get products frequently bought together with this product
    frequently_bought_together = recommendation_system.get_frequently_bought_together(product_id, n=4)
    
    # Get personalized recommendations for the user if logged in
    user_recommendations = []
    if 'user_id' in session:
        user_recommendations = recommendation_system.get_user_recommendations(session['user_id'], n=4)
    else:
        # For non-logged in users, show popular products
        user_recommendations = recommendation_system.get_popular_products(n=4)
    
    return render_template('product_detail.html', 
                          product=product, 
                          feedback=feedback, 
                          can_review=can_review, 
                          has_purchased=has_purchased, 
                          already_reviewed=already_reviewed,
                          similar_products=similar_products,
                          frequently_bought_together=frequently_bought_together,
                          recommended_products=user_recommendations)

# Add to cart
@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        flash('Please login to add items to cart!')
        return redirect(url_for('login'))
    
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Check if product exists in cart
    cursor.execute("""
        SELECT * FROM cart 
        WHERE user_id = %s AND product_id = %s
    """, (session['user_id'], product_id))
    cart_item = cursor.fetchone()
    
    if cart_item:
        # Update quantity
        cursor.execute("""
            UPDATE cart 
            SET quantity = quantity + %s 
            WHERE user_id = %s AND product_id = %s
        """, (quantity, session['user_id'], product_id))
    else:
        # Add new item to cart
        cursor.execute("""
            INSERT INTO cart (user_id, product_id, quantity) 
            VALUES (%s, %s, %s)
        """, (session['user_id'], product_id, quantity))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Product added to cart!')
    return redirect(url_for('cart'))

# Cart page
@app.route('/cart')
def cart():
    if 'user_id' not in session:
        flash('Please login to view your cart!')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get cart items with product details
    cursor.execute("""
        SELECT c.*, p.name, p.price, p.image_url 
        FROM cart c 
        JOIN products p ON c.product_id = p.id 
        WHERE c.user_id = %s
    """, (session['user_id'],))
    cart_items = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    # Calculate total
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    
    return render_template('cart.html', cart_items=cart_items, total=total)

# Update cart
@app.route('/update_cart', methods=['POST'])
def update_cart():
    if 'user_id' not in session:
        flash('Please login to update your cart!')
        return redirect(url_for('login'))
    
    cart_id = request.form['cart_id']
    quantity = int(request.form['quantity'])
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if quantity > 0:
        cursor.execute("UPDATE cart SET quantity = %s WHERE id = %s AND user_id = %s", 
                      (quantity, cart_id, session['user_id']))
    else:
        cursor.execute("DELETE FROM cart WHERE id = %s AND user_id = %s", 
                      (cart_id, session['user_id']))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Cart updated!')
    return redirect(url_for('cart'))

# Remove from cart
@app.route('/remove_from_cart/<int:cart_id>')
def remove_from_cart(cart_id):
    if 'user_id' not in session:
        flash('Please login to remove items from cart!')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("DELETE FROM cart WHERE id = %s AND user_id = %s", 
                  (cart_id, session['user_id']))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Item removed from cart!')
    return redirect(url_for('cart'))

# Checkout page
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        flash('Please login to checkout!')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get cart items with product details
    cursor.execute("""
        SELECT c.*, p.name, p.price, p.image_url 
        FROM cart c 
        JOIN products p ON c.product_id = p.id 
        WHERE c.user_id = %s
    """, (session['user_id'],))
    cart_items = cursor.fetchall()
    
    # Calculate total
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    
    if request.method == 'POST':
        # Create order
        cursor.execute("""
            INSERT INTO orders (user_id, total_amount) 
            VALUES (%s, %s)
        """, (session['user_id'], total))
        
        order_id = cursor.lastrowid
        
        # Add order items
        for item in cart_items:
            cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, price) 
                VALUES (%s, %s, %s, %s)
            """, (order_id, item['product_id'], item['quantity'], item['price']))
            
            # Update product stock
            cursor.execute("""
                UPDATE products 
                SET stock = stock - %s 
                WHERE id = %s
            """, (item['quantity'], item['product_id']))
        
        # Clear cart
        cursor.execute("DELETE FROM cart WHERE user_id = %s", (session['user_id'],))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Order placed successfully!')
        return redirect(url_for('orders'))
    
    cursor.close()
    conn.close()
    
    return render_template('checkout.html', cart_items=cart_items, total=total)

# Orders page
@app.route('/orders')
def orders():
    if 'user_id' not in session:
        flash('Please login to view your orders!')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get user orders
    cursor.execute("""
        SELECT * FROM orders 
        WHERE user_id = %s 
        ORDER BY created_at DESC
    """, (session['user_id'],))
    user_orders = cursor.fetchall()
    
    # Get order items for each order
    for order in user_orders:
        cursor.execute("""
            SELECT oi.*, p.name, p.image_url 
            FROM order_items oi 
            JOIN products p ON oi.product_id = p.id 
            WHERE oi.order_id = %s
        """, (order['id'],))
        order['order_items'] = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('orders.html', orders=user_orders)

# Add feedback
@app.route('/add_feedback', methods=['POST'])
def add_feedback():
    if 'user_id' not in session:
        flash('Please login to add feedback!')
        return redirect(url_for('login'))
    
    product_id = request.form['product_id']
    rating = request.form['rating']
    comment = request.form['comment']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Check if user has purchased this product
    cursor.execute("""
        SELECT COUNT(*) as purchase_count
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        WHERE o.user_id = %s AND oi.product_id = %s AND o.status = 'delivered'
    """, (session['user_id'], product_id))
    
    result = cursor.fetchone()
    
    if not result or result['purchase_count'] == 0:
        flash('You can only review products you have purchased!')
        cursor.close()
        conn.close()
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Check if user has already submitted feedback for this product
    cursor.execute("""
        SELECT COUNT(*) as feedback_count
        FROM feedback
        WHERE user_id = %s AND product_id = %s
    """, (session['user_id'], product_id))
    
    result = cursor.fetchone()
    
    if result and result['feedback_count'] > 0:
        flash('You have already submitted feedback for this product!')
        cursor.close()
        conn.close()
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Insert feedback
    cursor.execute("""
        INSERT INTO feedback (user_id, product_id, rating, comment) 
        VALUES (%s, %s, %s, %s)
    """, (session['user_id'], product_id, rating, comment))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Feedback submitted successfully!')
    return redirect(url_for('product_detail', product_id=product_id))

# Vendor dashboard
@app.route('/vendor/dashboard')
def vendor_dashboard():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    vendor_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get total products count
    cursor.execute("SELECT COUNT(*) as total_products FROM products WHERE vendor_id = %s", (vendor_id,))
    total_products = cursor.fetchone()['total_products']
    
    # Get total orders count
    cursor.execute("""
        SELECT COUNT(DISTINCT o.id) as total_orders 
        FROM orders o 
        JOIN order_items oi ON o.id = oi.order_id 
        JOIN products p ON oi.product_id = p.id 
        WHERE p.vendor_id = %s
    """, (vendor_id,))
    total_orders = cursor.fetchone()['total_orders']
    
    # Get total feedback count
    cursor.execute("""
        SELECT COUNT(*) as total_feedback 
        FROM feedback f 
        JOIN products p ON f.product_id = p.id 
        WHERE p.vendor_id = %s
    """, (vendor_id,))
    total_feedback = cursor.fetchone()['total_feedback']
    
    # Get total revenue
    cursor.execute("""
        SELECT SUM(oi.price * oi.quantity) as total_revenue 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE p.vendor_id = %s
    """, (vendor_id,))
    result = cursor.fetchone()
    total_revenue = result['total_revenue'] if result['total_revenue'] is not None else 0
    
    cursor.close()
    conn.close()
    
    return render_template('vendor_dashboard.html', 
                          total_products=total_products,
                          total_orders=total_orders,
                          total_feedback=total_feedback,
                          total_revenue=total_revenue)

# Vendor products
@app.route('/vendor/products')
def vendor_products():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT * FROM products 
        WHERE vendor_id = %s
    """, (session['user_id'],))
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('vendor_products.html', products=products)

# Add product
@app.route('/vendor/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        stock = request.form['stock']
        category = request.form['category']
        image_url = request.form['image_url']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            INSERT INTO products (vendor_id, name, description, price, stock, category, image_url) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (session['user_id'], name, description, price, stock, category, image_url))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Product added successfully!')
        return redirect(url_for('vendor_products'))
    
    return render_template('add_product.html')

# Edit product
@app.route('/vendor/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT * FROM products 
        WHERE id = %s AND vendor_id = %s
    """, (product_id, session['user_id']))
    product = cursor.fetchone()
    
    if not product:
        cursor.close()
        conn.close()
        flash('Product not found or you do not have permission to edit it!')
        return redirect(url_for('vendor_products'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        stock = request.form['stock']
        category = request.form['category']
        image_url = request.form['image_url']
        
        cursor.execute("""
            UPDATE products 
            SET name = %s, description = %s, price = %s, stock = %s, category = %s, image_url = %s 
            WHERE id = %s AND vendor_id = %s
        """, (name, description, price, stock, category, image_url, product_id, session['user_id']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Product updated successfully!')
        return redirect(url_for('vendor_products'))
    
    cursor.close()
    conn.close()
    
    return render_template('edit_product.html', product=product)

# Delete product
@app.route('/vendor/delete_product/<int:product_id>')
def delete_product(product_id):
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        DELETE FROM products 
        WHERE id = %s AND vendor_id = %s
    """, (product_id, session['user_id']))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Product deleted successfully!')
    return redirect(url_for('vendor_products'))

# Vendor orders
@app.route('/vendor/orders')
def vendor_orders():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT o.*, u.username 
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        WHERE o.id IN (
            SELECT DISTINCT oi.order_id 
            FROM order_items oi 
            JOIN products p ON oi.product_id = p.id 
            WHERE p.vendor_id = %s
        )
        ORDER BY o.created_at DESC
    """, (session['user_id'],))
    vendor_orders_list = cursor.fetchall()
    
    # Get order items for each order
    for order in vendor_orders_list:
        cursor.execute("""
            SELECT oi.*, p.name, p.image_url 
            FROM order_items oi 
            JOIN products p ON oi.product_id = p.id 
            WHERE oi.order_id = %s AND p.vendor_id = %s
        """, (order['id'], session['user_id']))
        order['order_items'] = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('vendor_orders.html', orders=vendor_orders_list)

# Vendor feedback
@app.route('/vendor/feedback')
def vendor_feedback():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT f.*, p.name as product_name, u.username 
        FROM feedback f 
        JOIN products p ON f.product_id = p.id 
        JOIN users u ON f.user_id = u.id 
        WHERE p.vendor_id = %s
        ORDER BY f.created_at DESC
    """, (session['user_id'],))
    feedback = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('vendor_feedback.html', feedback=feedback)

# Update order status
@app.route('/vendor/update_order_status', methods=['POST'])
def update_order_status():
    if 'user_id' not in session or session['role'] != 'vendor':
        flash('Please login as a vendor!')
        return redirect(url_for('vendor_login'))
    
    order_id = request.form['order_id']
    status = request.form['status']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)  # Use dictionary cursor
    
    # Verify that the order contains products from this vendor
    cursor.execute("""
        SELECT COUNT(*) as count
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE oi.order_id = %s AND p.vendor_id = %s
    """, (order_id, session['user_id']))
    
    result = cursor.fetchone()
    
    if result and result['count'] > 0:
        # Update the order status
        cursor.execute("""
            UPDATE orders 
            SET status = %s 
            WHERE id = %s
        """, (status, order_id))
        
        conn.commit()
        flash('Order status updated successfully!')
    else:
        flash('You do not have permission to update this order!')
    
    cursor.close()
    conn.close()
    
    return redirect(url_for('vendor_orders'))

# Admin dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get counts for dashboard
    cursor.execute("SELECT COUNT(*) as user_count FROM users WHERE role = 'user'")
    user_count = cursor.fetchone()['user_count']
    
    cursor.execute("SELECT COUNT(*) as vendor_count FROM users WHERE role = 'vendor'")
    vendor_count = cursor.fetchone()['vendor_count']
    
    cursor.execute("SELECT COUNT(*) as product_count FROM products")
    product_count = cursor.fetchone()['product_count']
    
    cursor.execute("SELECT COUNT(*) as order_count FROM orders")
    order_count = cursor.fetchone()['order_count']
    
    # Get recent orders for dashboard
    cursor.execute("""
        SELECT o.*, u.username 
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        ORDER BY o.created_at DESC 
        LIMIT 5
    """)
    recent_orders = cursor.fetchall()
    
    # Get recent feedback for dashboard
    cursor.execute("""
        SELECT f.*, u.username, p.name as product_name 
        FROM feedback f 
        JOIN users u ON f.user_id = u.id 
        JOIN products p ON f.product_id = p.id 
        ORDER BY f.created_at DESC 
        LIMIT 3
    """)
    recent_feedback = cursor.fetchall()
    
    # Get sales data for chart
    cursor.execute("""
        SELECT DATE_FORMAT(created_at, '%b') as month, 
               SUM(total_amount) as total 
        FROM orders 
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 12 MONTH) 
        GROUP BY DATE_FORMAT(created_at, '%b'), MONTH(created_at) 
        ORDER BY MONTH(created_at)
    """)
    sales_data = cursor.fetchall()
    
    # Format sales data for chart
    months = []
    totals = []
    for data in sales_data:
        months.append(data['month'])
        totals.append(float(data['total']))
    
    # If no sales data, get all months with zero values
    if not months:
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        totals = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    
    # Get category data for chart
    cursor.execute("""
        SELECT p.category, COUNT(*) as count 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        GROUP BY p.category 
        ORDER BY count DESC 
        LIMIT 5
    """)
    category_data = cursor.fetchall()
    
    # Format category data for chart
    categories = []
    counts = []
    for data in category_data:
        categories.append(data['category'])
        counts.append(data['count'])
    
    # If no category data, get categories from products table with zero counts
    if not categories:
        cursor.execute("""
            SELECT DISTINCT category FROM products LIMIT 5
        """)
        category_results = cursor.fetchall()
        categories = [cat['category'] for cat in category_results] if category_results else ['No Categories']
        counts = [0] * len(categories)
    
    cursor.close()
    conn.close()
    
    return render_template('admin_dashboard.html', 
                          user_count=user_count, 
                          vendor_count=vendor_count, 
                          product_count=product_count, 
                          order_count=order_count,
                          recent_orders=recent_orders,
                          recent_feedback=recent_feedback,
                          months=months,
                          totals=totals,
                          categories=categories,
                          counts=counts)

# Admin users
@app.route('/admin/users')
def admin_users():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    search = request.args.get('search', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if search:
        cursor.execute("""
            SELECT * FROM users 
            WHERE role = 'user' AND (username LIKE %s OR email LIKE %s)
            ORDER BY created_at DESC
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("""
            SELECT * FROM users 
            WHERE role = 'user' 
            ORDER BY created_at DESC
        """)
    
    users = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_users.html', users=users, search=search)

# Admin delete user
@app.route('/admin/delete_user/<int:user_id>')
def admin_delete_user(user_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Delete user's cart items
    cursor.execute("DELETE FROM cart WHERE user_id = %s", (user_id,))
    
    # Delete user's feedback
    cursor.execute("DELETE FROM feedback WHERE user_id = %s", (user_id,))
    
    # Delete user's product views
    cursor.execute("DELETE FROM product_views WHERE user_id = %s", (user_id,))
    
    # Delete user's order items and orders
    cursor.execute("SELECT id FROM orders WHERE user_id = %s", (user_id,))
    orders = cursor.fetchall()
    
    for order in orders:
        cursor.execute("DELETE FROM order_items WHERE order_id = %s", (order['id'],))
    
    cursor.execute("DELETE FROM orders WHERE user_id = %s", (user_id,))
    
    # Finally delete the user
    cursor.execute("DELETE FROM users WHERE id = %s AND role = 'user'", (user_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('User has been deleted successfully!')
    return redirect(url_for('admin_users'))

# Admin vendors
@app.route('/admin/vendors')
def admin_vendors():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    search = request.args.get('search', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if search:
        cursor.execute("""
            SELECT u.*, COUNT(p.id) as product_count 
            FROM users u 
            LEFT JOIN products p ON u.id = p.vendor_id 
            WHERE u.role = 'vendor' AND (u.username LIKE %s OR u.email LIKE %s) 
            GROUP BY u.id 
            ORDER BY u.created_at DESC
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("""
            SELECT u.*, COUNT(p.id) as product_count 
            FROM users u 
            LEFT JOIN products p ON u.id = p.vendor_id 
            WHERE u.role = 'vendor' 
            GROUP BY u.id 
            ORDER BY u.created_at DESC
        """)
    
    vendors = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_vendors.html', vendors=vendors, search=search)

# Admin delete vendor
@app.route('/admin/delete_vendor/<int:vendor_id>')
def admin_delete_vendor(vendor_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all products by this vendor
    cursor.execute("SELECT id FROM products WHERE vendor_id = %s", (vendor_id,))
    products = cursor.fetchall()
    
    for product in products:
        product_id = product['id']
        
        # Delete product from cart
        cursor.execute("DELETE FROM cart WHERE product_id = %s", (product_id,))
        
        # Delete product feedback
        cursor.execute("DELETE FROM feedback WHERE product_id = %s", (product_id,))
        
        # Delete product views
        cursor.execute("DELETE FROM product_views WHERE product_id = %s", (product_id,))
        
        # Delete product from order items
        cursor.execute("DELETE FROM order_items WHERE product_id = %s", (product_id,))
    
    # Delete all products by this vendor
    cursor.execute("DELETE FROM products WHERE vendor_id = %s", (vendor_id,))
    
    # Finally delete the vendor
    cursor.execute("DELETE FROM users WHERE id = %s AND role = 'vendor'", (vendor_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Vendor and all associated products have been deleted successfully!')
    return redirect(url_for('admin_vendors'))

# Admin products
@app.route('/admin/products')
def admin_products():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all categories for filter dropdown
    cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != ''")
    categories = [row['category'] for row in cursor.fetchall()]
    
    # Build query based on filters
    query = """
        SELECT p.*, u.username as vendor_name 
        FROM products p 
        JOIN users u ON p.vendor_id = u.id 
        WHERE 1=1
    """
    params = []
    
    if search:
        query += " AND (p.name LIKE %s OR p.category LIKE %s)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    if category:
        query += " AND p.category = %s"
        params.append(category)
    
    query += " ORDER BY p.created_at DESC"
    
    cursor.execute(query, params)
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_products.html', 
                          products=products, 
                          categories=categories, 
                          search=search, 
                          category=category)

# Admin delete product
@app.route('/admin/delete_product/<int:product_id>')
def admin_delete_product(product_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Delete product from cart
    cursor.execute("DELETE FROM cart WHERE product_id = %s", (product_id,))
    
    # Delete product feedback
    cursor.execute("DELETE FROM feedback WHERE product_id = %s", (product_id,))
    
    # Delete product views
    cursor.execute("DELETE FROM product_views WHERE product_id = %s", (product_id,))
    
    # Delete product from order items
    cursor.execute("DELETE FROM order_items WHERE product_id = %s", (product_id,))
    
    # Finally delete the product
    cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Product has been deleted successfully!')
    return redirect(url_for('admin_products'))

# Admin orders
@app.route('/admin/orders')
def admin_orders():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get order status counts
    cursor.execute("SELECT COUNT(*) as count FROM orders WHERE status = 'pending'")
    pending_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM orders WHERE status = 'processing'")
    processing_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM orders WHERE status = 'shipped'")
    shipped_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM orders WHERE status = 'delivered'")
    delivered_count = cursor.fetchone()['count']
    
    # Build query based on filters
    query = """
        SELECT o.*, u.username, u.email, u.address 
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        WHERE 1=1
    """
    params = []
    
    if search:
        query += " AND (o.id LIKE %s OR u.username LIKE %s)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    if status:
        query += " AND o.status = %s"
        params.append(status)
    
    query += " ORDER BY o.created_at DESC"
    
    cursor.execute(query, params)
    orders = cursor.fetchall()
    
    # Get order items for each order
    for order in orders:
        cursor.execute("""
            SELECT oi.*, p.name as product_name 
            FROM order_items oi 
            JOIN products p ON oi.product_id = p.id 
            WHERE oi.order_id = %s
        """, (order['id'],))
        order['items'] = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_orders.html', 
                          orders=orders, 
                          pending_count=pending_count,
                          processing_count=processing_count,
                          shipped_count=shipped_count,
                          delivered_count=delivered_count,
                          search=search,
                          status=status)

# Admin update order status
@app.route('/admin/update_order_status/<int:order_id>', methods=['POST'])
def admin_update_order_status(order_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    status = request.form['status']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("UPDATE orders SET status = %s WHERE id = %s", (status, order_id))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash(f'Order status has been updated to {status}!')
    return redirect(url_for('admin_orders'))

# Admin feedback
@app.route('/admin/feedback')
def admin_feedback():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    search = request.args.get('search', '')
    rating = request.args.get('rating', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Build query based on filters
    query = """
        SELECT f.*, u.username, p.name as product_name 
        FROM feedback f 
        JOIN users u ON f.user_id = u.id 
        JOIN products p ON f.product_id = p.id 
        WHERE 1=1
    """
    params = []
    
    if search:
        query += " AND (p.name LIKE %s OR u.username LIKE %s)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    if rating:
        query += " AND f.rating = %s"
        params.append(int(rating))
    
    query += " ORDER BY f.created_at DESC"
    
    cursor.execute(query, params)
    feedback = cursor.fetchall()
    
    # Calculate average rating
    cursor.execute("SELECT AVG(rating) as avg_rating FROM feedback")
    result = cursor.fetchone()
    avg_rating = result['avg_rating'] if result['avg_rating'] else 0
    
    # Calculate rating distribution
    cursor.execute("""
        SELECT rating, COUNT(*) as count, 
               (COUNT(*) * 100 / (SELECT COUNT(*) FROM feedback)) as percentage 
        FROM feedback 
        GROUP BY rating 
        ORDER BY rating DESC
    """)
    ratings = cursor.fetchall()
    
    rating_distribution = {}
    for r in ratings:
        rating_distribution[r['rating']] = round(float(r['percentage']))
    
    cursor.close()
    conn.close()
    
    return render_template('admin_feedback.html', 
                          feedback=feedback, 
                          avg_rating=avg_rating,
                          rating_distribution=rating_distribution,
                          search=search,
                          rating=rating)

# Admin delete feedback
@app.route('/admin/delete_feedback/<int:feedback_id>')
def admin_delete_feedback(feedback_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("DELETE FROM feedback WHERE id = %s", (feedback_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Feedback has been deleted successfully!')
    return redirect(url_for('admin_feedback'))

# Admin reports
@app.route('/admin/reports')
def admin_reports():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Please login as an admin!')
        return redirect(url_for('admin_login'))
    
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Build date filter condition
    date_condition = ""
    params = []
    
    if start_date and end_date:
        date_condition = " WHERE o.created_at BETWEEN %s AND %s"
        params = [start_date, end_date]
    elif start_date:
        date_condition = " WHERE o.created_at >= %s"
        params = [start_date]
    elif end_date:
        date_condition = " WHERE o.created_at <= %s"
        params = [end_date]
    
    # Get total sales
    cursor.execute(f"SELECT SUM(total_amount) as total FROM orders o{date_condition}", params)
    result = cursor.fetchone()
    total_sales = result['total'] if result['total'] else 0
    
    # Get total orders
    cursor.execute(f"SELECT COUNT(*) as count FROM orders o{date_condition}", params)
    total_orders = cursor.fetchone()['count']
    
    # Get average order value
    avg_order_value = round(float(total_sales) / total_orders, 2) if total_orders > 0 else 0
    
    # Get new customers (users who made their first order in the period)
    if date_condition:
        cursor.execute(f"""
            SELECT COUNT(DISTINCT o.user_id) as count 
            FROM orders o 
            WHERE o.id IN (
                SELECT MIN(id) FROM orders GROUP BY user_id
            ) {date_condition.replace('WHERE', 'AND')}
        """, params)
    else:
        cursor.execute("""
            SELECT COUNT(DISTINCT o.user_id) as count 
            FROM orders o 
            WHERE o.id IN (
                SELECT MIN(id) FROM orders GROUP BY user_id
            )
        """)
    new_customers = cursor.fetchone()['count']
    
    # Get sales trend data
    if date_condition:
        cursor.execute(f"""
            SELECT DATE_FORMAT(o.created_at, '%Y-%m-%d') as date, 
                   SUM(o.total_amount) as total 
            FROM orders o 
            {date_condition} 
            GROUP BY DATE_FORMAT(o.created_at, '%Y-%m-%d') 
            ORDER BY date
        """, params)
    else:
        cursor.execute("""
            SELECT DATE_FORMAT(created_at, '%Y-%m-%d') as date, 
                   SUM(total_amount) as total 
            FROM orders 
            GROUP BY DATE_FORMAT(created_at, '%Y-%m-%d') 
            ORDER BY date 
            LIMIT 30
        """)
    
    sales_trend = cursor.fetchall()
    
    time_labels = [item['date'] for item in sales_trend]
    sales_data = [float(item['total']) for item in sales_trend]
    
    # If no sales data, get the last 7 days with zero values
    if not time_labels:
        cursor.execute("""
            SELECT DATE_FORMAT(DATE_SUB(CURDATE(), INTERVAL n DAY), '%Y-%m-%d') as date
            FROM (
                SELECT 0 as n UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 
                UNION SELECT 4 UNION SELECT 5 UNION SELECT 6
            ) as numbers
            ORDER BY date
        """)
        date_results = cursor.fetchall()
        time_labels = [item['date'] for item in date_results]
        sales_data = [0] * len(time_labels)
    
    # Get sales by category
    if date_condition:
        cursor.execute(f"""
            SELECT p.category, SUM(oi.price * oi.quantity) as total 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            {date_condition} 
            GROUP BY p.category 
            ORDER BY total DESC 
            LIMIT 6
        """, params)
    else:
        cursor.execute("""
            SELECT p.category, SUM(oi.price * oi.quantity) as total 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            GROUP BY p.category 
            ORDER BY total DESC 
            LIMIT 6
        """)
    
    category_sales = cursor.fetchall()
    
    category_labels = [item['category'] for item in category_sales]
    category_data = [float(item['total']) for item in category_sales]
    
    # If no category data, get categories from products table with zero values
    if not category_labels:
        cursor.execute("""
            SELECT DISTINCT category FROM products LIMIT 6
        """)
        category_results = cursor.fetchall()
        category_labels = [cat['category'] for cat in category_results] if category_results else ['No Categories']
        category_data = [0] * len(category_labels)
    
    # Get top selling products
    if date_condition:
        cursor.execute(f"""
            SELECT p.name, p.category, 
                   SUM(oi.quantity) as units_sold, 
                   SUM(oi.price * oi.quantity) as revenue 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            {date_condition} 
            GROUP BY p.id 
            ORDER BY units_sold DESC 
            LIMIT 5
        """, params)
    else:
        cursor.execute("""
            SELECT p.name, p.category, 
                   SUM(oi.quantity) as units_sold, 
                   SUM(oi.price * oi.quantity) as revenue 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            GROUP BY p.id 
            ORDER BY units_sold DESC 
            LIMIT 5
        """)
    
    top_products = cursor.fetchall()
    
    # Get top vendors
    if date_condition:
        cursor.execute(f"""
            SELECT u.username as name, 
                   COUNT(DISTINCT p.id) as product_count, 
                   COUNT(DISTINCT o.id) as order_count, 
                   SUM(oi.price * oi.quantity) as revenue 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            JOIN users u ON p.vendor_id = u.id 
            {date_condition} 
            GROUP BY u.id 
            ORDER BY revenue DESC 
            LIMIT 5
        """, params)
    else:
        cursor.execute("""
            SELECT u.username as name, 
                   COUNT(DISTINCT p.id) as product_count, 
                   COUNT(DISTINCT o.id) as order_count, 
                   SUM(oi.price * oi.quantity) as revenue 
            FROM order_items oi 
            JOIN orders o ON oi.order_id = o.id 
            JOIN products p ON oi.product_id = p.id 
            JOIN users u ON p.vendor_id = u.id 
            GROUP BY u.id 
            ORDER BY revenue DESC 
            LIMIT 5
        """)
    
    top_vendors = cursor.fetchall()
    
    # Get most viewed products
    cursor.execute("""
        SELECT p.name, p.category, 
               SUM(pv.view_count) as views, 
               COUNT(DISTINCT o.id) as orders,
               (COUNT(DISTINCT o.id) * 100 / SUM(pv.view_count)) as conversion_rate
        FROM product_views pv 
        JOIN products p ON pv.product_id = p.id 
        LEFT JOIN order_items oi ON pv.product_id = oi.product_id 
        LEFT JOIN orders o ON oi.order_id = o.id 
        GROUP BY p.id 
        HAVING views > 0
        ORDER BY views DESC 
        LIMIT 5
    """)
    
    most_viewed_products = cursor.fetchall()
    
    # Get rating distribution for satisfaction chart
    cursor.execute("""
        SELECT rating, COUNT(*) as count 
        FROM feedback 
        GROUP BY rating 
        ORDER BY rating
    """)
    
    ratings = cursor.fetchall()
    
    # Initialize with zeros for all 5 star ratings
    rating_data = [0, 0, 0, 0, 0]  # Values for 1-5 stars
    
    # Fill in actual data where available
    for r in ratings:
        if 1 <= r['rating'] <= 5:
            rating_data[r['rating']-1] = r['count']
    
    cursor.close()
    conn.close()
    
    return render_template('admin_reports.html',
                          total_sales=total_sales,
                          total_orders=total_orders,
                          avg_order_value=avg_order_value,
                          new_customers=new_customers,
                          time_labels=time_labels,
                          sales_data=sales_data,
                          category_labels=category_labels,
                          category_data=category_data,
                          top_products=top_products,
                          top_vendors=top_vendors,
                          most_viewed_products=most_viewed_products,
                          rating_data=rating_data,
                          start_date=start_date,
                          end_date=end_date)



if __name__ == '__main__':
    app.run(debug=True)