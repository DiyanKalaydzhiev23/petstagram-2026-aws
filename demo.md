
---

# Prerequisites
- pip install gunicorn
- fix the requirements.txt
- STATIC_ROOT = BASE_DIR / 'staticfiles'

---
### Key pairs
- A key pair consists of **two cryptographic keys**:
	- **Private Key** → You keep this file (e.g., `.pem`) on your computer.
	- **Public Key** → AWS stores this on the EC2 instance.
- You use the key pair to SSH into the server:
	- `ssh -i my-key.pem ec2-user@your-instance-public-ip`
	- `ssh -i my-key.pem ubuntu@your-instance-public-ip`

- Analogy
	- The EC2 server = your house
	- The public key = the lock
	- The private key = your physical key
- This is where the cryptography happens.
	- The server:
		- Creates a random piece of data (a challenge)
		- Sends it to your computer
	 - Your computer:
		- Uses your **private key** to cryptographically sign that challenge
		- Sends the signed result back
	- The server:
		- Uses the **public key** to verify the signature
- 2 типа key pair types
	- RSA - по-бавен и по дълги ключове, разчита на големи числа
	- ED25519 - по-бърз и модерен, разчита на по-сложна математика, по-къси ключове
- Пример:
	- Публичен ключ:  (e = 3, n = 33)
	- Частен ключ:    (d = 7, n = 33)
	- ---
	- Сървъра праща съобщение - м = 4 - Това е „предизвикателството“.
	- Ти подписваш с частния ключ - signature = m^d mod n -> signature = 4^7 mod 33 -> 16 е подписа
	- сървърът валидира - result = signature^e mod n -> result = 16^3 mod 33 -> 4
- Файлови формати:
	- .pem = Privacy Enhanced Mail
		- Използва се от **OpenSSH**
		- Работи директно в Linux / macOS / WSL
		- Windows 10/11 вече има `ssh` в PowerShell и CMD.
	 - PPK = PuTTY Private Key
		 - Използва се от **PuTTY** (Windows SSH клиент)
		 - Не е стандартен OpenSSH формат
		 - Трябва да се генерира или конвертира

---
### ECU2
- AMI
	- шаблон на операционна система + предварително инсталиран софтуер.
	- Amazon Linux 2023 (kernel 6.x)
		- Официалният Linux на AWS
		- Най-добрият избор за повечето случаи
		- Чист, лек, без излишни неща
Kernel = ядрото на операционната система.
- управлява:
	- CPU
	- RAM
	- дискове
	- мрежа
	- драйвери

---
### Network Settings
 - Security Group = firewall
	- Това е защитна стена за твоята инстанция.
	- Кой IP може да се свърже
	- Към кой порт
	- По кой протокол (SSH, HTTP, HTTPS и т.н.)

--- 
### Диск

1x 8 GiB gp3
Това означава:
- 1 диск
- 8 GiB размер
- Тип: **gp3** (General Purpose SSD)

Това е **root volume** — основният диск, където:
- е инсталиран Linux
- ще се намира приложението ти
- ще се съхраняват файловете

---
# Какво е Elastic IP?

**Elastic IP = статичен (постоянен) публичен IP адрес.**
Той:
- Не се променя
- Можеш да го закачаш към различни инстанции
- Остава твой, докато не го освободиш
- EC2 → Elastic IPs  
- Кликни на `13.50.124.120`  
- Actions → **Associate Elastic IP address**

---
- mv ~/Downloads/test.pem ~/.ssh/
- cd ~/.ssh
- chmod 400 test.pem - Направи файла test.pem четим само от мен и недостъпен за всички други.
- ssh -i ~/.ssh/test.pem ubuntu@YOUR_PUBLIC_IP
- ssh-keygen -R 13.50.124.120. - ако вече си ги позлвал
- командите от apt get на пайтън и тн
	- ALTER USER postgres WITH PASSWORD 'your_new_password';
		- Слагаме парола на дефолта
	- **sudo -u postgres psql -c "CREATE DATABASE myproject;"
	- sudo -u postgres psql -c "CREATE USER myprojectuser WITH PASSWORD 'secure_password';"**
	- sudo -u postgres psql -c "ALTER DATABASE myproject OWNER TO myprojectuser;"
		- За да може да създава таблици
	- **sudo -u postgres psql -c "ALTER ROLE myprojectuser SET client_encoding TO 'utf8';"**
		- UTF-8 позволява правилното предаване на кирилица, емоджита и други Unicode символи.
		- В съвременните PostgreSQL приложения UTF-8 често вече е настроен по подразбиране, така че тази команда може да е излишна.
	- sudo -u postgres psql -c "ALTER ROLE myprojectuser SET default_transaction_isolation TO 'read committed';"
		- Това е дефолта не го пиши
	- sudo -u postgres psql -c "ALTER ROLE myprojectuser SET timezone TO 'UTC';"
		- Да се изпълни, може проверка с 
		- SHOW timezone
	- **sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE myproject TO myprojectuser;"**
