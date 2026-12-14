from flask import Flask,request,redirect,session,render_template_string,url_for
from werkzeug.security import generate_password_hash,check_password_hash
import sqlite3,secrets,os,shutil

app=Flask(__name__)
DB="smart_hub.db"
PASS=".owner_password"
KEY=".secret_key"

if not os.path.exists(KEY):
    open(KEY,"w").write(secrets.token_hex(32))
app.secret_key=os.environ.get("SECRET_KEY") or open(KEY).read()

os.makedirs("static",exist_ok=True)

assets = [
    ("../smart/static/smart-512.png","static/social-logo.png"),
    ("../SMART_Music/static/smart-music-logo.svg","static/music-logo.svg")
]
for source,dest in assets:
    if os.path.exists(source):
        shutil.copy2(source,dest)

if os.environ.get("OWNER_PASSWORD"):
    open(PASS,"w").write(generate_password_hash(os.environ["OWNER_PASSWORD"]))
elif not os.path.exists(PASS):
    p=secrets.token_urlsafe(12)
    open(PASS,"w").write(generate_password_hash(p))
    print("\nSMART HUB OWNER PASSWORD:",p,"\nSAVE THIS PASSWORD!\n")

db=sqlite3.connect(DB)
db.execute("CREATE TABLE IF NOT EXISTS apps(id INTEGER PRIMARY KEY,name TEXT,url TEXT)")
db.execute("INSERT OR IGNORE INTO apps(id,name,url) VALUES(1,'SMART Social','https://smart-5xes.onrender.com')")
db.execute("INSERT OR IGNORE INTO apps(id,name,url) VALUES(2,'VYLO Music','')")
db.execute("INSERT OR IGNORE INTO apps(id,name,url) VALUES(3,'SMART TRADE AI','http://127.0.0.1:8080')")
db.commit()
db.close()

