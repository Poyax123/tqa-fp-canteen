from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>Campus Canteen</h1><p>Welcome! Pre-order your food here.</p>"

if __name__ == "__main__":
    app.run(debug=True)