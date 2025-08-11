
from flask import Blueprint, render_template, redirect, url_for, flash, request
from core.forms import RegistrationForm, LoginForm
from core import db
from core import app
from core.models import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, current_user, logout_user, login_required

main = Blueprint('main', __name__)

# ------------------- Home Page -------------------
@main.route("/")
def index():
    return render_template("index.html")


# ------------------- Register -------------------
@main.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))  # Prevent logged-in users from re-registering

    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash("Email already exists. Please login.", "warning")
            return redirect(url_for('main.login'))

        hashed_pw = generate_password_hash(form.password.data)
        user = User(username=form.username.data, email=form.email.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Account created successfully! You can now log in.", "success")
        return redirect(url_for('main.login'))

    return render_template('register.html', form=form)


# ------------------- Login -------------------
@main.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('main.index'))
        else:
            flash("Invalid email or password", "danger")

    return render_template('login.html', form=form)


# ------------------- Logout -------------------
@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('main.login'))


from core.forms import ProductForm
from core.models import Product
from flask_login import login_required

@main.route("/add_product", methods=['GET', 'POST'])
@login_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data
        )
        db.session.add(product)
        db.session.commit()
        flash("Product added successfully!", "success")
        return redirect(url_for('main.view_products'))
    return render_template("add_product.html", form=form)

@main.route("/products")
def view_products():
    products = Product.query.all()
    return render_template("products.html", products=products)

@app.route('/products')
def view_products():
    products = Product.query.all()
    return render_template('products.html', products=products)

routes_bp = Blueprint('routes', __name__)

@routes_bp.route('/products')
def products():
    # your products logic here
    return "Products page"