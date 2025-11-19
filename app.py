from flask import Flask, render_template, send_from_directory, request, redirect, url_for, abort, make_response
from flask import g
import os, time, sqlite3
from pathlib import Path
from db import get_db, init_db

app = Flask(__name__)
ROOT = Path(__file__).parent
ASSETS_DIR = ROOT / 'assets'
DB_FILE = ROOT / 'learnup.db'

def ensure_db():
    need_init = not DB_FILE.exists()
    if not need_init:
        with sqlite3.connect(DB_FILE) as con:
            row = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'").fetchone()
            if not row:
                need_init = True
    if need_init:
        init_db()
ensure_db()

def current_user_id():
    return 1

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('/assets/<path:filename>')
def assets_file(filename):
    return send_from_directory(str(ASSETS_DIR), filename)

@app.route('/avatar/<int:user_id>')
def avatar(user_id):
    db = get_db()
    row = db.execute("SELECT avatar_blob FROM users WHERE id=?", (user_id,)).fetchone()
    if row and row['avatar_blob']:
        resp = make_response(row['avatar_blob'])
        resp.headers['Content-Type'] = 'image/jpeg'
        resp.headers['Cache-Control'] = 'no-store'
        return resp
    return send_from_directory(str(ASSETS_DIR), 'fake1.jpg')

@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    db = get_db()
    me = db.execute("SELECT * FROM users WHERE id=?", (current_user_id(),)).fetchone()
    stats = [
        {'label':'Cursos activos','value':3},
        {'label':'Horas estudio','value':12},
        {'label':'Racha','value':'5 días'},
        {'label':'Logros','value':len(db.execute("SELECT 1 FROM user_achievements WHERE user_id=?", (me['id'],)).fetchall())}
    ]
    courses = [
        {'title':'Python','progress':70},
        {'title':'Fundamentos de Web','progress':45},
        {'title':'Introducción a SQL','progress':15}
    ]
    activity = [
        {'what':'Completó “Funciones en Python”','when':'hoy'},
        {'what':'Subió tarea de HTML','when':'ayer'},
        {'what':'Obtuvo logro “Calentando”','when':'hace 3 días'}
    ]
    deadlines = [
        {'title':'Prueba de Python','due':'Diciembre 32'},
        {'title':'Proyecto mini web','due':'Febrero 30'}
    ]
    return render_template('dashboard.html', ts=int(time.time()), nav_avatar=url_for('avatar', user_id=me['id']),
                           stats=stats, courses=courses, activity=activity, deadlines=deadlines)


@app.route('/profile')
def profile():
    db = get_db()
    me = db.execute("SELECT * FROM users WHERE id=?", (current_user_id(),)).fetchone()
    peers = db.execute("SELECT * FROM users WHERE id<>? ORDER BY id", (me['id'],)).fetchall()
    owned = db.execute('''SELECT a.* FROM achievements a
                          JOIN user_achievements ua ON ua.ach_id=a.id
                          WHERE ua.user_id=? ORDER BY a.id''',(me['id'],)).fetchall()
    return render_template('profile.html', p=me, owned=owned, peers=peers,
                           ts=int(time.time()), nav_avatar=url_for('avatar', user_id=me['id']))

@app.route('/profile/edit', methods=['GET','POST'])
def profile_edit():
    db = get_db()
    me = db.execute("SELECT * FROM users WHERE id=?", (current_user_id(),)).fetchone()
    if request.method == 'POST':
        name = request.form.get('name','').strip() or me['name']
        role = request.form.get('role','').strip() or me['role']
        bio  = request.form.get('bio','').strip()
        avatar_file = request.files.get('avatar')
        if avatar_file and avatar_file.filename:
            blob = avatar_file.read()
            db.execute("UPDATE users SET name=?, role=?, bio=?, avatar_blob=? WHERE id=?", 
                       (name, role, bio, blob, me['id']))
        else:
            db.execute("UPDATE users SET name=?, role=?, bio=? WHERE id=?", 
                       (name, role, bio, me['id']))
        db.commit()
        return redirect(url_for('profile'))
    return render_template('edit_profile.html', p=me, ts=int(time.time()),
                           nav_avatar=url_for('avatar', user_id=me['id']))

@app.route('/u/<username>')
def peer_public(username):
    db = get_db()
    u = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if not u: abort(404)
    owned = db.execute('''SELECT a.* FROM achievements a
                          JOIN user_achievements ua ON ua.ach_id=a.id
                          WHERE ua.user_id=? ORDER BY a.id''',(u['id'],)).fetchall()
    owned = owned[:1]
    return render_template('profile_public.html', p=u, owned=owned,
                           ts=int(time.time()),
                           nav_avatar=url_for('avatar', user_id=current_user_id()))

@app.route('/rewards', methods=['GET','POST'])
def rewards():
    db = get_db()
    me_id = current_user_id()
    if request.method == 'POST':
        ach_id = int(request.form['ach_id'])
        op = request.form.get('op','grant')
        if op == 'remove':
            db.execute("DELETE FROM user_achievements WHERE user_id=? AND ach_id=?", (me_id, ach_id))
        else:
            db.execute("INSERT OR IGNORE INTO user_achievements (user_id, ach_id) VALUES (?,?)", (me_id, ach_id))
        db.commit()
        return redirect(url_for('rewards'))

    me = db.execute("SELECT * FROM users WHERE id=?", (me_id,)).fetchone()
    all_ach = db.execute("SELECT * FROM achievements ORDER BY id").fetchall()
    owned_ids = set([r['ach_id'] for r in db.execute("SELECT ach_id FROM user_achievements WHERE user_id=?", (me_id,)).fetchall()])
    return render_template('rewards.html', all_ach=all_ach, owned_ids=owned_ids,
                           ts=int(time.time()),
                           nav_avatar=url_for('avatar', user_id=me['id']))

@app.route('/files')
def files():
    db = get_db()
    me = db.execute("SELECT * FROM users WHERE id=?", (current_user_id(),)).fetchone()
    files = [
        {'name':'Plan_de_estudios.pdf','type':'PDF','href':'#'},
        {'name':'Intro_SQL.txt','type':'Texto','href':'#'},
        {'name':'Poster.png','type':'Imagen','href':'#'}
    ]
    return render_template('files.html', files=files, ts=int(time.time()),
                           nav_avatar=url_for('avatar', user_id=me['id']))
@app.route('/courses')
def courses():
    db = get_db()
    me = db.execute("SELECT * FROM users WHERE id=?", (current_user_id(),)).fetchone()
    items = [
        {'title':'Python','status':'En curso'},
        {'title':'Introducción a MySQL','status':'Al Pendiente'},
        {'title':'Fundamentos de Web','status':'Completado'}
    ]
    return render_template('courses.html', items=items,
                           ts=int(time.time()),
                           nav_avatar=url_for('avatar', user_id=me['id']))

if __name__ == "__main__":
    app.run(debug=True)
