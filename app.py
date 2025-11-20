from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import get_db_connection

app = Flask(__name__)
app.secret_key = "your_secret_key"  # needed for session/login handling

# -------------------------
# LOGIN PAGE
# -------------------------
@app.route('/', methods=['GET', 'POST'])
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user'] = user['first_name']
            session['user_email'] = user['email']
            session['customer_id'] = user['customer_id']
            flash(f"Welcome back, {user['first_name']}!", "success")
            return redirect(url_for('home'))
        else:
            flash("No account found! Please register first.", "warning")
            return redirect(url_for('register'))

    return render_template('login.html')



# -------------------------
# REGISTER PAGE
# -------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first_name = request.form['first_name'].strip()
        last_name = request.form['last_name'].strip()
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # check if user already exists
        cursor.execute("SELECT * FROM customers WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Email already registered! Please log in.", "info")
            conn.close()
            return redirect(url_for('login'))

        # insert new user
        cursor.execute(
            "INSERT INTO customers (first_name, last_name, email, password) VALUES (%s, %s, %s, %s)",
            (first_name, last_name, email, password)
        )
        conn.commit()
        # Fetch the new user's ID
        cursor.execute("SELECT customer_id FROM customers WHERE email = %s", (email,))
        new_user = cursor.fetchone()
        conn.close()

        # ✅ Store user session
        session['customer_id'] = new_user['customer_id']
        session['user'] = first_name
        session['user_email'] = email

        flash("Registration successful! Welcome to Tourism Explorer!", "success")
        return redirect(url_for('home'))

    return render_template('register.html')


# -------------------------
# HOME PAGE
# -------------------------@app.route('/home')
@app.route('/home')
def home():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    attractions = [
        {
            'name': 'Bangalore Palace',
            'image': 'images/bangalore_palace.jpg',
            'description': 'Built in 1878, Bangalore Palace features Tudor-style architecture and sprawling gardens that reflect the grandeur of royal heritage.',
            'link': 'https://en.wikipedia.org/wiki/Bangalore_Palace'
        },
        {
            'name': 'Bidar Fort',
            'image': 'images/bidar_fort.jpg',
            'description': 'A majestic fort from the Bahmani era, Bidar Fort is known for its red laterite stone walls and historic gateways overlooking the Deccan plateau.',
            'link': 'https://en.wikipedia.org/wiki/Bidar_Fort'
        },
        {
            'name': 'Chitradurga Fort',
            'image': 'images/chitradurga_fort.jpg',
            'description': 'This massive fort atop rocky hills showcases brilliant defense architecture with seven concentric walls and breathtaking views of the surroundings.',
            'link': 'https://en.wikipedia.org/wiki/Chitradurga_Fort'
        },
        {
            'name': 'Mysore Palace',
            'image': 'images/mysore_palace.jpg',
            'description': 'An architectural marvel and royal residence, Mysore Palace glows in golden illumination every evening, representing the opulent Wadiyar dynasty.',
            'link': 'https://en.wikipedia.org/wiki/Mysore_Palace'
        }
    ]

    return render_template('home.html', user=session['user'], attractions=attractions)



# -------------------------
# ABOUT US PAGE
# -------------------------
@app.route('/about')
def about():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    return render_template('about.html')


# -------------------------
# STATE ATTRACTIONS PAGE
# -------------------------
@app.route('/states')
def states():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    states_list = [
        {'state_id': 1, 'name': 'Karnataka', 'image': 'images/karnataka.jpg'},
        {'state_id': 2, 'name': 'Andhra Pradesh', 'image': 'images/andhra.jpg'},
        {'state_id': 3, 'name': 'Tamil Nadu', 'image': 'images/tamilnadu.jpg'},
        {'state_id': 4, 'name': 'Kerala', 'image': 'images/kerala.jpg'},
    ]

    return render_template('states.html', states=states_list)


# -------------------------
# # SPECIFIC STATE PAGE
# # -------------------------
# @app.route('/state/<state_name>')
# def state_detail(state_name):  # ✅ use the same name as used in url_for()
#     if 'user' not in session:
#         flash("Please log in first!", "warning")
#         return redirect(url_for('login'))

