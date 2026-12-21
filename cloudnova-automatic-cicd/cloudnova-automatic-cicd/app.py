from flask import Flask, render_template, request, flash, redirect, url_for

app = Flask(__name__)
app.secret_key = "change-this-demo-key-before-production"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return {"status": "healthy"}, 200

@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:
        flash("Please complete all fields.")
    else:
        # Demo only: message is printed to the application logs.
        # No database is used and messages are not permanently stored.
        print(f"Contact received | name={name} | email={email} | message={message}", flush=True)
        flash("Thank you! Your message was received.")

    return redirect(url_for("home") + "#contact")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
