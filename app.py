from flask import Flask , render_template , request , redirect , url_for , session
from models import db , Admin , User , Staff , Trek , Booking
from datetime import datetime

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
            admin_email="admin@gmail.com",
            admin_password="P@ssw0rd",
            admin_name="System_Admin",
            admin_phone="1234567890",
            status="active"
        )
        db.session.add(new_admin)
        db.session.commit()
     
@app.route('/' , methods=['GET','POST'])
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
                    if user.status == "blocked":
                        print("User is blocked")
                        return redirect(url_for('login'))
                    else:
                        session['role'] = 'user'
                        session['user_id'] = user.user_id
                        session['user_name'] = user.user_name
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
                        session['staff_name']= staff.staff_name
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
    total_trek = Trek.query.count()
    total_staff = Staff.query.count()
    total_users = User.query.count()
    total_bookings = Booking.query.count()
    
    recent_bookings = Booking.query.filter_by(booking_status="Booked").order_by(Booking.booking_id.desc()).limit(4).all()
    return render_template('admin_dash.html',
                           total_trek=total_trek ,
                           total_staff=total_staff,
                           total_users=total_users ,
                           total_bookings=total_bookings,
                           recent_bookings=recent_bookings
                           )
    
    
    
    
    
    
@app.route('/user_dashboard')
def user_dashboard():
    if session.get("role") != "user":
        return redirect(url_for("login"))

    total_bookings = Booking.query.filter_by(
        user_id=session.get("user_id")
    ).count()

    active_bookings = Booking.query.filter_by(
        user_id=session.get("user_id"),
        booking_status="Booked"
    ).count()

    completed_treks = Booking.query.filter_by(
        user_id=session.get("user_id"),
        booking_status="Completed"
    ).count()
    
    user_id = session.get("user_id")
    recent_bookings = Booking.query.filter_by(user_id=user_id , booking_status="Booked").order_by(Booking.booking_date.desc()).limit(4).all()

    return render_template(
        "user_dash.html",
        total_bookings=total_bookings,
        active_bookings=active_bookings,
        completed_treks=completed_treks,
        recent_bookings=recent_bookings
    )
    
    
@app.route('/available_treks')
def available_treks():

    if session.get("role") != "user":
        return redirect(url_for("login"))
    
    search = request.args.get("search")
    if search:
        treks = Trek.query.filter(
            Trek.status == "Open" ,
            Trek.trek_name.ilike(f"%{search}%")).all()
    else:
        treks = Trek.query.filter_by(status="Open").all()
    return render_template(
        "available_treks.html",
        treks=treks
    )
    
@app.route("/book_trek/<int:trek_id>")
def book_trek(trek_id):
    if session.get("role") != "user":
        return redirect(url_for("login"))
    
    user_id = session.get("user_id")
    
    trek = Trek.query.get_or_404(trek_id)
    
    existing_booking = Booking.query.filter(
    Booking.user_id == user_id,
    Booking.trek_id == trek_id,
    Booking.booking_status.in_(["Booked", "Completed"])
    ).first()

    if existing_booking:
        return redirect(url_for("available_treks"))
    if trek.status != "Open":
        return redirect(url_for("available_treks"))
    if trek.available_slots <= 0:
        return redirect(url_for("available_treks"))
    new_booking = Booking(
        user_id=user_id,
        trek_id=trek_id,
        booking_status="Booked"
    )
    trek.available_slots -= 1
    db.session.add(new_booking)
    db.session.commit()
    return redirect(url_for("user_dashboard"))

@app.route("/my_bookings")
def user_bookings():
    if session.get("role") != "user":
        return redirect(url_for("login"))
    user_id = session.get("user_id")
    filter = request.args.get("filter")
    
    if filter == "Booked":
        bookings = Booking.query.filter_by(
            user_id=user_id,
            booking_status="Booked"
            ).all()
        
    elif filter == "Cancelled":
        bookings = Booking.query.filter_by(
            user_id=user_id,
            booking_status="Cancelled"
            ).all()
        
    else:
        bookings = Booking.query.filter_by(user_id=user_id).all()
        
    return render_template(
        "user_bookings.html",
        bookings=bookings
    )
    
