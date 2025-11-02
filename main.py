import os

from models import db, Product
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)

ADMIN_USERNAME = 'Shizuuu'
ADMIN_PASSWORD = '0109shh'

@app.route('/admin/add', methods=['GET', 'POST'])
def admin_add():
    if not session.get('admin_logged_in'):
        flash('Пожалуйста, войдите как администратор.', 'error')
        return redirect(url_for('admin_login'))
    if request.method == "POST":
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        image_url = request.form['image_url']

        product = Product(name = name, description = description, price = price, image_url = image_url)

        db.session.add(product)
        db.session.commit()
        flash(f'Товар "{name}" успешно добавлен!', 'success')
        return redirect(url_for('index'))
    return render_template('add.html')


@app.route('/admin/login', methods = ['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Вы вошли как администратор!', 'success')
            return redirect(url_for('admin_add'))
        else:
            flash('Неверный логин или пароль.', 'error')
    return render_template('login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Вы вышли из админа.', 'info')
    return redirect(url_for('index'))


#НАСТРОЙКА БД
#Если у вас другая бд то меняем shop.db на другое название
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Замени в продакшене!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'shop.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

#папка инстанс для дб

os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)

#инициализация бд один раз
_initialized = False

# Инициализация корзины и БД при первом запросе
@app.before_request
def init_app():
    global _initialized
    # Инициализация корзины
    if 'cart' not in session:
        session['cart'] = []

    # Инициализация БД один раз
    if not _initialized:
        with app.app_context():
            db.create_all()
            if Product.query.count() == 0:
                demo_products = [
                    Product(name="Футболка", description="Хлопковая футболка", price=990.0),
                    Product(name="Кружка", description="Керамическая кружка", price=490.0),
                    Product(name="Блокнот", description="Твёрдый переплёт, 80 листов", price=290.0),
                ]
                for p in demo_products:
                    db.session.add(p)
                db.session.commit()
        _initialized = True



#гл станица каталог товаров
@app.route('/')
def index():
    products = Product.query.all() #получаем все продукты дб
    return render_template('index.html', products=products)


@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    cart = session['cart']
    cart.append(product_id)
    session['cart'] = cart
    flash(f'"{product.name}" добавлен в корзину!', 'success')
    return redirect(url_for('index'))


@app.route('/cart')
def cart():
    cart_ids = session.get('cart', [])
    if cart_ids:
        products = Product.query.filter(Product.id.in_(cart_ids)).all()
        total = sum(p.price for p in products)
    else:
        products = []
        total = 0

    return render_template('cart.html', products=products, total=total)


if __name__ == '__main__':
    app.run(debug=True)