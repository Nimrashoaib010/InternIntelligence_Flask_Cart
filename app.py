# from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
# from flask_sqlalchemy import SQLAlchemy
# from werkzeug.security import generate_password_hash, check_password_hash
# from werkzeug.utils import secure_filename
# import stripe
# from datetime import datetime
# import os

# app = Flask(__name__)
# app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# # Configure Stripe (test mode)
# app.config['STRIPE_PUBLIC_KEY'] = 'pk_test_your_public_key_here'
# app.config['STRIPE_SECRET_KEY'] = 'sk_test_your_secret_key_here'

# # Image upload configuration
# app.config['UPLOAD_FOLDER'] = 'static/images'
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
# app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# db = SQLAlchemy(app)
# stripe.api_key = app.config['STRIPE_SECRET_KEY']

# # Create upload folder if it doesn't exist
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# def allowed_file(filename):
#     return '.' in filename and \
#            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# # Database Models
# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=False)
#     password = db.Column(db.String(200), nullable=False)
#     profile = db.relationship('UserProfile', backref='user', uselist=False, cascade='all, delete-orphan')
#     orders = db.relationship('Order', backref='user', cascade='all, delete-orphan')

# class UserProfile(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     full_name = db.Column(db.String(100))
#     address = db.Column(db.String(200))
#     city = db.Column(db.String(100))
#     country = db.Column(db.String(100))
#     postal_code = db.Column(db.String(20))
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# class Product(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     description = db.Column(db.Text)
#     price = db.Column(db.Float, nullable=False)
#     image_url = db.Column(db.String(200))
#     category = db.Column(db.String(50))
#     stock = db.Column(db.Integer, default=0)

# class Order(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     total_amount = db.Column(db.Float, nullable=False)
#     status = db.Column(db.String(20), default='Pending')
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     order_items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')

# class OrderItem(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
#     product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
#     quantity = db.Column(db.Integer, nullable=False)
#     price = db.Column(db.Float, nullable=False)
#     product = db.relationship('Product')

# # Routes
# @app.route('/')
# def index():
#     products = Product.query.limit(8).all()
#     return render_template('index.html', products=products)

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         username = request.form['username']
#         email = request.form['email']
#         password = request.form['password']
        
#         # Check if user exists
#         if User.query.filter_by(username=username).first():
#             flash('Username already exists', 'danger')
#             return redirect(url_for('register'))
        
#         if User.query.filter_by(email=email).first():
#             flash('Email already registered', 'danger')
#             return redirect(url_for('register'))
        
#         # Create new user
#         hashed_password = generate_password_hash(password)
#         new_user = User(username=username, email=email, password=hashed_password)
#         db.session.add(new_user)
#         db.session.commit()
        
#         flash('Registration successful. Please login.', 'success')
#         return redirect(url_for('login'))
    
#     return render_template('register.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form['username']
#         password = request.form['password']
        
#         user = User.query.filter_by(username=username).first()
        
#         if user and check_password_hash(user.password, password):
#             session['user_id'] = user.id
#             session['username'] = user.username
#             flash('Login successful', 'success')
#             return redirect(url_for('index'))
#         else:
#             flash('Invalid credentials', 'danger')
    
#     return render_template('login.html')

# @app.route('/logout')
# def logout():
#     session.clear()
#     flash('You have been logged out', 'info')
#     return redirect(url_for('index'))

# @app.route('/products')
# def products():
#     category = request.args.get('category')
#     if category:
#         products = Product.query.filter_by(category=category).all()
#     else:
#         products = Product.query.all()
    
#     categories = db.session.query(Product.category).distinct().all()
#     return render_template('products.html', products=products, categories=categories)

# @app.route('/product/<int:product_id>')
# def product_detail(product_id):
#     product = Product.query.get_or_404(product_id)
#     return render_template('product_detail.html', product=product)

# @app.route('/cart')
# def cart():
#     if 'user_id' not in session:
#         flash('Please login to view your cart', 'warning')
#         return redirect(url_for('login'))
    
#     cart_items = session.get('cart', [])
#     cart_products = []
#     total = 0
    
#     for item in cart_items:
#         product = Product.query.get(item['product_id'])
#         if product:
#             item_total = product.price * item['quantity']
#             cart_products.append({
#                 'product': product,
#                 'quantity': item['quantity'],
#                 'total': item_total
#             })
#             total += item_total
    
#     return render_template('cart.html', cart=cart_products, total=total)

