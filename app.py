from flask import Flask , render_template , request , redirect , url_for , session
from models import db , Admin , User , Staff

app = Flask(__name__)
app.secret_key = "trek_key"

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
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/login' , methods=['GET','POST'])
def login():
    if request.method == 'POST':
        role= request.form['role']
        email = request.form['email']
        password = request.form['password']
        
        if role =="admin":
            admin = Admin.query.filter_by(admin_email=email).first()
            print(admin)
            
            if admin:
                if admin.admin_password == password:
                    session['role'] = 'admin'
                    session['admin_id'] = admin.admin_id
                    return redirect(url_for('admin_dashboard'))
                else:
                    print("Wrong Password")
            else:
                print("Admin Not Found")
                   
        elif role =="user":
            user = User.query.filter_by(user_email=email).first()
            
            if user:
                if user.user_password == password:
                    session['role'] = 'user'
                    session['user_id'] = user.user_id
                    return redirect(url_for('user_dashboard'))
                else:
                    print("Wrong Password")
            else:
                print("User Not Found")
        
        elif role =="staff":
            staff = Staff.query.filter_by(staff_email=email).first()
            
            if staff:
                if staff.staff_password == password:
                    if staff.is_approved == True:
                        session['role'] = 'staff'
                        session['staff_id'] = staff.staff_id
                        return redirect(url_for('staff_dashboard'))
                    else:
                        print("Waiting for approval")
                else:
                    print("Wrong Password")
            else:
                print("Staff Not Found")
                
    return render_template('login.html')

@app.route('/user_register' , methods=['GET','POST'])
def user_register():
    
    if request.method == 'POST':
        user_name = request.form['user_name']
        user_email = request.form['user_email']
        user_phone = request.form['user_phone']
        user_age= request.form['user_age']
        user_gender = request.form['user_gender']
        user_set_password = request.form['user_password']
        user_con_pass = request.form['confirm_password']
        
        if user_set_password == user_con_pass:
            print("Passwords Match") 
            ex_user_email = User.query.filter_by(user_email=user_email).first()
            if ex_user_email:
                print("User Email Exist")
            else:
                print("Email Not Found")
                ex_user_phone = User.query.filter_by(user_phone=user_phone).first()
                if ex_user_phone:
                    print("Contact Number Exists")
                else:
                    new_user = User(
                        user_name=user_name,
                        user_email=user_email,
                        user_phone=user_phone,
                        age=user_age,
                        gender=user_gender,
                        user_password=user_set_password   
                    )
                    db.session.add(new_user)
                    db.session.commit()
                    print("User registered Successfully")
    
    return render_template('user_reg.html')

@app.route('/staff_register' , methods=['GET','POST'])
def staff_register():
    
    if request.method == 'POST':
        staff_name = request.form['staff_name']
        staff_email = request.form['staff_email']
        staff_phone = request.form['staff_phone']
        staff_gender = request.form['staff_gender']
        staff_set_password = request.form['staff_password']
        staff_con_pass = request.form['staff_password']
        
        if staff_set_password == staff_con_pass:
            print("Passwords Match") 
            ex_staff_email = Staff.query.filter_by(staff_email=staff_email).first()
            if ex_staff_email:
                print("Staff Email Exist")
            else:
                print("Email Not Found")
                ex_staff_phone = Staff.query.filter_by(staff_phone=staff_phone).first()
                if ex_staff_phone:
                    print("Contact Number Exists")
                else:
                    new_staff = Staff(
                        staff_name=staff_name,
                        staff_email=staff_email,
                        staff_phone=staff_phone,
                        gender=staff_gender,
                        staff_password=staff_set_password   
                    )
                    db.session.add(new_staff)
                    db.session.commit()
                    print("staff registered Successfully")
    
    return render_template('staff_reg.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    pending_staff = Staff.query.filter_by(is_approved=False).all()
    
    return render_template('admin_dash.html', pending_staff=pending_staff)

@app.route('/user_dashboard')
def user_dashboard():
    if session.get('role') != 'user':
        return redirect(url_for('login'))
    return render_template('user_dash.html')

@app.route('/staff_dashboard')
def staff_dashboard():
    if session.get('role') != 'staff':
        return redirect(url_for('login'))
    return render_template('staff_dash.html')

@app.route('/approve_staff/<int:staff_id>')
def approve_staff(staff_id):
    approved_staff = Staff.query.filter_by(staff_id=staff_id).first()
    approved_staff.is_approved = True
    approved_staff.status = 'Active'
    
    db.session.commit()
    
    return redirect(url_for('admin_dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)