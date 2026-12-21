import os
from flask import Flask, session, redirect
from authlib.integrations.flask_client import OAuth

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = '<ENTER_YOUR_SECRET_LAB_KEY>'

oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id='<ENTER_YOUR_CLIENT_ID>',
    client_secret='<ENTER_YOUR_CLIENT_SECRET>',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)


@app.route('/')
def index():
    user = session.get('user')
    if user:
        return f"Главная страница. Вы вошли как {user['email']}. <a href='/profile'>Профиль</a> | <a href='/about'>О проекте</a> | <a href='/logout'>Выйти</a>"
    return "Главная страница (гость). Доступ открыт только через VPN. <a href='/login'>Войти через Google (OAuth 2.0)</a> | <a href='/about'>О проекте</a>"


@app.route('/about')
def about():
    return "О проекте. Многостраничное приложение c доступом по VPN с OAuth 2.0. <a href='/'>На главную</a>"


@app.route('/profile')
def profile():
    user = session.get('user')
    if not user:
        return redirect('/login')
    return f"Профиль пользователя. Имя: {user.get('name')}, Email: {user.get('email')}. <a href='/'>На главную</a>"


@app.route('/login')
def login():
    redirect_uri = 'http://10.8.0.1.nip.io:5000/callback'
    return google.authorize_redirect(redirect_uri)


@app.route('/callback')
def callback():
    token = google.authorize_access_token()
    session['user'] = token.get('userinfo')
    return redirect('/profile')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


if __name__ == '__main__':
    app.run(host='10.8.0.1', port=5000)