# @app.route('/add_to_cart/<int:product_id>', methods=['POST'])
# def add_to_cart(product_id):
#     if 'user_id' not in session:
#         flash('Please login to add items to cart', 'warning')
#         return redirect(url_for('login'))
    
#     quantity = int(request.form.get('quantity', 1))
    
#     cart = session.get('cart', [])
    
#     found = False
#     for item in cart:
#         if item['product_id'] == product_id:
#             item['quantity'] += quantity
#             found = True
#             break
    
#     if not found:
#         cart.append({'product_id': product_id, 'quantity': quantity})
    
#     session['cart'] = cart
#     flash('Product added to cart', 'success')
#     return redirect(url_for('cart'))

# @app.route('/remove_from_cart/<int:product_id>')
# def remove_from_cart(product_id):
#     cart = session.get('cart', [])
#     session['cart'] = [item for item in cart if item['project_id'] != product_id]
#     flash('Product removed from cart', 'info')
#     return redirect(url_for('cart'))

# @app.route('/checkout')
# def checkout():
#     if 'user_id' not in session:
#         return redirect(url_for('login'))
    
#     cart_items = session.get('cart', [])
#     if not cart_items:
#         flash('Your cart is empty', 'warning')
#         return redirect(url_for('cart'))
    
#     cart_products = []
#     total = 0
    
#     for item in cart_items:
#         product = Product.query.get(item['product_id'])
#         if product:
#             item_total = product.price * item['quantity']
#             cart_products.append({
#                 'product': product,
#                 'quantity': item['quantity'],
#                 'total': item_total
#             })
#             total += item_total
    
#     return render_template('checkout.html', cart=cart_products, total=total)

# @app.route('/create_payment_intent', methods=['POST'])
# def create_payment_intent():
#     try:
#         cart_items = session.get('cart', [])
#         total = 0
#         for item in cart_items:
#             product = Product.query.get(item['product_id'])
#             if product:
#                 total += product.price * item['quantity']
        
#         intent = stripe.PaymentIntent.create(
#             amount=int(total * 100),
#             currency='usd',
#             metadata={'user_id': session.get('user_id')}
#         )
        
#         return jsonify({'clientSecret': intent.client_secret})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 403

# @app.route('/process_payment', methods=['POST'])
# def process_payment():
#     if 'user_id' in session:
#         cart_items = session.get('cart', [])
#         if cart_items:
#             total = 0
#             for item in cart_items:
#                 product = Product.query.get(item['product_id'])
#                 if product:
#                     total += product.price * item['quantity']
            
#             new_order = Order(
#                 user_id=session['user_id'],
#                 total_amount=total,
#                 status='Completed'
#             )
#             db.session.add(new_order)
#             db.session.commit()
            
#             for item in cart_items:
#                 product = Product.query.get(item['product_id'])
#                 if product:
#                     order_item = OrderItem(
#                         order_id=new_order.id,
#                         product_id=product.id,
#                         quantity=item['quantity'],
#                         price=product.price
#                     )
#                     db.session.add(order_item)
            
#             db.session.commit()
    
#     session['cart'] = []
#     flash('Order placed successfully! Thank you for your purchase.', 'success')
#     return redirect(url_for('index'))

# @app.route('/order_success')
# def order_success():
#     session['cart'] = []
#     flash('Order placed successfully! Thank you for your purchase.', 'success')
#     return redirect(url_for('index'))

# @app.route('/profile')
# def profile():
#     if 'user_id' not in session:
#         flash('Please login to view your profile', 'warning')
#         return redirect(url_for('login'))
    
#     user = User.query.get(session['user_id'])
#     return render_template('profile.html', user=user)

# @app.route('/update_profile', methods=['POST'])
# def update_profile():
#     if 'user_id' not in session:
#         return redirect(url_for('login'))
    
#     user = User.query.get(session['user_id'])
    
#     if not user.profile:
#         user.profile = UserProfile()
    
#     user.profile.full_name = request.form['full_name']
#     user.profile.address = request.form['address']
#     user.profile.city = request.form['city']
#     user.profile.country = request.form['country']
#     user.profile.postal_code = request.form['postal_code']
    
#     db.session.commit()
#     flash('Profile updated successfully', 'success')
#     return redirect(url_for('profile'))

# # Admin routes for product management
# @app.route('/admin/products')
# def admin_products():
#     if 'user_id' not in session or session.get('username') != 'admin':
#         flash('Admin access required', 'danger')
#         return redirect(url_for('index'))
    
