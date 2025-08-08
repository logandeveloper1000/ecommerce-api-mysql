import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from marshmallow import validates, ValidationError, fields
from sqlalchemy import UniqueConstraint

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'mysql+mysqlconnector://root:Gabriel123@localhost/ecommerce_api_'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)

# Association table 
class OrderProduct(db.Model):
    __tablename__ = 'order_product'
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), primary_key=True)

    __table_args__ = (
        UniqueConstraint('order_id', 'product_id', name='uix_order_product'),
    )

class User(db.Model):
    __tablename__ = 'users'
    id       = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name     = db.Column(db.String(120), nullable=False)
    address  = db.Column(db.String(255), nullable=True)
    email    = db.Column(db.String(255), unique=True, nullable=False)

    orders = db.relationship('Order', back_populates='user', cascade='all, delete-orphan')

class Order(db.Model):
    __tablename__ = 'orders'
    id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    user = db.relationship('User', back_populates='orders')

    products = db.relationship(
        'Product',
        secondary='order_product',
        back_populates='orders',
        lazy='select'
    )

class Product(db.Model):
    __tablename__ = 'products'
    id           = db.Column(db.Integer, primary_key=True, autoincrement=True)
    product_name = db.Column(db.String(255), nullable=False)
    price        = db.Column(db.Float, nullable=False)

    orders = db.relationship(
        'Order',
        secondary='order_product',
        back_populates='products',
        lazy='select'
    )

# Marshmallow Schemas
class UserSchema(ma.SQLAlchemyAutoSchema):
    email = fields.Email(required=True) 

    class Meta:
        model = User
        load_instance = True
        include_relationships = True

    @validates("email")
    def validate_email(self, value, **kwargs): 
        if "@" not in value:
            raise ValidationError("Invalid email address.")

from marshmallow import fields, validates, ValidationError

class ProductSchema(ma.SQLAlchemyAutoSchema):
    price = fields.Float(required=True)

    class Meta:
        model = Product
        load_instance = True

    @validates("price")
    def validate_price(self, value, **kwargs): 
        if value is None or value < 0:
            raise ValidationError("Price must be a non-negative number.")


class OrderSchema(ma.SQLAlchemyAutoSchema):
    # accept user_id on input
    user_id = fields.Integer(required=True, load_only=True)
    # optional order_date on input
    order_date = fields.DateTime(required=False)

    # show related data only when dumping
    user = fields.Nested('UserSchema', dump_only=True)
    products = fields.Nested('ProductSchema', many=True, dump_only=True)

    class Meta:
        model = Order
        load_instance = True
        include_fk = True

# Instances to reuse
user_schema = UserSchema()
users_schema = UserSchema(many=True)

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


# Error Handlers
@app.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": err.messages}), 400

@app.errorhandler(404)
def handle_404(err):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(400)
def handle_400(err):
    return jsonify({"error": "Bad request"}), 400

@app.errorhandler(409)
def handle_409(err):
    return jsonify({"error": "Conflict"}), 409

def get_json_or_400():
    data = request.get_json(silent=True)
    if data is None:
        raise ValidationError("Request body must be JSON.")
    return data

# User Endpoints
@app.route('/users', methods=['GET'])
def get_users():
    all_users = User.query.all()
    return jsonify(users_schema.dump(all_users)), 200

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user_schema.dump(user)), 200

@app.route('/users', methods=['POST'])
def create_user():
    data = get_json_or_400()
    # Validate & load
    new_user = user_schema.load(data, session=db.session)
    db.session.add(new_user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        # likely duplicate email
        return jsonify({"error": "Could not create user. Possibly duplicate email.", "details": str(e)}), 409
    return jsonify(user_schema.dump(new_user)), 201

@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = get_json_or_400()
    # Update fields explicitly
    if 'name' in data: user.name = data['name']
    if 'address' in data: user.address = data['address']
    if 'email' in data: user.email = data['email']
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Could not update user. Possibly duplicate email.", "details": str(e)}), 409
    return jsonify(user_schema.dump(user)), 200

@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"User {user_id} deleted."}), 200

# Product Endpoints
@app.route('/products', methods=['GET'])
def get_products():
    all_products = Product.query.all()
    return jsonify(products_schema.dump(all_products)), 200

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product_schema.dump(product)), 200

@app.route('/products', methods=['POST'])
def create_product():
    data = get_json_or_400()
    new_product = product_schema.load(data, session=db.session)
    db.session.add(new_product)
    db.session.commit()
    return jsonify(product_schema.dump(new_product)), 201

@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = get_json_or_400()
    if 'product_name' in data: product.product_name = data['product_name']
    if 'price' in data:
        price = data['price']
        if price is None or price < 0:
            raise ValidationError("Price must be a non-negative number.")
        product.price = price
    db.session.commit()
    return jsonify(product_schema.dump(product)), 200

@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"Product {product_id} deleted."}), 200

# Order Endpoints
@app.route('/orders', methods=['POST'])
def create_order():
    """
    JSON body:
    {
      "user_id": 1,
      "order_date": "2025-08-08T13:00:00"   # optional; defaults to now if omitted
    }
    """
    data = get_json_or_400()
    # Validate that user exists
    user_id = data.get('user_id')
    if not user_id:
        raise ValidationError("user_id is required.")
    _ = User.query.get_or_404(user_id)

    # Load via schema (includes user_id and optional order_date)
    order = order_schema.load(data, session=db.session)
    db.session.add(order)
    db.session.commit()
    return jsonify(order_schema.dump(order)), 201

@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product_to_order(order_id, product_id):
    order = Order.query.get_or_404(order_id)
    product = Product.query.get_or_404(product_id)

    # Prevent duplicates: if already in order, return 409
    if product in order.products:
        return jsonify({"error": "Product already in this order."}), 409

    order.products.append(product)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Could not add product to order.", "details": str(e)}), 400

    return jsonify(order_schema.dump(order)), 200

@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product_from_order(order_id, product_id):
    order = Order.query.get_or_404(order_id)
    product = Product.query.get_or_404(product_id)

    if product not in order.products:
        return jsonify({"error": "Product is not in this order."}), 404

    order.products.remove(product)
    db.session.commit()
    return jsonify({"message": f"Product {product_id} removed from order {order_id}."}), 200

@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders_for_user(user_id):
    _ = User.query.get_or_404(user_id)
    orders = Order.query.filter_by(user_id=user_id).all()
    return jsonify(orders_schema.dump(orders)), 200

@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_products_for_order(order_id):
    order = Order.query.get_or_404(order_id)
    return jsonify(products_schema.dump(order.products)), 200

# One-time DB init helper route (optional)
@app.route('/initdb', methods=['POST'])
def init_db():
    db.create_all()
    return jsonify({"message": "Database tables created."}), 201

# App Entrypoint
if __name__ == '__main__':
    # Ensure tables exist on first run
    with app.app_context():
        db.create_all()
    app.run(debug=True)
