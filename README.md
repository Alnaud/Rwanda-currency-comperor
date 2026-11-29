# Rwanda Currency Dashboard

Live exchange rates, a currency converter and a searchable rates table, built around the Rwandan franc (RWF).

Links

 Live application (load balancer) | http://35.178.244.112 
 Demo video https: 	https://youtu.be/d9DxrKFVhO4
 ExchangeRate-API documentation  https://www.exchangerate-api.com/docs/overview 
 Flask documentation  https://flask.palletsprojects.com 

## Overview

People in Rwanda who send money abroad, pay for online tools in dollars, or get paid by foreign clients need to know what a currency is worth in RWF today. Most rate sites bury RWF among 160 other currencies and make it hard to compare African currencies side by side.

This dashboard uses RWF as the default base currency, lets you search, filter and sort every supported currency, and converts any amount between any two currencies. It runs on two web servers behind a load balancer, so it stays available if one server goes down.

## Features

**Rates table**
- Live rates for about 160 currencies against any base (default RWF).
- Search by currency code or name.
- Filter: all, major currencies, or African currencies.
- Sort by code, name, or rate (low to high and high to low).
- Shows when the rates were last updated.

**Converter**
- Convert any amount between any two currencies.
- Validates the amount and the currency codes.

**Reliability**
- API answers are cached in memory for 10 minutes to save quota and load time.
- Friendly messages for a timeout, rate limit (HTTP 429), API downtime, bad responses, unsupported currencies and invalid input. The app never shows a crash page.
- Custom 404 page.

**Infrastructure**
- Two identical web servers behind an HAProxy round-robin load balancer with health checks.
- Every response carries an `X-Served-By` header naming the server that answered, so you can watch requests alternate.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Backend | Python 3, Flask | Small, readable, server-rendered pages |
| Templates | Jinja2 | Auto-escapes output, which protects against XSS |
| Data | ExchangeRate-API (v6) | Free tier with a key, 160+ currencies |
| HTTP client | Requests | Timeouts and clear error types |
| App server | Gunicorn | Production WSGI server |
| Web server | Nginx | Reverse proxy on port 80 |
| Process manager | systemd | Restarts the app on crash and on reboot |
| Load balancer | HAProxy | Round robin with `/health` checks |
| Tests | pytest | Checks filter, search, sort and `/health` |

## Architecture

```
            Internet
               |
        lb-01 (HAProxy :80)
         round robin + /health checks
         /                       \
  web-01 (Nginx :80)       web-02 (Nginx :80)
        |                         |
  Gunicorn 127.0.0.1:8000   Gunicorn 127.0.0.1:8000
        |                         |
      Flask app  ------------  Flask app
                       |
               ExchangeRate-API
```

- The browser only talks to the load balancer. The API key lives in `.env` on each web server and never reaches the browser.
- Gunicorn listens on `127.0.0.1` only, so it is reachable only through Nginx on the same machine.
- The app is stateless apart from its in-memory cache, so either web server can answer any request.

## Running locally

Requirements: Python 3.8 or newer and a free ExchangeRate-API key.

```bash
git clone https://github.com/Alnaud/Rwanda-currency-comperor.git
cd Rwanda-currency-comperor
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
copy .env.example .env         # Windows (use cp on Mac/Linux), then add your key
python -m server.app
```

Open http://localhost:5000.

### Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `EXCHANGE_API_KEY` | yes | Sent with every ExchangeRate-API request |

### Tests

```bash
python -m pytest
```

## Routes

| Route | Description |
|---|---|
| `GET /` | Dashboard. Query params: `base`, `search`, `filter` (`all`, `major`, `africa`), `sort` (`code`, `name`, `rate_low`, `rate_high`), `amount`, `from_cur`, `to_cur` |
| `GET /credits` | Credits page |
| `GET /health` | `{"status":"ok","server":"<hostname>"}`, used by HAProxy |

## Deployment

Everything needed is in `infra/`:

| File | Purpose |
|---|---|
| `currency.service` | systemd unit that runs Gunicorn |
| `nginx-currency.conf` | Nginx site: proxies port 80 to Gunicorn |
| `haproxy.cfg` | Load balancer config for lb-01 |
| `deploy.sh` | Pulls the latest code and restarts the app on a web server |
| `verify.sh` | Sends requests through the load balancer and prints which server answered |

| Server | Role | Address |
|---|---|---|
| 7349-web-01 | Web server | http://18.171.158.15 |
| 7349-web-02 | Web server | http://16.60.112.142 |
| 7349-lb-01 | Load balancer | http://35.178.244.112 |

### 1. Web-01 and Web-02

