"""
ALPHA ENT SARL - Routes Authentification avec 2FA
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from datetime import datetime
from app import db, limiter
from models.user import User, ActionLog

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()

        if not user or not user.check_password(password):
            flash('Identifiants incorrects.', 'danger')
            return render_template('auth/login.html')

        if not user.is_active:
            flash('Compte désactivé. Contactez l\'administrateur.', 'danger')
            return render_template('auth/login.html')

        if user.is_2fa_enabled:
            # Stocker l'ID en session pour vérification 2FA
            session['2fa_user_id'] = user.id
            session['2fa_remember'] = bool(remember)
            return redirect(url_for('auth.verify_2fa'))

        # Connexion directe si pas de 2FA
        _complete_login(user, bool(remember), request.remote_addr)
        return _redirect_by_role(user)

    return render_template('auth/login.html')


@auth_bp.route('/verify-2fa', methods=['GET', 'POST'])
def verify_2fa():
    user_id = session.get('2fa_user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    user = User.query.get(user_id)
    if not user:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        token = request.form.get('token', '').strip()
        if user.verify_totp(token):
            remember = session.pop('2fa_remember', False)
            session.pop('2fa_user_id', None)
            _complete_login(user, remember, request.remote_addr)
            return _redirect_by_role(user)
        else:
            flash('Code d\'authentification invalide.', 'danger')

    return render_template('auth/verify_2fa.html', user=user)


@auth_bp.route('/setup-2fa', methods=['GET', 'POST'])
@login_required
def setup_2fa():
    if request.method == 'POST':
        token = request.form.get('token', '').strip()
        action = request.form.get('action', '')

        if action == 'enable':
            if not current_user.totp_secret:
                current_user.generate_totp_secret()

            if current_user.verify_totp(token):
                current_user.is_2fa_enabled = True
                db.session.commit()
                flash('Authentification à deux facteurs activée avec succès.', 'success')
                return redirect(url_for('auth.profile'))
            else:
                flash('Code invalide. Réessayez.', 'danger')

        elif action == 'disable':
            if current_user.verify_totp(token):
                current_user.is_2fa_enabled = False
                db.session.commit()
                flash('Authentification à deux facteurs désactivée.', 'info')
                return redirect(url_for('auth.profile'))
            else:
                flash('Code invalide.', 'danger')

    if not current_user.totp_secret:
        current_user.generate_totp_secret()
        db.session.commit()

    qr_code = current_user.get_qr_code()
    return render_template('auth/setup_2fa.html', qr_code=qr_code)


@auth_bp.route('/logout')
@login_required
def logout():
    current_user.log_action('logout', ip_address=request.remote_addr)
    db.session.commit()
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', current_user.full_name)
        current_user.phone = request.form.get('phone', current_user.phone)

        new_password = request.form.get('new_password', '')
        if new_password:
            current_password = request.form.get('current_password', '')
            if current_user.check_password(current_password):
                if len(new_password) >= 8:
                    current_user.set_password(new_password)
                    flash('Mot de passe modifié avec succès.', 'success')
                else:
                    flash('Le mot de passe doit contenir au moins 8 caractères.', 'danger')
            else:
                flash('Mot de passe actuel incorrect.', 'danger')

        db.session.commit()
        flash('Profil mis à jour.', 'success')

    return render_template('auth/profile.html')


def _complete_login(user, remember, ip_address):
    login_user(user, remember=remember)
    user.last_login = datetime.utcnow()
    user.log_action('login', f'Connexion depuis {ip_address}', ip_address=ip_address)
    db.session.commit()


def _redirect_by_role(user):
    if user.has_role('super_admin', 'admin'):
        return redirect(url_for('admin.dashboard'))
    elif user.has_role('technicien'):
        return redirect(url_for('interventions.index'))
    elif user.has_role('commercial'):
        return redirect(url_for('crm.index'))
    elif user.has_role('recouvrement'):
        return redirect(url_for('recovery.index'))
    elif user.has_role('comptable'):
        return redirect(url_for('billing.index'))
    elif user.has_role('client'):
        return redirect(url_for('client.dashboard'))
    return redirect(url_for('admin.dashboard'))