@app.route("/cancel_booking/<int:booking_id>")
def cancel_booking(booking_id):

    if session.get("role") != "user":
        return redirect(url_for("login"))
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != session.get("user_id"):
        return redirect(url_for("my_bookings"))
    if booking.booking_status == "Booked" and Trek.query.get(booking.trek_id).status == "Open":
        booking.booking_status = "Cancelled"
        trek = Trek.query.get(booking.trek_id)
        trek.available_slots += 1
        db.session.commit()
    return redirect(url_for("user_bookings"))
    
@app.route("/user_profile")
def user_profile():

    if session.get("role") != "user":
        return redirect(url_for("login"))

    user = User.query.get(session.get("user_id"))
    return render_template(
        "user_profile.html",
        user=user
    )
    
@app.route("/user_edit_profile", methods=["GET", "POST"])
def user_edit_profile():
    if session.get("role") != "user":
        return redirect(url_for("login"))

    user = User.query.get(session.get("user_id"))

    if request.method == "POST":
        user.user_name = request.form["user_name"]
        user.user_phone = request.form["user_phone"]
        user.age = request.form["age"]
        user.gender = request.form["gender"]
        db.session.commit()
        return redirect(url_for("user_profile"))
    
    return render_template("user_edit_profile.html", user=user)






@app.route('/staff_dashboard')
def staff_dashboard():

    if session.get("role") != "staff":
        return redirect(url_for("login"))
    staff = Staff.query.filter_by(
        staff_id=session.get("staff_id")
    ).first()
    assigned_treks = Trek.query.filter_by(
        staff_id=staff.staff_id
    ).all()
    total_treks = len(assigned_treks)
    open_treks = Trek.query.filter_by(
        staff_id=staff.staff_id,
        status="Open"
    ).count()
    total_participants = 0
    for trek in assigned_treks:
        total_participants += Booking.query.filter(Booking.trek_id == trek.trek_id, Booking.booking_status.in_(['Booked','Completed'])).count()
    
    staff_id= session.get('staff_id')
    assigned_treks = Trek.query.filter_by(staff_id=staff_id).limit(3).all()
    
    return render_template(
        "staff_dash.html",
        total_treks=total_treks,
        open_treks=open_treks,
        total_participants=total_participants,
        assigned_treks = assigned_treks
    )
    
@app.route('/staff_treks')
def staff_treks():

    if session.get("role") != "staff":
        return redirect(url_for("login"))
    all_treks = Trek.query.filter_by(
        staff_id=session.get("staff_id")).all()
    return render_template(
        "staff_treks.html",
        all_treks=all_treks
    )
    
@app.route('/staff_manage_trek/<int:trek_id>')
def staff_manage_trek(trek_id):

    if session.get("role") != "staff":
        return redirect(url_for("login"))
    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=session.get("staff_id")
    ).first()
    
    if trek is None:
        return redirect(url_for("staff_treks"))

    bookings = Booking.query.filter_by(
        trek_id=trek_id
    ).all()
    
    return render_template(
        "staff_manage_trek.html",
        trek=trek,
        bookings=bookings
    )
    
@app.route('/update_slots/<int:trek_id>', methods=['POST'])
def update_slots(trek_id):

    if session.get("role") != "staff":
        return redirect(url_for("login"))

    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=session.get("staff_id")
    ).first()

    trek.available_slots = request.form["available_slots"]
    db.session.commit()

    return redirect(url_for("staff_manage_trek", trek_id=trek_id))


@app.route('/update_trek_status/<int:trek_id>', methods=['POST'])
def update_trek_status(trek_id):

    if session.get("role") != "staff":
        return redirect(url_for("login"))
    trek = Trek.query.filter_by(
        trek_id=trek_id,
        staff_id=session.get("staff_id")
    ).first()
    trek.status = request.form["status"]
    db.session.commit()
    return redirect(url_for("staff_manage_trek", trek_id=trek_id))

@app.route('/start_trek/<int:trek_id>')
def start_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)
    trek.status = "Started"
    db.session.commit()
    return redirect(url_for('staff_manage_trek', trek_id=trek_id))

@app.route('/ongoing_trek/<int:trek_id>')
def ongoing_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)
    trek.status = "Ongoing"
    db.session.commit()
    return redirect(url_for('staff_manage_trek', trek_id=trek_id))

