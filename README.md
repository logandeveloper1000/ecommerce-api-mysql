# E-commerce API with Flask, SQLAlchemy, and Marshmallow

## Overview
This project is a fully functional **RESTful API** for managing an e-commerce system.  
It is built with **Flask**, **Flask-SQLAlchemy**, **Flask-Marshmallow**, and **MySQL**, and supports complete CRUD operations for **Users**, **Products**, and **Orders**.  

It includes:
- One-to-Many relationships between **Users** and **Orders**.
- Many-to-Many relationships between **Orders** and **Products** via an association table.
- Input validation and serialization using **Marshmallow**.
- Custom error handling for common HTTP errors.
- Endpoints for adding/removing products from orders and retrieving related data.

---

## Features
- **User Management**: Create, update, delete, and list users.
- **Product Management**: Create, update, delete, and list products.
- **Order Management**:
  - Create orders for users.
  - Add or remove products from orders.
  - Retrieve orders by user.
  - Retrieve products for an order.
- **Validation**:
  - Email validation for users.
  - Non-negative pricing for products.
- **Error Handling** for:
  - Validation errors (400)
  - Not found (404)
  - Conflict (409)
- **Database Initialization** endpoint for development.

---

## Tech Stack
- **Python 3**
- **Flask** (API framework)
- **Flask-SQLAlchemy** (ORM)
- **Flask-Marshmallow** & **Marshmallow** (serialization and validation)
- **MySQL** (database)
- **SQLAlchemy** (relationship management)

---

## Project Structure
```
.
├── app.py                  # Main application file
├── requirements.txt        # Project dependencies
└── README.md               # Documentation
```

---

## Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/ecommerce-api.git
cd ecommerce-api
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure database
Update your `.env` file or environment variables:
```
DATABASE_URL=mysql+mysqlconnector://username:password@localhost/ecommerce_api_
```
If no environment variable is set, it defaults to:
```
mysql+mysqlconnector://root:Gabriel123@localhost/ecommerce_api_
```

### 5. Initialize the database
```bash
python app.py
# Or use the /initdb POST endpoint
```

---

## API Endpoints

### User Endpoints
| Method | Endpoint                     | Description                      |
|--------|------------------------------|----------------------------------|
| GET    | `/users`                      | Get all users                    |
| GET    | `/users/<user_id>`            | Get a specific user              |
| POST   | `/users`                      | Create a new user                |
| PUT    | `/users/<user_id>`            | Update a user                    |
| DELETE | `/users/<user_id>`            | Delete a user                    |

**Example Create User Request**
```json
POST /users
{
  "name": "John Doe",
  "email": "john@example.com",
  "address": "123 Main St"
}
```

---

### Product Endpoints
| Method | Endpoint                         | Description                   |
|--------|----------------------------------|-------------------------------|
| GET    | `/products`                      | Get all products              |
| GET    | `/products/<product_id>`         | Get a specific product        |
| POST   | `/products`                      | Create a new product          |
| PUT    | `/products/<product_id>`         | Update a product              |
| DELETE | `/products/<product_id>`         | Delete a product              |

---

### Order Endpoints
| Method | Endpoint                                                   | Description                              |
|--------|------------------------------------------------------------|------------------------------------------|
| POST   | `/orders`                                                  | Create a new order                       |
| PUT    | `/orders/<order_id>/add_product/<product_id>`              | Add product to an order                  |
| DELETE | `/orders/<order_id>/remove_product/<product_id>`           | Remove product from an order             |
| GET    | `/orders/user/<user_id>`                                   | Get all orders for a user                |
| GET    | `/orders/<order_id>/products`                              | Get all products in an order             |

**Example Create Order Request**
```json
POST /orders
{
  "user_id": 1,
  "order_date": "2025-08-08T13:00:00"
}
```

---

## Error Responses
Example Validation Error:
```json
{
  "error": {
    "email": ["Invalid email address."]
  }
}
```

Example Not Found Error:
```json
{
  "error": "Resource not found"
}
```

---

## Running the Application
```bash
python app.py
```
The API will run at:
```
http://127.0.0.1:5000
```

---

## License
This project is licensed under the MIT License.