#     categories = [
#         {'name': 'Monuments / Forts', 'image': 'images/monuments.jpg'},
#         {'name': 'Festivals Celebrated', 'image': 'images/festivals.jpg'},
#         {'name': 'Ancient Arts / Scriptures', 'image': 'images/arts.jpg'},
#         {'name': 'Temples / Holy Places', 'image': 'images/temples.jpg'},
#         {'name': 'Adventurous Destinations', 'image': 'images/adventure.jpg'},
#     ]
#     return render_template('state_details.html', state_name=state_name, categories=categories)



# -------------------------
# CATEGORY / ATTRACTION DETAILS PAGE
# -------------------------
# @app.route('/state/<state_name>/<category_name>')
# def attraction_detail(state_name, category_name):
#     if 'user' not in session:
#         flash("Please log in first!", "warning")
#         return redirect(url_for('login'))

#     # Example data; in production, fetch from your database
#     attractions = [
#         {
#             'name': 'Example Monument',
#             'location': 'City, State',
#             'best_time': 'Nov-Mar',
#             'timings': '9am-5pm',
#             'description': 'Historic site...',
#             'registration': 'Online/Offline'
#         },
#         # Add more entries if needed
#     ]
#     return render_template('attraction_detail.html',
#                            state_name=state_name,
#                            category_name=category_name,
#                            attractions=attractions)



@app.route('/plan', methods=['GET', 'POST'])
@app.route('/plan', methods=['GET', 'POST'])
@app.route('/plan', methods=['GET', 'POST'])
def plan_trip():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        origin = request.form['origin'].strip()
        destination = request.form['destination'].strip()
        transport_type = request.form['transport_type']
        departure_date = request.form['departure_date']
        return_date = request.form['return_date']
        travellers = request.form['travellers']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO travel_plans 
            (user_email, origin, destination, transport_type, departure_date, return_date, travellers)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (session['user_email'], origin, destination, transport_type, departure_date, return_date, travellers))
        conn.commit()
        conn.close()

        flash("Travel plan saved successfully!", "success")
        return redirect(url_for('my_bookings'))

    return render_template('plan_trip.html')





@app.route('/accommodation', methods=['GET', 'POST'])
@app.route('/accommodation', methods=['GET', 'POST'])
def accommodation():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        location = request.form['location']
        checkin = request.form['checkin']
        checkout = request.form['checkout']
        rooms = request.form['rooms']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO accommodation_bookings 
            (user_email, location, checkin_date, checkout_date, rooms)
            VALUES (%s, %s, %s, %s, %s)
        """, (session['user_email'], location, checkin, checkout, rooms))
        conn.commit()
        conn.close()
        flash("Accommodation booking saved!", "success")
        return redirect(url_for('my_bookings'))

    return render_template('accommodation.html')






@app.route('/blogs')
def blogs():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM blogs ORDER BY blog_id DESC")
    blog_list = cursor.fetchall()
    conn.close()
    return render_template('blogs.html', blogs=blog_list)


# -------------------------
# USER PROFILE PAGE
# -------------------------
# @app.route('/profile', methods=['GET', 'POST'])
# def profile():
#     if 'user' not in session:
#         flash("Please log in first!", "warning")
#         return redirect(url_for('login'))

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)

#     # Fetch user details
#     cursor.execute("SELECT * FROM customers WHERE first_name = %s", (session['user'],))
#     user_data = cursor.fetchone()

#     if request.method == 'POST':
#         updated_email = request.form['email']
#         updated_password = request.form['password']
#         cursor.execute("""
#             UPDATE customers SET email=%s, password=%s WHERE first_name=%s
#         """, (updated_email, updated_password, session['user']))
#         conn.commit()
#         flash("Profile updated successfully!", "success")

#     conn.close()
#     return render_template('profile.html', user=user_data)


