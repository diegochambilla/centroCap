from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.database import get_db_connection
from utils.helpers import login_required
from werkzeug.security import generate_password_hash
import sqlite3  # ✅ IMPORTAR SQLITE3

bp = Blueprint('usuarios_controller', __name__)

@bp.route('/')
@login_required
def index():
    conn = get_db_connection()
    usuarios = conn.execute('SELECT * FROM usuarios').fetchall()
    conn.close()
    return render_template('usuarios/list.html', usuarios=usuarios)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        usuario = request.form['usuario']
        correo = request.form['correo']
        celular = request.form['celular']
        contraseña = request.form['contraseña']
        confirmar = request.form['confirmar']

        if contraseña != confirmar:
            flash('Las contraseñas no coinciden.')
            return render_template('usuarios/add.html')

        conn = get_db_connection()
        try:
            hashed = generate_password_hash(contraseña)
            conn.execute('''
                INSERT INTO usuarios (usuario, correo, celular, contraseña)
                VALUES (?, ?, ?, ?)
            ''', (usuario, correo, celular, hashed))
            conn.commit()
            flash('Usuario agregado correctamente.')
            return redirect(url_for('usuarios_controller.index'))
        except sqlite3.IntegrityError:  # ✅ AHORA FUNCIONA
            flash('Usuario o correo ya registrado.')
        finally:
            conn.close()

    return render_template('usuarios/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    conn = get_db_connection()
    usuario = conn.execute('SELECT * FROM usuarios WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        usuario_nombre = request.form['usuario']
        correo = request.form['correo']
        celular = request.form['celular']
        contraseña = request.form['contraseña']

        try:
            if contraseña:
                hashed = generate_password_hash(contraseña)
                conn.execute('''
                    UPDATE usuarios SET usuario = ?, correo = ?, celular = ?, contraseña = ?
                    WHERE id = ?
                ''', (usuario_nombre, correo, celular, hashed, id))
            else:
                conn.execute('''
                    UPDATE usuarios SET usuario = ?, correo = ?, celular = ?
                    WHERE id = ?
                ''', (usuario_nombre, correo, celular, id))
            
            conn.commit()
            flash('Usuario actualizado correctamente.')
            return redirect(url_for('usuarios_controller.index'))
        except sqlite3.IntegrityError:  # ✅ AHORA FUNCIONA
            flash('Usuario o correo ya registrado.')
        finally:
            conn.close()

    conn.close()
    return render_template('usuarios/edit.html', usuario=usuario)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM usuarios WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    flash('Usuario eliminado correctamente.')
    return redirect(url_for('usuarios_controller.index'))