#     products = Product.query.all()
#     return render_template('admin_products.html', products=products)

# @app.route('/admin/add_product', methods=['GET', 'POST'])
# def add_product():
#     if 'user_id' not in session or session.get('username') != 'admin':
#         flash('Admin access required', 'danger')
#         return redirect(url_for('index'))
    
#     if request.method == 'POST':
#         name = request.form['name']
#         description = request.form['description']
#         price = float(request.form['price'])
#         category = request.form['category']
#         stock = int(request.form['stock'])
        
#         # Handle image upload
#         image_url = ''
#         if 'image' in request.files:
#             file = request.files['image']
#             if file and file.filename != '' and allowed_file(file.filename):
#                 filename = secure_filename(file.filename)
#                 file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
#                 image_url = f'/static/images/{filename}'
        
#         # If no image uploaded, use the URL from form
#         if not image_url:
#             image_url = request.form.get('image_url', 'https://via.placeholder.com/300')
        
#         new_product = Product(
#             name=name,
#             description=description,
#             price=price,
#             image_url=image_url,
#             category=category,
#             stock=stock
#         )
        
#         db.session.add(new_product)
#         db.session.commit()
#         flash('Product added successfully', 'success')
#         return redirect(url_for('admin_products'))
    
#     return render_template('add_product.html')

# @app.route('/admin/edit_product/<int:product_id>', methods=['GET', 'POST'])
# def edit_product(product_id):
#     if 'user_id' not in session or session.get('username') != 'admin':
#         flash('Admin access required', 'danger')
#         return redirect(url_for('index'))
    
#     product = Product.query.get_or_404(product_id)
    
#     if request.method == 'POST':
#         product.name = request.form['name']
#         product.description = request.form['description']
#         product.price = float(request.form['price'])
#         product.category = request.form['category']
#         product.stock = int(request.form['stock'])
        
#         # Handle image upload
#         if 'image' in request.files:
#             file = request.files['image']
#             if file and file.filename != '' and allowed_file(file.filename):
#                 filename = secure_filename(file.filename)
#                 file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
#                 product.image_url = f'/static/images/{filename}'
#         elif request.form.get('image_url'):
#             product.image_url = request.form['image_url']
        
#         db.session.commit()
#         flash('Product updated successfully', 'success')
#         return redirect(url_for('admin_products'))
    
#     return render_template('edit_product.html', product=product)

# @app.route('/admin/delete_product/<int:product_id>')
# def delete_product(product_id):
#     if 'user_id' not in session or session.get('username') != 'admin':
#         flash('Admin access required', 'danger')
#         return redirect(url_for('index'))
    
#     product = Product.query.get_or_404(product_id)
#     db.session.delete(product)
#     db.session.commit()
#     flash('Product deleted successfully', 'success')
#     return redirect(url_for('admin_products'))

# # Initialize database and create admin user
# # ... (previous code remains the same) ...

# # Initialize database and create admin user
# with app.app_context():
#     db.create_all()
    
#     # Create admin user if not exists
#     if not User.query.filter_by(username='admin').first():
#         admin_user = User(
#             username='admin',
#             email='admin@example.com',
#             password=generate_password_hash('admin123')
#         )
#         db.session.add(admin_user)
#         db.session.commit()
        
#         # CORRECTED sample products with exact file names
#         sample_products = [
#             Product(
#                 name='Wireless Headphones',  # Fixed capitalization
#                 description='High-quality wireless headphones with noise cancellation',
#                 price=99.99,
#                 image_url='/static/images/headphone.png',  # Exact file name
#                 category='Electronics',
#                 stock=50
#             ),  # Fixed missing comma
#             Product(
#                 name='Smart Watch',  # Fixed typo: "Match" -> "Watch"
#                 description='Feature-rich smartwatch with health monitoring',
#                 price=199.99,
#                 image_url='/static/images/smartwatch.png',  # Exact file name
#                 category='Electronics',
#                 stock=30
#             ),  # Fixed missing comma
#             Product(
#                 name='Running Shoes',
#                 description='Comfortable running shoes for all terrains',
#                 price=79.99,
#                 image_url='/static/images/runningshoes.png',  # Exact file name
#                 category='Fashion',
#                 stock=100
#             ),  # Fixed missing comma
#             Product(
#                 name='Coffee Maker',
#                 description='Automatic coffee maker with programmable settings',
#                 price=49.99,
#                 image_url='/static/images/coffemaker.png',  # Exact file name
#                 category='Home',
#                 stock=25
#             )  # Fixed missing closing parenthesis
#         ]
        
