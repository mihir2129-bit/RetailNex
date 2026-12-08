import streamlit as st
import sqlite3, hashlib, hmac, secrets, tempfile
from pathlib import Path


def digest(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()


def accounts(base):
    conn = sqlite3.connect(base / 'accounts.db')
    conn.execute('CREATE TABLE IF NOT EXISTS staff (username TEXT PRIMARY KEY, salt TEXT NOT NULL, digest TEXT NOT NULL)')
    return conn


def login(base):
    if st.session_state.get('identity'):
        role, username = st.session_state.identity
        if role != 'Staff':
            return role, username
        with accounts(base) as conn:
            if conn.execute('SELECT 1 FROM staff WHERE username=?', (username,)).fetchone():
                return role, username
        logout()
    _, center, _ = st.columns([1, 2, 1])
    with center:
        st.title('🛍️ RETAILNEX')
        st.caption('SMART BILLING • INVENTORY • PROFIT MANAGEMENT')
        with st.container(border=True):
            st.subheader('Secure Login')
            with st.form('login'):
                role = st.selectbox('Login as', ['Admin', 'Staff'])
                username = st.text_input('Username').strip()
                password = st.text_input('Password', type='password')
                submit = st.form_submit_button('Sign In', use_container_width=True)
            if submit:
                valid = False
                if role == 'Admin':
                    try:
                        cfg = st.secrets['auth']
                        valid = hmac.compare_digest(username.encode(), cfg['username'].encode()) and len(cfg['password']) >= 6 and hmac.compare_digest(password.encode(), cfg['password'].encode())
                    except (KeyError, FileNotFoundError):
                        st.error('Configure admin credentials in Streamlit secrets.')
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
        password = st.text_input('Staff password (minimum 12 characters)', type='password')
        if st.form_submit_button('Create staff account'):
            if not username or len(password) < 12:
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
    st.subheader("Registered Staff Accounts")

    if names:
        for index, name in enumerate(names, start=1):
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"👤 **{name}**")
                    st.caption(f"Employee ID: EMP{index:03d}")

                with col2:
                    st.markdown(":green[● Active]")
    else:
        st.info("No staff accounts registered.")
    if names:
        selected = st.selectbox('Revoke staff access', names)
        if st.button('Revoke selected account'):
            with accounts(base) as conn:
                conn.execute('DELETE FROM staff WHERE username=?', (selected,))
            st.rerun()