@app.route('/my_bookings', methods=['GET'])
def my_bookings():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch transport bookings
    cursor.execute("""
        SELECT id AS transport_id, origin, destination, transport_type, departure_date, return_date, travellers
        FROM travel_plans
        WHERE user_email = %s
    """, (session['user_email'],))
    transport_bookings = cursor.fetchall()

    # Fetch accommodation bookings
    cursor.execute("""
        SELECT booking_id AS acc_id, location, checkin_date, checkout_date, rooms, status
        FROM accommodation_bookings
        WHERE user_email = %s
    """, (session['user_email'],))
    accommodation_bookings = cursor.fetchall()

    conn.close()

    return render_template(
        'my_bookings.html',
        transport_bookings=transport_bookings,
        accommodation_bookings=accommodation_bookings
    )


@app.route('/my_accommodation', methods=['GET', 'POST'])
def my_accommodation():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch user accommodation
    cursor.execute("""
        SELECT * FROM accommodation_bookings a
        JOIN customers c ON a.user_id = c.customer_id
        WHERE c.first_name = %s
    """, (session['user'],))
    accommodations = cursor.fetchall()

    if request.method == 'POST':
        acc_id = request.form['acc_id']
        cursor.execute("CALL cancel_accommodation(%s)", (acc_id,))
        conn.commit()
        flash("Accommodation booking cancelled successfully!", "info")

    conn.close()
    return render_template('my_accommodation.html', accommodations=accommodations)


@app.route('/cancel_transport/<int:booking_id>')
def cancel_transport(booking_id):
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.callproc('cancel_transport', [booking_id])
    conn.commit()
    conn.close()

    flash("🚫 Transport booking cancelled!", "info")
    return redirect(url_for('view_bookings'))


@app.route('/cancel_accommodation/<int:booking_id>')
def cancel_accommodation(booking_id):
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.callproc('cancel_accommodation', [booking_id])
    conn.commit()
    conn.close()

    flash("🚫 Accommodation booking cancelled!", "info")
    return redirect(url_for('my_bookings'))


@app.route('/update_trip/<int:plan_id>', methods=['GET', 'POST'])
def update_trip(plan_id):
    if 'user_email' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        origin = request.form['origin']
        destination = request.form['destination']
        transport_type = request.form['transport_type']
        departure_date = request.form['departure_date']
        return_date = request.form['return_date']
        travellers = request.form['travellers']

        cursor.execute("""
            UPDATE travel_plans
            SET origin=%s, destination=%s, transport_type=%s,
                departure_date=%s, return_date=%s, travellers=%s
            WHERE id=%s AND user_email=%s
        """, (origin, destination, transport_type, departure_date, return_date, travellers, plan_id, session['user_email']))

        conn.commit()
        conn.close()
        flash("Booking updated successfully!", "success")
        return redirect(url_for('my_bookings'))

    # Fetch booking details for form
    cursor.execute("SELECT * FROM travel_plans WHERE id=%s AND user_email=%s", (plan_id, session['user_email']))
    booking = cursor.fetchone()
    conn.close()

    return render_template('update_trip.html', booking=booking)


# ==========================
# DELETE BOOKING
# ==========================
@app.route('/delete_trip/<int:plan_id>', methods=['GET'])
def delete_trip(plan_id):
    if 'user_email' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM travel_plans WHERE id=%s AND user_email=%s", (plan_id, session['user_email']))
    conn.commit()
  

    # Step 2: Reset AUTO_INCREMENT value
    cursor.callproc('reset_travel_plans_ai')
    conn.commit()
    conn.close()

    flash("Booking deleted successfully!", "info")
    return redirect(url_for('my_bookings'))



@app.route('/delete_accommodation/<int:booking_id>', methods=['GET'])
def delete_accommodation(booking_id):
    if 'user_email' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()

        # Step 1: Delete the record for the logged-in user only
    cursor.execute("""
            DELETE FROM accommodation_bookings
            WHERE booking_id = %s AND user_email = %s
        """, (booking_id, session['user_email']))
    conn.commit()

        # Step 2: Reset AUTO_INCREMENT safely
    cursor.callproc('reset_accommodation_ai')
    conn.commit()

    flash("🏨 Accommodation booking deleted successfully!", "info")

    cursor.close()
    conn.close()

    return redirect(url_for('my_bookings'))


# @app.route('/state/<int:state_id>')
# def state_details(state_id):   # 👈 changed name to match HTML
#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)