#         for product in sample_products:
#             db.session.add(product)
        
#         db.session.commit()
#         print("Database initialized with admin user and sample products")

# if __name__ == '__main__':
#     app.run(debug=True)      
        




from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import stripe
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configure Stripe (test mode)
app.config['STRIPE_PUBLIC_KEY'] = 'pk_test_your_public_key_here'
app.config['STRIPE_SECRET_KEY'] = 'sk_test_your_secret_key_here'

# Image upload configuration
app.config['UPLOAD_FOLDER'] = 'static/images'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

db = SQLAlchemy(app)
stripe.api_key = app.config['STRIPE_SECRET_KEY']

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    profile = db.relationship('UserProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', cascade='all, delete-orphan')

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    address = db.Column(db.String(200))
    city = db.Column(db.String(100))
    country = db.Column(db.String(100))
    postal_code = db.Column(db.String(20))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(200))
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer, default=0)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    order_items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    product = db.relationship('Product')

# Routes
@app.route('/')
def index():
    products = Product.query.limit(8).all()
    return render_template('index.html', products=products)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        
        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/products')
def products():
    category = request.args.get('category')
    if category:
        products = Product.query.filter_by(category=category).all()
    else:
        products = Product.query.all()
    
    categories = db.session.query(Product.category).distinct().all()
    return render_template('products.html', products=products, categories=categories)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        flash('Please login to view your cart', 'warning')
        return redirect(url_for('login'))
    
    cart_items = session.get('cart', [])
    cart_products = []
    total = 0
    
    for item in cart_items:
        product = Product.query.get(item['product_id'])
        if product:
            item_total = product.price * item['quantity']
            cart_products.append({
                'product': product,
                'quantity': item['quantity'],
                'total': item_total
            })
            total += item_total
    
    return render_template('cart.html', cart=cart_products, total=total)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'user_id' not in session:
        flash('Please login to add items to cart', 'warning')
        return redirect(url_for('login'))
    
    quantity = int(request.form.get('quantity', 1))
    
    cart = session.get('cart', [])
    
    found = False
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += quantity
            found = True
            break
    
    if not found:
        cart.append({'product_id': product_id, 'quantity': quantity})
    
    session['cart'] = cart
    flash('Product added to cart', 'success')
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    cart = session.get('cart', [])
    session['cart'] = [item for item in cart if item['product_id'] != product_id]
    flash('Product removed from cart', 'info')
    return redirect(url_for('cart'))

@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cart_items = session.get('cart', [])
    if not cart_items:
        flash('Your cart is empty', 'warning')
        return redirect(url_for('cart'))
    
    cart_products = []
    total = 0
    
    for item in cart_items:
        product = Product.query.get(item['product_id'])
        if product:
            item_total = product.price * item['quantity']
            cart_products.append({
                'product': product,
                'quantity': item['quantity'],
                'total': item_total
            })
            total += item_total
    
    return render_template('checkout.html', cart=cart_products, total=total)

@app.route('/create_payment_intent', methods=['POST'])
def create_payment_intent():
    try:
        cart_items = session.get('cart', [])
        total = 0
        for item in cart_items:
            product = Product.query.get(item['product_id'])
            if product:
                total += product.price * item['quantity']
        
        intent = stripe.PaymentIntent.create(
            amount=int(total * 100),
            currency='usd',
            metadata={'user_id': session.get('user_id')}
        )
        
        return jsonify({'clientSecret': intent.client_secret})
    except Exception as e:
        return jsonify({'error': str(e)}), 403

@app.route('/process_payment', methods=['POST'])
def process_payment():
    if 'user_id' in session:
        cart_items = session.get('cart', [])
        if cart_items:
            total = 0
            for item in cart_items:
                product = Product.query.get(item['product_id'])
                if product:
                    total += product.price * item['quantity']
            
            new_order = Order(
                user_id=session['user_id'],
                total_amount=total,
                status='Completed'
            )
            db.session.add(new_order)
            db.session.commit()
            
            for item in cart_items:
                product = Product.query.get(item['product_id'])
                if product:
                    order_item = OrderItem(
                        order_id=new_order.id,
                        product_id=product.id,
                        quantity=item['quantity'],
                        price=product.price
                    )
                    db.session.add(order_item)
            
            db.session.commit()
    
    session['cart'] = []
    flash('Order placed successfully! Thank you for your purchase.', 'success')
    return redirect(url_for('index'))