- python3 -m venv venv
- source venv/bin/activate
- pip install -r requirements.txt
- Ако гръмнат миграциите за перм:
- psql -h 127.0.0.1 -U myprojectuser -d myproject - директна връзка
- sudo -u postgres psql -d myproject
- \conninfo
```sql
GRANT USAGE, CREATE ON SCHEMA public TO myprojectuser;
ALTER SCHEMA public OWNER TO myprojectuser;
```
- \q
- Ако гръмне за default правиш супер user и пак пускаш миграте
- STATIC_ROOT = BASE_DIR / 'staticfiles'
- sudo chown -R ubuntu:myproject /home/ubuntu/myproject
- sudo chown -R ubuntu:petstagram /home/ubuntu/petstagram-2026-aws
	- ubunto can deploy code
- sudo vim /etc/systemd/system/gunicorn.service
- Това е **systemd service файл**, който казва на Linux **как да стартира и управлява Gunicorn**, който пуска твоето Django приложение.
```bash
БЕЗ ini
[Unit]
Description=gunicorn daemon for petstagram # note
After=network.target

[Service]
User=ubuntu
Group=www-data  # If someone hacks your website, they only get access to the limited `www-data` user — not root, not ubuntu.
WorkingDirectory=/home/ubuntu/aws-deploy-test/petstagram #note

Environment="PATH=/home/ubuntu/aws-deploy-test/petstagram/venv/bin" #note
EnvironmentFile=/home/ubuntu/aws-deploy-test/petstagram/.env # note

ExecStart=/home/ubuntu/aws-deploy-test/petstagram/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/home/ubuntu/aws-deploy-test/petstagram/petstagram.sock \
    petstagram.wsgi:application
UMask=007  # note “When creating files, allow the group to access them.”
Restart=always
RestartSec=3
LimitNOFILE=4096

[Install]
WantedBy=multi-user.target
```
- sudo journalctl -xeu gunicorn to debug
- **sudo systemctl enable gunicorn**
	- systemd автоматично да стартира Gunicorn при boot на сървър а
- /etc/nginx/sites-available/petstagram
```nginx
server {
    listen 80;
    server_name 13.62.39.210;


    location = /favicon.ico { access_log off; log_not_found off; }
    location /static/ {
        alias /home/ubuntu/petstagram-2026-Q3/staticfiles/;
    }
    location / {
        include proxy_params;
        proxy_pass http://unix:/home/ubuntu/petstagram-2026-Q3/petstagram.sock;
    }
}
```
- sudo ln -s /etc/nginx/sites-available/petstagram /etc/nginx/sites-enabled/ - “Tell Nginx to activate this config file.”
- sudo rm /etc/nginx/sites-enabled/myproject - ако пейстнеш грешното
- sudo nginx -t - тест проверка
- document th 6 step
- http://ec2-13-50-124-120.eu-north-1.compute.amazonaws.com/
- # ВАЖНО sudo rm /etc/nginx/sites-enabled/default 
- sudo nginx -t
- sudo systemctl restart nginx

DEbugging 502 
- ls -l /home/ubuntu/aws-deploy-test/petstagram/petstagram.sock
- ls -ld /home
- ls -ld /home/ubuntu
- ls -ld /home/ubuntu/aws-deploy-test
- ls -ld /home/ubuntu/aws-deploy-test/petstagram
- sudo chmod 755 /home/ubuntu  - Това променя **permissions (правата)** на директорията `/home/ubuntu`.
- sudo systemctl restart nginx
- sudo systemctl restart gunicorn - при промени в кода
---

### Docker

A **Dockerfile** is a script that defines how to build a single Docker image, including the base image, dependencies, environment variables, and commands needed to run an application.

