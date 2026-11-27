import hmac
import os
from datetime import datetime, timezone

from flask import Flask,render_template,request,redirect,url_for,flash
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_login import UserMixin
from werkzeug.security import generate_password_hash,check_password_hash
from flask_login import login_user,logout_user,LoginManager
from flask_login import login_required


app = Flask(__name__, instance_path="/tmp/farm-management-instance") if os.environ.get("VERCEL") else Flask(__name__)
production = bool(os.environ.get("VERCEL")) or os.environ.get("APP_ENV", "").lower() == "production"
secret_key = os.environ.get("SECRET_KEY")
database_url = os.environ.get("DATABASE_URL")
invite_code = os.environ.get("FARM_SIGNUP_CODE")

if production and not secret_key:
    raise RuntimeError("Set SECRET_KEY before starting in production.")
if production and not database_url:
    raise RuntimeError("Set DATABASE_URL to a PostgreSQL or MySQL database before starting.")

if production and not invite_code:
    raise RuntimeError("Set FARM_SIGNUP_CODE before starting in production.")

app.secret_key = secret_key or "local-development-only-change-before-deploying"
database_url = database_url or "sqlite:///farmers.db"
if database_url.startswith("mysql://"):
    database_url = database_url.replace("mysql://", "mysql+pymysql://", 1)
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["FARM_SIGNUP_REQUIRED"] = bool(invite_code)
app.config["SESSION_COOKIE_SECURE"] = production
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
CSRFProtect(app)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# this is for getting unique user access
login_manager=LoginManager(app)
login_manager.login_view='login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id)) if user_id.isdecimal() else None

db=SQLAlchemy(app)


@app.cli.command("init-db")
def init_db():
    """Create the tables and seed the farm types used by the registration form."""
    db.create_all()
    if Farming.query.count() == 0:
        db.session.add_all(
            Farming(farmingtype=name)
            for name in ("Crop Farming", "Dairy Farming", "Poultry Farming", "Fish Farming")
        )
        db.session.commit()

# here we will create db models that is tables
class Test(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100))

class Farming(db.Model):
    fid=db.Column(db.Integer,primary_key=True)
    farmingtype=db.Column(db.String(100))


class Addagroproducts(db.Model):
    username=db.Column(db.String(50))
    email=db.Column(db.String(50))
    pid=db.Column(db.Integer,primary_key=True)
    productname=db.Column(db.String(100))
    productdesc=db.Column(db.String(300))
    price=db.Column(db.Integer)