@app.route('/complete_trek/<int:trek_id>')
def complete_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)
    trek.status = "Completed"
    
    bookings = Booking.query.filter_by(
    trek_id=trek.trek_id,
    booking_status="Booked"
    ).all()

    for booking in bookings:
        booking.booking_status = "Completed"
    db.session.commit()
    return redirect(url_for('staff_manage_trek', trek_id=trek_id))




@app.route('/staff_profile', methods=['GET', 'POST'])
def staff_profile():

    if session.get("role") != "staff":
        return redirect(url_for("login"))

    staff = Staff.query.get(session.get("staff_id"))

    if request.method == "POST":

        staff.staff_name = request.form["staff_name"]
        staff.staff_email = request.form["staff_email"]
        staff.staff_phone = request.form["staff_phone"]
        staff.gender = request.form["gender"]

        db.session.commit()

        return redirect(url_for("staff_profile"))

    return render_template(
        "staff_profile.html",
        staff=staff
    )






@app.route('/approve_staff/<int:staff_id>')
def ap_staff(staff_id):
    approved_staff = Staff.query.filter_by(staff_id=staff_id).first()
    approved_staff.is_approved = True
    approved_staff.status = 'Active'
    
    db.session.commit()
    return redirect(url_for('admin_dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/add_trek' , methods=['GET','POST'])
def add_trek():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        trek_name = request.form['trek_name']
        trek_description = request.form['trek_description']
        trek_location = request.form['location']
        trek_difficulty = request.form['difficulty']
        trek_duration = request.form['duration']
        trek_avail_slots = request.form['available_slots']
        trek_start = request.form['start_date']
        trek_start = datetime.strptime(trek_start, "%Y-%m-%dT%H:%M")
        trek_end = request.form['end_date']
        trek_end = datetime.strptime(trek_end, "%Y-%m-%dT%H:%M")
        trek_status = request.form['status']
        trek_staff = request.form['staff_id']
        
        new_trek = Trek(
            trek_name=trek_name,
            trek_description = trek_description,
            location = trek_location ,
            difficulty = trek_difficulty,
            duration = trek_duration,
            available_slots = trek_avail_slots,
            start_date = trek_start,
            end_date = trek_end,
            status = trek_status ,
            staff_id = trek_staff
        )
        db.session.add(new_trek)
        db.session.commit()
        print("Trek added Successfully")  
        
    approved_staff = Staff.query.filter_by(is_approved=True).all()
    return render_template('add_trek.html',approved_staff=approved_staff)



@app.route('/manage_treks')
def manage_treks():

    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    search = request.args.get('search')
    if search:
        if search.isdigit():
            all_treks = Trek.query.filter(
                Trek.trek_id == int(search)
            ).all()
        else:
            all_treks = Trek.query.filter(
                Trek.trek_name.ilike(f"%{search}%")
            ).all()
    else:
        all_treks = Trek.query.all()
    return render_template(
        'manage_treks.html',
        all_treks=all_treks
    )




@app.route('/edit_trek/<int:trek_id>', methods=['GET','POST'])
def edit_trek(trek_id):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    trek = Trek.query.filter_by(trek_id=trek_id).first()
    if request.method == 'POST':
        
        trek.staff_id = request.form['staff_id']
        trek.trek_name = request.form['trek_name']
        trek.trek_description = request.form['trek_description']
        trek.location = request.form['location']
        trek.difficulty = request.form['difficulty']
        trek.duration = request.form['duration']
        trek.available_slots = request.form['available_slots']

        trek.start_date = request.form['start_date']
        trek.start_date = datetime.strptime(trek.start_date,"%Y-%m-%dT%H:%M")

        trek.end_date = request.form['end_date']
        trek.end_date = datetime.strptime(trek.end_date,"%Y-%m-%dT%H:%M")

        trek.status = request.form['status']

        db.session.commit()
        return redirect(url_for('manage_treks'))
    approved_staff = Staff.query.filter_by(is_approved=True).all()
    return render_template('add_trek.html', trek=trek , approved_staff=approved_staff)




@app.route('/delete_trek/<int:trek_id>')
def delete_trek(trek_id):

    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    trek = Trek.query.filter_by(trek_id=trek_id).first()
    db.session.delete(trek)
    db.session.commit()
    return redirect(url_for('manage_treks'))
    
    
    
@app.route('/manage_staff')
def manage_staff():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return redirect(url_for('pending_staff'))


@app.route('/manage_staff/pending')
def pending_staff():

    search = request.args.get("search")
    if search:
        all_staff = Staff.query.filter(
            Staff.staff_name.ilike(f"%{search}%")
        ).all()
    else:
        all_staff = Staff.query.filter_by(is_approved=False,status="Pending").all()
    print(all_staff)
    return render_template(
        'manage_staff.html',
        all_staff=all_staff,
        page ="pending"
    )


@app.route("/manage_staff/approved")
def approved_staff_page():
    if session.get("role") != "admin":
        return redirect(url_for("login"))
    search = request.args.get("search")
    if search:
        all_staff = Staff.query.filter(
            Staff.staff_name.ilike(f"%{search}%")
        ).all()
    else:
        all_staff = Staff.query.filter_by(
            is_approved=True,
            status="Active"
        ).all()
    return render_template(
        "manage_staff.html",
        all_staff=all_staff,
        page="approved"
    )



@app.route('/manage_staff/approve/<int:staff_id>')
def approve_staff(staff_id):
    approved_staff = Staff.query.filter_by(staff_id=staff_id).first()
    approved_staff.is_approved = True
    approved_staff.status = 'Active'
    
    db.session.commit()
    return redirect(url_for('approved_staff_page'))

    
@app.route('/manage_staff/blocked')
def blocked_staff_page():

    search = request.args.get("search")
    if search:
        all_staff = Staff.query.filter(
            Staff.staff_name.ilike(f"%{search}%")
        ).all()
    else:
        all_staff = Staff.query.filter_by(is_approved=False,status="Blocked").all()
    return render_template(
        'manage_staff.html',
        all_staff=all_staff,
        page="blocked"
    )

@app.route('/manage_staff/block/<int:staff_id>')
def block_staff(staff_id):
    block_staff = Staff.query.filter_by(staff_id=staff_id).first()
    block_staff.is_approved = False
    block_staff.status = 'Blocked'
    
    db.session.commit()
    return redirect(url_for('blocked_staff_page'))



@app.route('/manage_users')
def manage_users():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return redirect(url_for('active_users'))


    
@app.route('/manage_users/active')
def active_users():

    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    search = request.args.get("search")
    if search:
        if search.isdigit():
            all_users = User.query.filter(
            User.user_id == int(search),
            User.status == "active"
            ).all()
        else:
            all_users = User.query.filter(
            User.user_name.ilike(f"%{search}%"),
            User.status == "active"
            ).all()
    else:
        all_users = User.query.filter_by(status="active").all()
    return render_template(
    'manage_users.html',
    all_users=all_users,
    page='active')
            
    
@app.route('/manage_users/blocked')
def blocked_users():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    search = request.args.get("search")
    if search:
        if search.isdigit():
            all_users = User.query.filter(
            User.user_id == int(search),
            User.status == "blocked"
            ).all()
        else:
            all_users = User.query.filter(
            User.user_name.ilike(f"%{search}%"),
            User.status == "blocked"
            ).all()
    else:
        all_users = User.query.filter_by(status="blocked").all()
    return render_template(
        'manage_users.html',
        all_users=all_users,
        page='blocked'
    )

@app.route('/block_user/<int:user_id>')
def block_user(user_id):

    user = User.query.filter_by(user_id=user_id).first()
    user.status = "blocked"
    db.session.commit()
    return redirect(url_for('active_users'))


@app.route('/unblock_user/<int:user_id>')
def unblock_user(user_id):
    user = User.query.filter_by(user_id=user_id).first()
    user.status = "active"
    db.session.commit()
    return redirect(url_for('blocked_users'))



@app.route("/admin_booking_history")
def admin_booking_history():

    if session.get("role") != "admin":
        return redirect(url_for("login"))
    
    filter = request.args.get("filter")
    
    if filter == "Booked":
        bookings = Booking.query.filter_by(booking_status="Booked").all()
        
    elif filter == "Cancelled":
        bookings = Booking.query.filter_by(booking_status="Cancelled").all()
        
    elif filter == "Completed":
        bookings = Booking.query.filter_by(booking_status="Completed").all()
        
    else:
        bookings = Booking.query.all()

    return render_template(
        "admin_booking_history.html",
        bookings=bookings
    )

if __name__ == '__main__':
    app.run(debug=True)