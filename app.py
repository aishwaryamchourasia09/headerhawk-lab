from flask import Flask, request, render_template_string, make_response
import datetime, os

app = Flask(__name__)

PAGE = '''
<title>HeaderHawk Security Test Lab</title>
<style>
 body{font-family:monospace;background:#0d1117;color:#c9d1d9;padding:20px}
 input,button{background:#161b22;color:#c9d1d9;border:1px solid #30363d;padding:8px}
 .err{color:#f85149} .warn{color:#d29922} .ok{color:#3fb950}
 pre{background:#161b22;padding:10px;border:1px solid #30363d}
</style>
<h1>HeaderHawk Security Test Lab</h1>
<p>Built by aishwaryamchourasia09 for testing HeaderHawk scanner</p>

<h3>1. Login Test - SQLi</h3>
<form method="POST" action="/login">
User: <input name="user" value="admin' OR '1'='1"> 
Pass: <input name="pass" type="password">
<button>Login</button>
</form>

<h3>2. Search Test - XSS</h3>
<form method="GET" action="/search">
Query: <input name="q" value="<script>alert('XSS')</script>">
<button>Search</button>
</form>

<h3>3. Attack Logs</h3>
<pre>{{logs}}</pre>
'''

def log_attack(data):
    with open("attacks.log", "a") as f:
        f.write(f"[{datetime.datetime.now()}] {data}\n")

@app.route('/')
def index():
    if not os.path.exists("attacks.log"): open("attacks.log", "w").close()
    logs = open("attacks.log").read()
    resp = make_response(render_template_string(PAGE, logs=logs))
    resp.headers['Server'] = 'Apache/2.2.22 (Ubuntu)'
    resp.headers['X-Powered-By'] = 'PHP/5.4.0'
    resp.headers['X-XSS-Protection'] = '0'
    return resp

@app.route('/login', methods=['POST'])
def login():
    user = request.form['user']
    log_attack(f"LOGIN: {user}")
    if "' OR '1'='1" in user:
        return "<p class=err>[ERROR] SQL Syntax Error</p><p class=warn>Query: SELECT * FROM users WHERE user='" + user + "'</p>"
    return "<p class=err>Login failed</p>"

@app.route('/search')
def search():
    q = request.args.get('q', '')
    log_attack(f"SEARCH: {q}")
    if '<script>' in q:
        return f"<p class=err>[CRITICAL] XSS Detected</p><p class=warn>Reflected: {q}</p>"
    return f"<p class=ok>Results for: {q}</p>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