class Trig(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    fid=db.Column(db.String(100))
    action=db.Column(db.String(100))
    timestamp=db.Column(db.String(100))


class User(UserMixin,db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(50))
    email=db.Column(db.String(50),unique=True)
    password=db.Column(db.String(1000))

class Register(db.Model):
    rid=db.Column(db.Integer,primary_key=True)
    farmername=db.Column(db.String(50))
    nidnumber=db.Column(db.String(50))
    age=db.Column(db.Integer)
    gender=db.Column(db.String(50))
    phonenumber=db.Column(db.String(50))
    address=db.Column(db.String(50))
    farming=db.Column(db.String(50))

    

def record_farmer_change(farmer_id, action):
    if db.engine.dialect.name == "mysql":
        return  # The original MySQL schema manages this with database triggers.
    db.session.add(Trig(
        fid=str(farmer_id),
        action=action,
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    ))


@app.route('/')
def index(): 
    return render_template('index.html')

@app.route('/farmerdetails')
@login_required
def farmerdetails():
    # query=db.engine.execute(f"SELECT * FROM `register`") 
    query=Register.query.all()
    return render_template('farmerdetails.html',query=query)

@app.route('/agroproducts')
def agroproducts():
    # query=db.engine.execute(f"SELECT * FROM `addagroproducts`") 
    query=Addagroproducts.query.all()
    return render_template('agroproducts.html',query=query)

@app.route('/addagroproduct',methods=['POST','GET'])
@login_required
def addagroproduct():
    if request.method=="POST":
        username=request.form.get('username')
        email=request.form.get('email')
        productname=request.form.get('productname')
        productdesc=request.form.get('productdesc')
        price=request.form.get('price')
        products=Addagroproducts(username=username,email=email,productname=productname,productdesc=productdesc,price=price)
        db.session.add(products)
        db.session.commit()
        flash("Product Added","info")
        return redirect('/agroproducts')
   
    return render_template('addagroproducts.html')

@app.route('/triggers')
@login_required
def triggers():
    # query=db.engine.execute(f"SELECT * FROM `trig`") 
    query=Trig.query.all()
    return render_template('triggers.html',query=query)

@app.route('/addfarming',methods=['POST','GET'])
@login_required
def addfarming():
    if request.method=="POST":
        farmingtype=request.form.get('farming')
        query=Farming.query.filter_by(farmingtype=farmingtype).first()
        if query:
            flash("Farming Type Already Exist","warning")
            return redirect('/addfarming')
        dep=Farming(farmingtype=farmingtype)
        db.session.add(dep)
        db.session.commit()
        flash("Farming Addes","success")
    return render_template('farming.html')




@app.post("/delete/<int:rid>")
@login_required
def delete(rid):
    # db.engine.execute(f"DELETE FROM `register` WHERE `register`.`rid`={rid}")
    post = db.get_or_404(Register, rid)
    record_farmer_change(post.rid, "FARMER DELETED")
    db.session.delete(post)
    db.session.commit()
    flash("Slot Deleted Successful","warning")
    return redirect('/farmerdetails')


@app.route("/edit/<int:rid>",methods=['POST','GET'])
@login_required
def edit(rid):
    # farming=db.engine.execute("SELECT * FROM `farming`") 
    if request.method=="POST":
        farmername=request.form.get('farmername')
        nidnumber=request.form.get('nidnumber')
        age=request.form.get('age')
        gender=request.form.get('gender')
        phonenumber=request.form.get('phonenumber')
        address=request.form.get('address')
        farmingtype=request.form.get('farmingtype')     
        # query=db.engine.execute(f"UPDATE `register` SET `farmername`='{farmername}',`nidnumber`='{nidnumber}',`age`='{age}',`gender`='{gender}',`phonenumber`='{phonenumber}',`address`='{address}',`farming`='{farmingtype}'")
        post = db.get_or_404(Register, rid)
        post.farmername=farmername
        post.nidnumber=nidnumber
        post.age=age
        post.gender=gender
        post.phonenumber=phonenumber
        post.address=address
        post.farming=farmingtype
        record_farmer_change(post.rid, "FARMER UPDATED")
        db.session.commit()
        flash("Slot is Updates","success")
        return redirect('/farmerdetails')
    posts = db.get_or_404(Register, rid)
    farming=Farming.query.all()
    return render_template('edit.html',posts=posts,farming=farming)


@app.route('/signup',methods=['POST','GET'])
def signup():
    if request.method == "POST":
        if invite_code and not hmac.compare_digest(
            invite_code.encode(), request.form.get("invite_code", "").encode()
        ):
            flash("Enter a valid staff invitation code.", "warning")
            return render_template("signup.html")
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password")
        if not username or not email or not password or len(password) < 8:
            flash("Enter a username, email, and password with at least 8 characters.", "warning")
            return render_template('signup.html')
        user=User.query.filter_by(email=email).first()
        if user:
            flash("Email Already Exist","warning")
            return render_template('signup.html')
        # new_user=db.engine.execute(f"INSERT INTO `user` (`username`,`email`,`password`) VALUES ('{username}','{email}','{encpassword}')")

        # this is method 2 to save data in db
        newuser=User(username=username,email=email,password=generate_password_hash(password))
        db.session.add(newuser)
        db.session.commit()
        flash("Signup Succes Please Login","success")
        return render_template('login.html')

          

    return render_template('signup.html')

@app.route('/login',methods=['POST','GET'])
def login():
    if request.method == "POST":
        email=(request.form.get('email') or "").strip().lower()
        password=request.form.get('password')
        user=User.query.filter_by(email=email).first()

        password_matches = False
        if user:
            try:
                password_matches = check_password_hash(user.password, password or "")
            except (TypeError, ValueError):
                password_matches = False

            # Upgrade accounts created by older versions that stored plaintext passwords.
            if (not password_matches and user.password and password and '$' not in user.password
                    and hmac.compare_digest(user.password.encode(), password.encode())):
                user.password = generate_password_hash(password)
                db.session.commit()
                password_matches = True

        if user and password_matches:
            login_user(user)
            flash("Login Success","primary")
            return redirect(url_for('index'))
        else:
            flash("invalid credentials","warning")
            return render_template('login.html')    

    return render_template('login.html')

@app.post('/logout')
@login_required
def logout():
    logout_user()
    flash("Logout SuccessFul","warning")
    return redirect(url_for('login'))



@app.route('/register',methods=['POST','GET'])
@login_required
def register():
    farming=Farming.query.all()
    if request.method=="POST":
        farmername=request.form.get('farmername')
        nidnumber=request.form.get('nidnumber')
        age=request.form.get('age')
        gender=request.form.get('gender')
        phonenumber=request.form.get('phonenumber')
        address=request.form.get('address')
        farmingtype=request.form.get('farmingtype')     
        query=Register(farmername=farmername,nidnumber=nidnumber,age=age,gender=gender,phonenumber=phonenumber,address=address,farming=farmingtype)
        db.session.add(query)
        db.session.flush()
        record_farmer_change(query.rid, "FARMER INSERTED")
        db.session.commit()
        # query=db.engine.execute(f"INSERT INTO `register` (`farmername`,`nidnumber`,`age`,`gender`,`phonenumber`,`address`,`farming`) VALUES ('{farmername}','{nidnumber}','{age}','{gender}','{phonenumber}','{address}','{farmingtype}')")
        # flash("Your Record Has Been Saved","success")
        return redirect('/farmerdetails')
    return render_template('farmer.html',farming=farming)

@app.route('/test')
def test():
    try:
        Test.query.all()
        return 'My database is Connected'
    except:
        return 'My db is not Connected'


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