PAGE = '\n<!doctype html>\n<html lang="en">\n<head>\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>SMART HUB</title>\n<style>\n*{box-sizing:border-box}\nbody{margin:0;background:#050522;color:white;font-family:Arial,sans-serif}\nbody:before{content:"";position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 10% 5%,#1428a866,transparent 35%),radial-gradient(ellipse at 90% 30%,#5912b955,transparent 35%);z-index:-1}\nmain{max-width:1050px;margin:auto;padding:18px}\nheader{display:flex;align-items:center;gap:14px;padding:12px 0 22px;border-bottom:1px solid #5429c9}\n.brand-logo{width:76px;height:76px;border-radius:22px;display:grid;place-items:center;font-size:48px;font-weight:900;background:linear-gradient(135deg,#fb00e9,#153bff,#00dfff);box-shadow:0 0 22px #4c5dff}\n.brand-title{font-size:clamp(24px,5vw,43px);font-weight:900;letter-spacing:2px}\n.tagline{color:#c9d5ff;font-size:14px;margin-top:5px}\n.owner{margin-left:auto;border:2px solid #8d35ff;border-radius:30px;padding:10px;color:#ffe54d;font-weight:bold;white-space:nowrap}\nh2{font-size:27px}\n.panel{border-radius:27px;padding:22px;margin:24px 0;border:2px solid #25dfff;box-shadow:0 0 22px #142fff66;overflow:hidden}\n.payments{background:linear-gradient(110deg,#6c12db,#063dbd,#00a8dc)}\n.payments h2{margin:0 0 12px}\n.payments p{color:#e4eaff;line-height:1.55}\n.pay-icon{font-size:55px}\n.pay-link,.open,.create-button{display:inline-block;padding:14px 20px;border-radius:30px;text-decoration:none;font-weight:bold;color:white;background:linear-gradient(100deg,#e900e9,#174dff,#00cfff);box-shadow:0 5px 15px #08082d}\n.section-title{font-size:clamp(25px,5vw,37px);margin:30px 0 18px}\n.app-card{padding:20px;border-radius:27px;margin:18px 0;border:2px solid;overflow:hidden}\n.social{background:linear-gradient(110deg,#0873d8,#061a88);border-color:#00dfff}\n.music{background:linear-gradient(110deg,#00a52c,#003c32);border-color:#24ff67}\n.app-head{display:flex;align-items:center;gap:18px}\n.app-logo{width:105px;height:105px;object-fit:contain;border-radius:22px;background:#05051c;padding:5px}\n.app-name{font-size:25px;font-weight:bold}\n.signature{color:#dce7ff;margin-top:8px}\n.status{margin:18px 0 12px;color:#c8f8ff;font-size:14px}\ninput{width:100%;padding:15px;margin:8px 0;background:#050d2d;border:1px solid #6574d0;border-radius:15px;color:white;font-size:15px}\nbutton{border:0;border-radius:15px;padding:14px 19px;font-weight:bold;font-size:15px;cursor:pointer}\n.save{background:#ffffff25;color:white}\n.create{background:linear-gradient(110deg,#ec00b5,#7223e9,#073ee0);border:2px solid #f14aff}\n.create h2{margin-top:0}\n.create p{color:#f1dcff}\n.create button{background:white;color:#5722a5}\n.footer{text-align:center;color:#d05aff;font-size:20px;font-weight:bold;padding:30px 0}\n.login{max-width:430px;margin:45px auto;padding:22px;border-radius:22px;background:#17164b}\n.login button{width:100%;background:linear-gradient(90deg,#00cfff,#9a28ef);color:white}\n.logout{color:#c9d5ff}\n@media(min-width:700px){main{padding:25px}.payments{padding:30px}.app-card{padding:25px}}\n@media(max-width:420px){main{padding:13px}.brand-logo{width:58px;height:58px;font-size:36px}.app-logo{width:78px;height:78px}.app-name{font-size:21px}.panel{padding:17px}}\n\n.app-card,.create{position:relative}\n.art{position:absolute;right:20px;top:25px;width:145px;height:125px;opacity:.8;pointer-events:none}\n.art svg{width:100%;height:100%;filter:drop-shadow(0 0 12px currentColor)}\n.social .art{color:#38caff}\n.music .art{color:#27ff91}\n.create .art{color:#ffb7ff;top:45px;width:155px;height:140px}\n.app-head,.status,.app-card form,.app-card>a{position:relative;z-index:1}\n.app-head{padding-right:100px}\n@media(max-width:480px){\n .art{width:105px;height:100px;right:10px;top:15px;opacity:.55}\n .app-head{padding-right:65px}\n .create .art{width:110px;height:110px;right:8px;top:45px}\n}\n</style>\n</head>\n<body><main>\n<header>\n<div class="brand-logo">S</div>\n<div><div class="brand-title">SMART HUB</div><div class="tagline">One company. Many possibilities.</div></div>\n<div class="owner">👑 OWNER</div>\n</header>\n\n{% if not logged %}\n<div class="login">\n<h2>Owner access</h2>\n<form method="post">\n<input type="password" name="password" placeholder="Owner password" required>\n<button>Enter SMART HUB</button>\n</form>\n</div>\n{% else %}\n\n<section class="panel payments">\n<div class="pay-icon">💳 📱 💰</div>\n<h2>SMART Payments Centre</h2>\n<p>Manage payments, subscriptions and payout records from our apps.</p>\n<a class="pay-link" href="/payments">Open Payments Centre →</a>\n<p>🛡️ Secure &amp; Trusted</p>\n</section>\n\n<h2 class="section-title">🚀 My applications</h2>\n\n{% for x in apps %}\n<div class="app-card {% if \'Social\' in x[1] %}social{% else %}music{% endif %}">\n<div class="app-head">\n{% if \'Social\' in x[1] %}\n<img class="app-logo" src="/static/social-logo.png" alt="SMART Social logo">\n{% elif \'Music\' in x[1] %}\n<img class="app-logo" src="/static/music-logo.svg" alt="VYLO Music logo">\n{% else %}\n<div class="brand-logo">S</div>\n{% endif %}\n<div><div class="app-name">{{x[1]}}</div><div class="signature">From SMART</div></div>\n</div>\n{% if \'Social\' in x[1] %}\n<div class="art"><svg viewBox="0 0 180 130" fill="none" xmlns="http://www.w3.org/2000/svg">\n<circle cx="88" cy="34" r="19" fill="#39C9FF"/><circle cx="43" cy="48" r="14" fill="#168BFF"/><circle cx="137" cy="48" r="14" fill="#168BFF"/>\n<path d="M49 112V96C49 72 65 58 88 58C111 58 127 72 127 96V112H49Z" fill="#20AFFF"/>\n<path d="M10 112V94C10 77 22 66 43 66C53 66 60 70 65 76C56 86 54 98 54 112H10Z" fill="#0877D9"/>\n<path d="M126 76C132 70 137 66 147 66C168 66 180 77 180 94V112H126C126 98 124 86 126 76Z" fill="#0877D9"/>\n</svg></div>\n{% else %}\n<div class="art"><svg viewBox="0 0 180 130" fill="none" xmlns="http://www.w3.org/2000/svg">\n<path d="M37 51C37 20 60 8 90 8C120 8 143 20 143 51V77C143 94 131 105 115 105H65C49 105 37 94 37 77V51Z" stroke="#42FF9C" stroke-width="13"/>\n<path d="M24 65C11 65 8 76 8 89C8 105 18 115 35 115H48V67H35C30 67 27 66 24 65Z" fill="#16C978"/>\n<path d="M156 65C169 65 172 76 172 89C172 105 162 115 145 115H132V67H145C150 67 153 66 156 65Z" fill="#16C978"/>\n<path d="M57 123H123" stroke="#8BFFD0" stroke-width="5" stroke-linecap="round"/>\n<path d="M67 0V18M82 0V13M97 0V13M112 0V18" stroke="#35FF9C" stroke-width="4" stroke-linecap="round"/>\n</svg></div>\n{% endif %}\n<div class="status">{% if x[2] %}● Website configured{% else %}⚠ Website not configured{% endif %}</div>\n{% if x[2] %}<a class="open" href="{{x[2]}}">Open app →</a>{% endif %}\n<form method="post" action="/update/{{x[0]}}">\n<input name="url" value="{{x[2]}}" placeholder="Paste app website URL">\n<button class="save">Save website</button>\n</form>\n</div>\n{% endfor %}\n\n<section class="panel create">\n<div class="art"><svg viewBox="0 0 180 140" fill="none" xmlns="http://www.w3.org/2000/svg">\n<path d="M87 92C63 68 84 24 135 7C143 56 121 94 87 92Z" fill="#FFECFF" stroke="#FF7BFA" stroke-width="5"/>\n<circle cx="119" cy="39" r="12" fill="#5426C9" stroke="#72E8FF" stroke-width="5"/>\n<path d="M88 91L65 112L67 83L88 91Z" fill="#FF4CCB"/>\n<path d="M89 94L111 119L115 89L89 94Z" fill="#26CFFF"/>\n<path d="M73 109C66 120 64 130 70 137C80 132 86 123 88 111Z" fill="#FFB52E"/>\n<path d="M62 111C50 119 48 127 53 132C64 128 69 121 73 111Z" fill="#FF4DCA"/>\n<circle cx="31" cy="108" r="13" fill="#7B51FF" opacity=".8"/><circle cx="46" cy="91" r="8" fill="#B8A2FF"/>\n</svg></div><h2>✨ Create a new SMART app</h2>\n<p>Turn your ideas into reality with SMART.</p>\n<form method="post" action="/add">\n<input name="name" placeholder="Application name" required>\n<input name="url" placeholder="Website URL (optional)">\n<button>Create application +</button>\n</form>\n</section>\n\n<p><a class="logout" href="/logout">Log out</a></p>\n{% endif %}\n<footer class="footer">👑 S &nbsp; From SMART</footer>\n</main></body></html>\n'

