import socket

import requests
from flask import Flask, render_template, request, jsonify

from server.exchange_api import get_data
from server.rates import build_rows, filter_rows, search_rows, sort_rows

app = Flask(__name__, template_folder="../templates", static_folder="../static")


@app.after_request
def add_server_header(response):
    # Shows which server answered. Used to prove load balancing.
    response.headers["X-Served-By"] = socket.gethostname()
    return response


@app.route("/health")
def health():
    return jsonify(status="ok", server=socket.gethostname())


@app.route("/credits")
def credits():
    return render_template("credits.html")


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.route("/")
def index():
    base = request.args.get("base", "RWF").upper()
    search = request.args.get("search", "")
    filter_by = request.args.get("filter", "all")
    sort_by = request.args.get("sort", "code")
    amount = request.args.get("amount", "1")
    from_cur = request.args.get("from_cur", "USD").upper()
    to_cur = request.args.get("to_cur", "RWF").upper()

    error, rows, names, updated, converted = None, [], {}, "", None

    try:
        for code, name in get_data("/codes")["supported_codes"]:
            names[code] = name

        rates_data = get_data("/latest/" + base)
        updated = rates_data["time_last_update_utc"]

        rows = build_rows(rates_data["conversion_rates"], names)
        rows = filter_rows(rows, filter_by)
        rows = search_rows(rows, search)
        rows = sort_rows(rows, sort_by)

        try:
            number = float(amount)
            if number < 0:
                raise ValueError
            from_rates = get_data("/latest/" + from_cur)["conversion_rates"]
            result = number * from_rates[to_cur]
            converted = f"{number:,.2f} {from_cur} = {result:,.2f} {to_cur}"
        except (ValueError, KeyError):
            converted = "Please enter a valid amount and valid currencies."

    except requests.exceptions.Timeout:
        error = "The currency service took too long. Please try again."
    except requests.exceptions.ConnectionError:
        error = "Cannot reach the currency service. Check your internet."
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 429:
            error = "Too many requests. Please wait a moment."
        else:
            error = "The currency service returned an error."
    except ValueError:
        error = "The currency service sent a bad response or an unsupported currency."

    return render_template(
        "index.html", rows=rows, names=names, error=error, updated=updated,
        base=base, search=search, filter_by=filter_by, sort_by=sort_by,
        amount=amount, from_cur=from_cur, to_cur=to_cur, converted=converted,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)