#     cursor.execute("SELECT name FROM states WHERE id = %s", (state_id,))
#     state = cursor.fetchone()

#     cursor.execute("""
#         SELECT attraction_id, name, category, location_details, how_to_reach,
#                weather_conditions, best_time_to_visit, opening_hours, entry_fee,
#                guide_information, registration_details
#         FROM attractions
#         WHERE state_id = %s
#     """, (state_id,))
#     attractions = cursor.fetchall()

#     conn.close()

#     return render_template('state_details.html', state=state, attractions=attractions)





@app.route('/state/<int:state_id>')
def state_details(state_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # get state name
    cursor.execute("SELECT * FROM states WHERE state_id = %s", (state_id,))
    state = cursor.fetchone()

    # fetch categories available for that state dynamically
    cursor.execute("""
        SELECT DISTINCT category 
        FROM attractions 
        WHERE state_id = %s
    """, (state_id,))
    categories = cursor.fetchall()

    conn.close()
    return render_template('state_details.html', state=state, categories=categories)


@app.route('/state/<int:state_id>/category/<category>')
def category_view(state_id, category):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM states WHERE state_id = %s", (state_id,))
    state = cursor.fetchone()

    cursor.execute("""
        SELECT * 
        FROM attractions 
        WHERE state_id = %s AND category = %s
    """, (state_id, category))
    attractions = cursor.fetchall()

    conn.close()
    return render_template('category_attractions.html', state=state, category=category, attractions=attractions)




@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'customer_id' not in session:
        flash("Please log in to access your profile!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch current user details
    cursor.execute("SELECT * FROM customers WHERE customer_id = %s", (session['customer_id'],))
    user = cursor.fetchone()

    if request.method == 'POST':
        # Update user info
        email = request.form['email']
        password = request.form['password']

        cursor.execute("""
            UPDATE customers
            SET email = %s, password = %s
            WHERE customer_id = %s
        """, (email, password, session['customer_id']))
        conn.commit()

        flash("✅ Profile updated successfully!", "success")

        # Refresh user info
        cursor.execute("SELECT * FROM customers WHERE customer_id = %s", (session['customer_id'],))
        user = cursor.fetchone()

    conn.close()
    return render_template('profile.html', user=user)





# -------------------------
# DELETE ACCOUNT
# -------------------------
@app.route('/delete_account', methods=['POST'])
def delete_account():
    if 'customer_id' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE customer_id = %s", (session['customer_id'],))
    conn.commit()
    conn.close()

    # Clear session
    session.pop('customer_id', None)
    session.pop('user', None)
    session.pop('user_email', None)

    flash("❌ Your account has been deleted.", "info")
    return redirect(url_for('login'))


@app.route('/update_accommodation/<int:booking_id>', methods=['GET', 'POST'])
def update_accommodation(booking_id):
    if 'user_email' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch the booking details for the logged-in user
    cursor.execute("""
        SELECT * FROM accommodation_bookings
        WHERE booking_id = %s AND user_email = %s
    """, (booking_id, session['user_email']))
    booking = cursor.fetchone()

    if not booking:
        flash("Booking not found or you are not authorized!", "danger")
        conn.close()
        return redirect(url_for('my_bookings'))

    if request.method == 'POST':
        # Update fields from the form
        accommodation_name = request.form['accommodation_name']
        check_in = request.form['check_in']
        check_out = request.form['check_out']
        guests = request.form['guests']

        cursor.execute("""
            UPDATE accommodation_bookings
            SET location = %s, checkin_date = %s, checkout_date = %s, rooms = %s
            WHERE booking_id = %s AND user_email = %s
        """, (accommodation_name, check_in, check_out, guests, booking_id, session['user_email']))
        conn.commit()

        flash("🏨 Booking updated successfully!", "success")
        conn.close()
        return redirect(url_for('my_bookings'))

    conn.close()
    return render_template('update_accommodation.html', booking=booking)

# -------------------------
# LOGOUT
# -------------------------
@app.route('/logout')
def logout():
    session.pop('customer_id', None)
    flash("You have been logged out!", "info")
    return redirect(url_for('login'))


if __name__ == "__main__":
    app.run(debug=True)