@app.route("/",methods=["GET","POST"])
def home():
    if request.method=="POST":
        saved=open(PASS).read()
        if check_password_hash(saved,request.form.get("password","")):
            session["owner"]=True
        else:
            return "Incorrect owner password. Go back and try again.",401
    db=sqlite3.connect(DB)
    apps=db.execute("SELECT * FROM apps ORDER BY id").fetchall()
    db.close()
    return render_template_string(PAGE,logged=session.get("owner"),apps=apps)

@app.post("/add")
def add():
    if not session.get("owner"): return redirect("/")
    db=sqlite3.connect(DB)
    db.execute("INSERT INTO apps(name,url) VALUES(?,?)",(request.form["name"],request.form.get("url","")))
    db.commit()
    db.close()
    return redirect("/")

@app.post("/update/<int:i>")
def update(i):
    if not session.get("owner"): return redirect("/")
    db=sqlite3.connect(DB)
    db.execute("UPDATE apps SET url=? WHERE id=?",(request.form.get("url",""),i))
    db.commit()
    db.close()
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/payments")
def payments():
    if not session.get("owner"):
        return redirect("/")

    music_payments=[]
    subscriptions=[]
    payouts=[]
    test_total=0
    verified_total=0
    social_requests=[]
    music_error=""
    social_error=""

    music_db=os.path.expanduser("~/SMART_Music/private_payments/payments.sqlite3")
    social_db=os.path.expanduser("~/smart/smart.db")

    try:
        c=sqlite3.connect(music_db)
        c.row_factory=sqlite3.Row
        music_payments=c.execute(
            "SELECT id,username,package,amount_kes,status,provider,created_at FROM payments ORDER BY id DESC LIMIT 100"
        ).fetchall()
        subscriptions=c.execute(
            "SELECT username,package,status,current_period_end FROM subscriptions ORDER BY id DESC LIMIT 50"
        ).fetchall()
        payouts=c.execute(
            "SELECT destination,amount_kes,status,note,created_at FROM payout_log ORDER BY id DESC LIMIT 50"
        ).fetchall()
        test_total=c.execute(
            "SELECT COALESCE(SUM(amount_kes),0) FROM payments WHERE status='test_confirmed'"
        ).fetchone()[0]
        verified_total=c.execute(
            "SELECT COALESCE(SUM(amount_kes),0) FROM payments WHERE lower(status) IN ('confirmed','paid','success','succeeded')"
        ).fetchone()[0]
        c.close()
    except Exception as e:
        music_error=str(e)

    try:
        c=sqlite3.connect(social_db)
        c.row_factory=sqlite3.Row
        social_requests=c.execute(
            "SELECT id,user_id,interest,created_at FROM premium_requests ORDER BY id DESC LIMIT 50"
        ).fetchall()
        c.close()
    except Exception as e:
        social_error=str(e)

    page="""<!doctype html><html><head>
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>SMART HUB Payments</title>
    <style>
    body{margin:0;padding:20px;background:#101044;color:white;font-family:Arial}
    main{max-width:1000px;margin:auto}
    a{color:#8deaff}
    .card{background:#ffffff15;border:1px solid #ffffff30;border-radius:16px;padding:17px;margin:14px 0;overflow:auto}
    .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px}
    .stat{background:linear-gradient(135deg,#643bcb,#087fae);padding:18px;border-radius:15px}
    .number{font-size:25px;font-weight:bold;margin-top:8px}
    table{width:100%;border-collapse:collapse;min-width:520px}
    th,td{text-align:left;padding:10px;border-bottom:1px solid #ffffff25;font-size:13px}
    th{color:#9deaff}
    .note{color:#c5c9ed;font-size:13px;line-height:1.5}
    </style></head><body><main>
    <p><a href="/">← Back to SMART HUB</a></p>
    <h1>💳 SMART Payments</h1>
    <p class="note">Central payment records for SMART products. This dashboard only reads existing records.</p>
    <div class="stats">
      <div class="stat">Verified payment records<div class="number">KSh {{verified_total}}</div></div>
      <div class="stat">Test payment records<div class="number">KSh {{test_total}}</div></div>
      <div class="stat">Music payments<div class="number">{{payment_count}}</div></div>
      <div class="stat">Social Premium requests<div class="number">{{social_count}}</div></div>
    </div>
    <section class="card"><h2>🎵 VYLO Music · Payments</h2>
    {% if music_error %}<p>{{music_error}}</p>{% endif %}
    <table><tr><th>Member</th><th>Pack</th><th>Amount</th><th>Status</th><th>Provider</th><th>Date</th></tr>
    {% for x in payments %}<tr><td>{{x.username}}</td><td>{{x.package}}</td><td>KSh {{x.amount_kes}}</td><td>{{x.status}}</td><td>{{x.provider}}</td><td>{{x.created_at}}</td></tr>{% else %}<tr><td colspan="6">No payment records yet.</td></tr>{% endfor %}
    </table></section>
    <section class="card"><h2>📅 VYLO Music · Subscriptions</h2>
    <table><tr><th>Member</th><th>Pack</th><th>Status</th><th>Period ends</th></tr>
    {% for x in subscriptions %}<tr><td>{{x.username}}</td><td>{{x.package}}</td><td>{{x.status}}</td><td>{{x.current_period_end}}</td></tr>{% else %}<tr><td colspan="4">No subscriptions yet.</td></tr>{% endfor %}
    </table></section>
    <section class="card"><h2>💸 VYLO Music · Payout notes</h2>
    <table><tr><th>Destination</th><th>Amount</th><th>Status</th><th>Note</th><th>Date</th></tr>
    {% for x in payouts %}<tr><td>{{x.destination}}</td><td>KSh {{x.amount_kes}}</td><td>{{x.status}}</td><td>{{x.note}}</td><td>{{x.created_at}}</td></tr>{% else %}<tr><td colspan="5">No payout notes yet.</td></tr>{% endfor %}
    </table></section>
    <section class="card"><h2>🌐 SMART Social · Premium requests</h2>
    <p class="note">These are interest requests, not payments. SMART Social checkout is not active.</p>
    {% if social_error %}<p>{{social_error}}</p>{% endif %}
    <table><tr><th>Request</th><th>User ID</th><th>Interest</th><th>Date</th></tr>
    {% for x in social_requests %}<tr><td>{{x.id}}</td><td>{{x.user_id}}</td><td>{{x.interest}}</td><td>{{x.created_at}}</td></tr>{% else %}<tr><td colspan="4">No Premium requests yet.</td></tr>{% endfor %}
    </table></section>
    <p class="note">Test records are not real earnings. Payout notes do not transfer money. Real payments require an approved payment provider and verified transactions.</p>
    <p><a href="/">← Return to SMART HUB</a></p>
    <footer style="text-align:center;color:#b8b9e9;margin:30px">From SMART</footer>
    </main></body></html>"""

    return render_template_string(
        page,payments=music_payments,subscriptions=subscriptions,
        payouts=payouts,test_total=test_total,verified_total=verified_total,
        payment_count=len(music_payments),social_count=len(social_requests),
        social_requests=social_requests,music_error=music_error,
        social_error=social_error
    )


if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",8090)))
