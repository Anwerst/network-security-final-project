# Веб-приложение с доступом через WireGuard VPN и авторизацией Google OAuth 2.0

Многостраничное веб-приложение на **Python (Flask)**, доступное исключительно внутри защищённого VPN-туннеля **WireGuard** и использующее аутентификацию пользователей по стандарту **OAuth 2.0 / OpenID Connect** через Google (**Authlib**).

## Возможности и маршруты

| Маршрут | Описание |
| --- | --- |
| `/` | Главная страница: показывает статус входа и ссылки на разделы |
| `/about` | Информационная страница о проекте |
| `/profile` | Защищённая страница профиля (имя и email пользователя) |
| `/login` | Перенаправление на страницу входа Google OAuth 2.0 |
| `/callback` | Обработка ответа Google и сохранение данных пользователя в сессию |
| `/logout` | Завершение сессии и возврат на главную страницу |

Веб-сервер привязан строго к внутреннему IP-адресу VPN-интерфейса, поэтому без активного подключения к WireGuard приложение недоступно.

## Структура репозитория

```text
.
├── app.py
├── requirements.txt
└── .gitignore
```

## Требования

* Ubuntu Server с настроенным интерфейсом WireGuard
* Клиент WireGuard на рабочей машине
* Python 3.10+
* Проект в Google Cloud Console с учётными данными OAuth 2.0

## Настройка

### 1. Google Cloud Console

1. Создайте проект и настройте **OAuth consent screen** (тип `External`), добавив свой Google-аккаунт в **Test users**.
2. В разделе **Credentials** создайте **OAuth client ID** с типом **Web application**.
3. В **Authorized redirect URIs** укажите:

   ```text
   http://nip.io
   ```

4. Подставьте полученные `Client ID` и `Client Secret` в `app.py`.

### 2. WireGuard

Сервер (`/etc/wireguard/wg0.conf`):

```ini
[Interface]
Address = 10.8.0.1/24
ListenPort = 51820
PrivateKey = <SERVER_PRIVATE_KEY>

[Peer]
PublicKey = <CLIENT_PUBLIC_KEY>
AllowedIPs = 10.8.0.2/32
```

Запуск на сервере:

```bash
sudo systemctl enable --now wg-quick@wg0
sudo wg show
```

Клиент (Windows):

```ini
[Interface]
Address = 10.8.0.2/24
PrivateKey = <CLIENT_PRIVATE_KEY>

[Peer]
PublicKey = <SERVER_PUBLIC_KEY>
Endpoint = <SERVER_LAN_IP>:51820
AllowedIPs = 10.8.0.0/24
PersistentKeepalive = 25
```

### 3. Установка и запуск приложения на сервере

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Проверка работы

1. При отключённом VPN адрес `http://nip.io` не открывается.
2. После подключения туннеля WireGuard открываются `/`, `/about` и вход через Google с переходом на `/profile`.