@app.route('/order_success')
def order_success():
    session['cart'] = []
    flash('Order placed successfully! Thank you for your purchase.', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        flash('Please login to view your profile', 'warning')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    if not user.profile:
        user.profile = UserProfile()
    
    user.profile.full_name = request.form['full_name']
    user.profile.address = request.form['address']
    user.profile.city = request.form['city']
    user.profile.country = request.form['country']
    user.profile.postal_code = request.form['postal_code']
    
    db.session.commit()
    flash('Profile updated successfully', 'success')
    return redirect(url_for('profile'))

# Admin routes for product management
@app.route('/admin/products')
def admin_products():
    if 'user_id' not in session or session.get('username') != 'admin':
        flash('Admin access required', 'danger')
        return redirect(url_for('index'))
    
    products = Product.query.all()
    return render_template('admin_products.html', products=products)

@app.route('/admin/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session or session.get('username') != 'admin':
        flash('Admin access required', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category = request.form['category']
        stock = int(request.form['stock'])
        
        # Handle image upload
        image_url = ''
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = f'/static/images/{filename}'
        
        # If no image uploaded, use the URL from form
        if not image_url:
            image_url = request.form.get('image_url', 'https://via.placeholder.com/300')
        
        new_product = Product(
            name=name,
            description=description,
            price=price,
            image_url=image_url,
            category=category,
            stock=stock
        )
        
        db.session.add(new_product)
        db.session.commit()
        flash('Product added successfully', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('add_product.html')

@app.route('/admin/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'user_id' not in session or session.get('username') != 'admin':
        flash('Admin access required', 'danger')
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form['name']
        product.description = request.form['description']
        product.price = float(request.form['price'])
        product.category = request.form['category']
        product.stock = int(request.form['stock'])
        
        # Handle image upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                product.image_url = f'/static/images/{filename}'
        elif request.form.get('image_url'):
            product.image_url = request.form['image_url']
        
        db.session.commit()
        flash('Product updated successfully', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('edit_product.html', product=product)

@app.route('/admin/delete_product/<int:product_id>')
def delete_product(product_id):
    if 'user_id' not in session or session.get('username') != 'admin':
        flash('Admin access required', 'danger')
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully', 'success')
    return redirect(url_for('admin_products'))

# Initialize database and create admin user
with app.app_context():
    # Drop all tables and recreate
    db.drop_all()
    db.create_all()
    
    # Create admin user
    admin_user = User(
        username='admin',
        email='admin@example.com',
        password=generate_password_hash('admin123')
    )
    db.session.add(admin_user)
    db.session.commit()
    
    # Use online images to avoid file path issues
    sample_products = [
        Product(
            name='Wireless Headphones',
            description='High-quality wireless headphones with noise cancellation',
            price=99.99,
            image_url='https://images.philips.com/is/image/philipsconsumer/62d18834ece747c9a7ccb0c90074bd58?wid=700&hei=700&$pnglarge$',
            category='Electronics',
            stock=50
        ),
        Product(
            name='Smart Watch',
            description='Feature-rich smartwatch with health monitoring',
            price=199.99,
            image_url='https://www.zamels.com.au/cdn/shop/products/2013929_1.jpg?v=1681962613',
            category='Electronics',
            stock=30
        ),
        Product(
            name='Running Shoes',
            description='Comfortable running shoes for all terrains',
            price=79.99,
            image_url='https://aiksow.pk/wp-content/uploads/2023/10/Fashion-Running-Shoes-Men-Flame-Printed-Sneakers-Knit-Athletic-Sports-Blade-Cushioning-Jogging-Trainers-Lightweight.jpg_640x640-2.webp',
            category='Fashion',
            stock=100
        ),
        Product(
            name='Coffee Maker',
            description='Automatic coffee maker with programmable settings',
            price=49.99,
            image_url='https://i0.wp.com/umarelectronics.pk/wp-content/uploads/2024/11/GEEPAS-Espresso-and-Cappuccino-Coffee-Machine.jpg?fit=550%2C550&ssl=1',
            category='Home',
            stock=25
        )
    ]
    
    for product in sample_products:
        db.session.add(product)
    
    db.session.commit()
    print("Database initialized with admin user and sample products")
    print("Sample products added with online images")

if __name__ == '__main__':
    app.run(debug=True)