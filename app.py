from flask import Flask
from models import db , Admin

app = Flask(__name__)

#data base config

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tma.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["secret_key"] = "trek-secret-key"

db.init_app(app)

with app.app_context():
    db.create_all()
    
    existing_admin = Admin.query.first()

    if existing_admin is None:
        new_admin = Admin(
            username="admin",
            admin_email="admin@example.com",
            admin_password="admin123",
            admin_name="System Admin",
            admin_phone="9999999999",
            status="active"
        )

        db.session.add(new_admin)
        db.session.commit()
  
    
@app.route('/')
def home():
    return "Welcome To Trekking Management App!!"

if __name__ == '__main__':
    app.run(debug=True)