Run on each server (`ssh -i KEYFILE ubuntu@SERVER_IP`):

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git nginx
git clone https://github.com/Alnaud/Rwanda-currency-comperor.git
cd Rwanda-currency-comperor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "EXCHANGE_API_KEY=YOUR_KEY" > .env
```

Install the service, then Nginx:

```bash
sudo cp infra/currency.service /etc/systemd/system/currency.service
sudo systemctl daemon-reload
sudo systemctl enable --now currency

sudo cp infra/nginx-currency.conf /etc/nginx/sites-available/default
sudo nginx -t && sudo systemctl restart nginx
curl http://localhost/health
```

Expected: `{"server":"7349-web-01","status":"ok"}` (or `7349-web-02`).

To update a server after a `git push` from the laptop, run `bash infra/deploy.sh` on it (code is edited only on the laptop; servers only pull).

### 2. Lb-01

```bash
sudo apt update
sudo apt install -y haproxy
sudo cp infra/haproxy.cfg /etc/haproxy/haproxy.cfg
sudo haproxy -c -f /etc/haproxy/haproxy.cfg
sudo systemctl restart haproxy
```

HAProxy checks `GET /health` on both web servers and sends traffic only to healthy ones.

### 3. Verify

From Windows PowerShell:

```powershell
1..6 | ForEach-Object { curl.exe -sI http://35.178.244.112/health | findstr /i x-served-by }
```

From Linux:

```bash
bash infra/verify.sh http://35.178.244.112
```

Expected output, alternating:

```
x-served-by: 7349-web-01
x-served-by: 7349-web-02
x-served-by: 7349-web-01
x-served-by: 7349-web-02
```

![Load balancer alternating](docs/lb-test.png)

You can also refresh http://35.178.244.112/health and watch the `server` value change.

### 4. Failover test

Stopping the app on web-01 (`sudo systemctl stop currency`) makes HAProxy send every request to web-02, and the site keeps working. After `sudo systemctl start currency`, traffic is shared again.

![Failover to web-02](docs/failover.png)

## Project structure

```
.
├── infra/                 deployment configs and scripts
│   ├── currency.service
│   ├── nginx-currency.conf
│   ├── haproxy.cfg
│   ├── deploy.sh
│   └── verify.sh
├── server/
│   ├── app.py             Flask routes and error handling
│   ├── exchange_api.py    API client with a 10 minute cache
│   └── rates.py           filter, search and sort logic
├── static/
│   ├── css/styles.css
│   └── assets/favicon.svg
├── templates/             Jinja pages: base, index, credits, 404
├── tests/                 pytest tests
├── docs/                  screenshots of the load balancer tests
├── .env.example
├── Dockerfile
└── requirements.txt
```

## Security

- The API key is stored in `.env`, which is listed in `.gitignore`, and is used only on the servers.
- Jinja auto-escapes all output.
- Inputs are validated: the amount must be a non-negative number and currency codes are checked against the API.
- Gunicorn listens on `127.0.0.1` only; only Nginx and HAProxy are exposed.

## Challenges and fixes

| Challenge | Fix |
|---|---|
| Files were empty on GitHub because VS Code had not saved them | Turned on Auto Save and pushed again |
| `.env` was committed by mistake because `.gitignore` was unsaved | Removed it with `git rm --cached`, fixed `.gitignore`, and generated a new API key |
| Docker practice lab refused to build with `--allow=network.host` | Removed the `network: host` lines from `compose.yml` |
| Practice containers had no systemd | Tested with `nohup` and `service` commands, then used systemd on the real servers |
| `git clone` and `git pull` failed randomly with `gnutls_handshake()` TLS errors | Re-ran the command until it succeeded |
| The systemd service failed with `status=200/CHDIR` | The project had not been cloned yet; cloned and installed first, then started the service |
| HAProxy refused to start | The config block had been appended several times; replaced the whole file with one clean config |
| Editing code on a server caused a merge conflict and a rejected push | Reset the server to GitHub with `git reset --hard origin/main`; now code is edited only on the laptop and servers only pull |

## Credits

- Exchange rate data: [ExchangeRate-API](https://www.exchangerate-api.com). Thanks to its developers.
- [Flask](https://flask.palletsprojects.com), [Requests](https://requests.readthedocs.io), [python-dotenv](https://github.com/theskumar/python-dotenv), [Gunicorn](https://gunicorn.org), [pytest](https://pytest.org).
- [Nginx](https://nginx.org) and [HAProxy](https://www.haproxy.org).
- Practice lab environment: [web_infra_lab](https://github.com/waka-man/web_infra_lab) by waka-man.

## Mirror links

| | |
|---|---|
| Mirror 1 (Lb-01) | http://35.178.244.112 |
| Mirror 2 (Web-01) | http://18.171.158.15 |
| Mirror 3 (Web-02) | http://16.60.112.142 |

## Author

Built by MUGISHA Rugwiro Alnaud for the African Leadership University Web Infrastructure course ("Playing Around with APIs").
