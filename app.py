
from flask import Flask, request, redirect, session, render_template_string
import sqlite3

app = Flask(__name__)
app.secret_key = "abc123"


# =========================
# Create Database
# =========================

def create_database():

    conn = sqlite3.connect("student.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()


create_database()


# =========================
# Common CSS Style
# =========================

STYLE = """

<style>

*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:Arial;
}

body{
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    background:linear-gradient(135deg,#667eea,#764ba2);
    overflow:hidden;
}

.container{
    width:350px;
    padding:40px;
    background:rgba(255,255,255,0.15);
    border-radius:20px;
    backdrop-filter:blur(10px);
    box-shadow:0 8px 32px rgba(0,0,0,0.3);
    animation:fadeIn 1s ease;
}

h1{
    text-align:center;
    color:white;
    margin-bottom:25px;
}

input{
    width:100%;
    padding:12px;
    margin:10px 0;
    border:none;
    border-radius:10px;
    outline:none;
    font-size:16px;
}

button{
    width:100%;
    padding:12px;
    border:none;
    border-radius:10px;
    background:#ff9800;
    color:white;
    font-size:18px;
    cursor:pointer;
    transition:0.3s;
}

button:hover{
    transform:scale(1.05);
    background:#ff5722;
}

a{
    color:white;
    text-decoration:none;
}

p{
    text-align:center;
    margin-top:15px;
    color:#ffdddd;
}

.link{
    text-align:center;
    margin-top:20px;
}

@keyframes fadeIn{

    from{
        opacity:0;
        transform:translateY(-30px);
    }

    to{
        opacity:1;
        transform:translateY(0px);
    }

}

</style>

"""


# =========================
# Home Page
# =========================

@app.route('/')
def home():
    return redirect('/register')


# =========================
# Register Page
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    message = ""

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("student.db")
        cursor = conn.cursor()

        # Check existing email
        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            message = "Email already registered"

        else:

            cursor.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name,email,password)
            )

            conn.commit()
            conn.close()

            return redirect('/login')

    return render_template_string(f"""

    <!DOCTYPE html>
    <html>
    <head>
        <title>Register</title>
        {STYLE}
    </head>

    <body>

        <div class="container">

            <h1>Register</h1>

            <form method="POST">

                <input type="text"
                       name="name"
                       placeholder="Enter Name"
                       required>

                <input type="email"
                       name="email"
                       placeholder="Enter Email"
                       required>

                <input type="password"
                       name="password"
                       placeholder="Enter Password"
                       required>

                <button type="submit">
                    Register
                </button>

            </form>

            <p>{{{{ message }}}}</p>

            <div class="link">

                <a href="/login">
                    Already have account? Login
                </a>

            </div>

        </div>

    </body>
    </html>

    """, message=message)


# =========================
# Login Page
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    message = ""

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("student.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email,password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            session['name'] = user[1]

            return redirect('/dashboard')

        else:

            message = "Invalid Email or Password"

    return render_template_string(f"""

    <!DOCTYPE html>
    <html>
    <head>
        <title>Login</title>
        {STYLE}
    </head>

    <body>

        <div class="container">

            <h1>Login</h1>

            <form method="POST">

                <input type="email"
                       name="email"
                       placeholder="Enter Email"
                       required>

                <input type="password"
                       name="password"
                       placeholder="Enter Password"
                       required>

                <button type="submit">
                    Login
                </button>

            </form>

            <p>{{{{ message }}}}</p>

            <div class="link">

                <a href="/register">
                    Create New Account
                </a>

            </div>

        </div>

    </body>
    </html>

    """, message=message)


# =========================
# Dashboard
# =========================

@app.route('/dashboard')
def dashboard():

    if 'name' in session:

        return render_template_string(f"""

        <!DOCTYPE html>
        <html>
        <head>
            <title>Dashboard</title>
            {STYLE}
        </head>

        <body>

            <div class="container">

                <h1>
                    Welcome {{{{ name }}}}
                </h1>

                <p style="color:white; font-size:18px;">
                    Login Successful 🎉
                </p>

                <br><br>

                <div style="text-align:center;">

                    <a href="/logout">

                        <button style="
                            background:red;
                            width:150px;
                            font-size:18px;
                        ">
                            Logout
                        </button>

                    </a>

                </div>

            </div>

        </body>
        </html>

        """, name=session['name'])

    return redirect('/login')


# =========================
# Logout
# =========================

@app.route('/logout')
def logout():

    session.pop('name', None)

    return redirect('/login')


# =========================
# Run App
# =========================

if __name__ == "__main__":

    app.run(debug=True)
