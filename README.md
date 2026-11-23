# Rwanda Currency Dashboard

A web app that shows live exchange rates and converts money between currencies,
with a focus on the Rwandan franc (RWF). Useful for students, freelancers and
small businesses in Rwanda.

## Links
- Live site (load balancer): http://LB01_IP
- Demo video: PASTE_YOUTUBE_LINK

## Features
- Search, filter (major / African) and sort currencies
- Currency converter
- Caching of API answers for 10 minutes
- Friendly error messages (API down, timeout, rate limit, bad input)
- /health endpoint and X-Served-By header for the load balancer

## API used
[ExchangeRate-API](https://www.exchangerate-api.com/docs/overview). Thanks to its developers.

## Project structure
- infra/ : deployment files (systemd, Nginx, HAProxy, scripts)
- server/ : Flask routes, API client, filter/sort logic
- static/ : CSS and favicon
- templates/ : HTML pages
- tests/ : automated tests

## Run locally
1. git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
2. cd YOUR_REPO
3. python -m venv venv, then activate it
4. pip install -r requirements.txt
5. Copy .env.example to .env and add your API key
6. python -m server.app
7. Open http://localhost:5000
8. Run tests: python -m pytest

## Deployment (Web01 and Web02)
WRITE the steps you did: install packages, clone, venv, .env, systemd service, Nginx.

## Load balancer (Lb01)
WRITE how you installed HAProxy, the config used, and add your screenshot of
the curl test showing both servers answering.

## Challenges and solutions
WRITE 2 or 3 real problems you faced and how you fixed them.

## Credits
ExchangeRate-API, Flask, Requests, python-dotenv, Gunicorn, Nginx, HAProxy.

## Security
The API key is stored in .env, which is ignored by Git, and is only used on the server.