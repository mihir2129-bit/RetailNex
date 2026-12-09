import streamlit as st
import sqlite3, hashlib, hmac, secrets, tempfile
from pathlib import Path


def digest(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()


def accounts(base):
    conn = sqlite3.connect(base / 'accounts.db')
    conn.execute('CREATE TABLE IF NOT EXISTS staff (username TEXT PRIMARY KEY, salt TEXT NOT NULL, digest TEXT NOT NULL)')
    return conn


def admin_credentials():
    """Use Streamlit secrets only; never a hardcoded fallback password."""
    try:
        cfg = st.secrets["auth"]
        username = cfg["username"]
        password = cfg["password"]
    except (KeyError, FileNotFoundError, ValueError, TypeError):
        return None, "Admin credentials missing. Configure [auth] in Streamlit secrets."
    if not isinstance(username, str) or not username.strip():
        return None, "Admin username must be non-empty text."
    if not isinstance(password, str) or len(password) < 6:
        return None, "Admin password must be quoted text with at least 6 characters."
    return (username.strip(), password), None


def verify_admin(username, password):
    credentials, error = admin_credentials()
    if error:
        return False, error
    expected_user, expected_password = credentials
    user_ok = hmac.compare_digest(username.encode("utf-8"), expected_user.encode("utf-8"))
    password_ok = hmac.compare_digest(password.encode("utf-8"), expected_password.encode("utf-8"))
    return user_ok and password_ok, None


def login(base):
    if st.session_state.get('identity'):
        role, username = st.session_state.identity
        if role != 'Staff':
            return role, username
        with accounts(base) as conn:
            if conn.execute('SELECT 1 FROM staff WHERE username=?', (username,)).fetchone():
                return role, username
        logout()
    st.markdown('<style>[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display:none;} .block-container {max-width:1100px;padding-top:5vh;}</style>', unsafe_allow_html=True)
    with st.container(key="login_shell", border=True):
        branding, center = st.columns([1, 1], gap="large")
        with branding:
            st.markdown("""<div class="login-brand"><div class="brand-mark">R / RetailNex</div><h2>Run your store.<br>Grow your business.</h2><p>Billing, inventory and business insights in one workspace.</p><div class="preview-window"><b>Store overview</b><div class="preview-metrics"><span>Sales<br><strong>₹48,500</strong></span><span>Products<br><strong>54</strong></span></div><div class="preview-bars"><i></i><i></i><i></i><i></i><i></i><i></i></div><small>Illustrative dashboard</small></div><p>Quick billing · Stock management · Profit analysis</p></div>""", unsafe_allow_html=True)
        with center:
            st.title('Welcome to RetailNex')
            st.caption('Sign in to your retail workspace')
            with st.container(border=True):
                st.subheader('Sign in to your workspace')
                with st.form('login'):
                    role = st.selectbox('Login as', ['Admin', 'Staff'])
                    username = st.text_input('Username').strip()
                    password = st.text_input('Password', type='password')
                    submit = st.form_submit_button('Sign In', type='primary', use_container_width=True)
                if submit:
                    valid = False
                    if role == 'Admin':
                        valid, config_error = verify_admin(username, password)
                        if config_error:
                            st.error(config_error)
                            st.stop()
                    else:
                        with accounts(base) as conn:
                            row = conn.execute('SELECT salt,digest FROM staff WHERE username=?', (username,)).fetchone()
                        if row:
                            valid = hmac.compare_digest(digest(password, row[0]), row[1])
                    if valid:
                        st.session_state.identity = (role, username)
                        st.rerun()
                    st.error('Invalid credentials.')
                if st.button('Explore Guest Demo', use_container_width=True):
                    st.session_state.demo_dir = tempfile.TemporaryDirectory(prefix='retailnex-demo-')
                    st.session_state.identity = ('Guest', 'Demo visitor')
                    st.rerun()
    st.stop()


def logout():
    demo = st.session_state.get('demo_dir')
    for key in list(st.session_state):
        del st.session_state[key]
    if demo:
        demo.cleanup()
    st.rerun()


def employees(base):
    if st.session_state.get('identity', ('', ''))[0] != 'Admin':
        st.stop()
    st.header('Employee Management')
    with st.form('new_staff', clear_on_submit=True):
        username = st.text_input('Staff username').strip()
        password = st.text_input('Staff password (minimum 6 characters)', type='password')
        if st.form_submit_button('Create staff account'):
            if not username or len(password) < 6:
                st.error('Enter a username and a strong password.')
            else:
                salt = secrets.token_hex(16)
                try:
                    with accounts(base) as conn:
                        conn.execute('INSERT INTO staff VALUES (?,?,?)', (username, salt, digest(password, salt)))
                    st.success('Account created.')
                except sqlite3.IntegrityError:
                    st.error('Username already exists.')
    with accounts(base) as conn:
        names = [r[0] for r in conn.execute('SELECT username FROM staff ORDER BY username')]
    st.subheader('Registered Staff Accounts')
    for name in names:
        with st.container(border=True):
            left, right = st.columns([3, 1])
            left.write(name)
            right.caption('Active')
    if names:
        selected = st.selectbox('Revoke staff access', names)
        if st.button('Revoke selected account'):
            with accounts(base) as conn:
                conn.execute('DELETE FROM staff WHERE username=?', (selected,))
            st.rerun()