A **docker-compose.yml** file defines and manages multiple containers (services), networks, and volumes together, allowing you to run a multi-container application (e.g., app + database) with a single command like `docker-compose up`.

docker builddock
Взима кода ти + Dockerfile  
➡️ Изпълнява стъпките една по една  
➡️ Създава **image**, от което после можеш да стартираш **container**

- cd ~/.ssh
- sudo apt install docker.io docker-compose-v2 -y
- docker compose build
- добави .env
- sudo usermod -aG docker $USER - добави докер към user group
- exit
- пак логин
- docker rm -f petstagram-db petstagram-web petstagram-nginx
- docker compose up -d
- DB_HOST=petstagram-db
- docker compose down
- docker compose up -d --build
- Тест на guinicorn без nginx - curl --unix-socket /home/ubuntu/petstagram-2026-aws/petstagram.sock localhost
- DB_HOST=db
- docker compose logs --tail=50 nginx - nginx logs
- ubuntu@ip-172-31-0-99:~/petstagram-2026-Q3$ 
- curl -I http://localhost
docker compose exec web python manage.py shell -c \
"from django.conf import settings; print('DEBUG:', settings.DEBUG); print('ALLOWED_HOSTS:', settings.ALLOWED_HOSTS); print('DB HOST:', settings.DATABASES['default']['HOST'])"```


### Важно за dep 1
#### Даване на права на директорията
- sudo chmod 755 /home/ubuntu/petstagram-2026-aws
- sudo chmod 755 /home
#### Тест на gunicorn без nginx
- curl --unix-socket /home/ubuntu/petstagram-2026-aws/petstagram.sock localhost
#### Рестарт
 - sudo systemctl restart nginx
- sudo systemctl restart gunicorn - при промени в кода
#### Docker
- static_volume:/app/staticfiles и на двете места
- docker-compose logs
- docker-compose restart
- DB_HOST=petstagram-db
- docker-compose exec nginx ls /app/staticfile - can nginx see static
- docker-compose down
- docker-compose up -d --build








---
### EC2
1. Launch EC2
    - Name and Tags
        - petstagram
        - Името си е за нас
2. Pick OS image
    - Images са шаблони за някакъв софтуер
    - Избираме Ubuntu
        - Най-beginner friendly
        - Това по дефолт ни е супер
    - Архитектура
        - Избираме ARM, по-енергийно ефективна и евтина
        - Другата (x86), ако искаме някакъв специфичен софтуер или legacy
3. Pick instance
    - Колко голяма да е машината
    - Micro
4. Key pair login
    - Начинът, по който се връзваме към server-а с SSH от локална машина
    - Името си е за нас
    - RSA
        - По-бавен и разчита на големи стойности, така че да не може да бъде brute-forced
    - ED25519
        - По-бърз и модерен, използва по-различна математика
    - PEM
        - Използва се с OpenSSH (Linux, macOS, Windows)
    - PPK
        - Използва се с PuTTY на Windows по исторически причини
    - На сървъра имаме публичен ключ, а ние имаме частния ключ
    - Сървърът има ключалка и ние имаме ключа за нея
5. Network settings, Security Group
    - Какви правила следваме и какъв трафик получаваме
    - Настройваме необходимите правила за достъп
    - `0.0.0.0/0` означава достъп от всички IPv4 адреси
    - За SSH (порт 22) е препоръчително да разрешим само нашия IP адрес
    - Обичайно се слага Load Balancer отпред
6. Памет
    - Оставяме настройките по подразбиране

### Elastic IP
- Allocate Фиксиран IP address
- Assosiate


# Find the sock
sudo find /home/ubuntu/petstagram-2026-Q3 -name "*.sock" -ls

### Log nginx error
sudo tail -n 15 /var/log/nginx/error.log

### Дай достъп на unutno do nginx
sudo setfacl -m u:www-data:--x /home/ubuntu
sudo apt install acl - Ако се хвърли грешка от горното


### Cloudinary 
```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "cloudinary_storage",
    "cloudinary",

    "your_app",
]
```

```python
pip install cloudinary django-cloudinary-storage Pillow
```

```python
STORAGES = {
    "default": {
        "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
```

```python
DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
```

### Дай достъп на unutno do nginx
sudo setfacl -m u:www-data:--x /home/ubuntu
sudo apt install acl - Ако се хвърли грешка от горното
