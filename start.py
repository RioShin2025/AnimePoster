import os
from flask import Flask, send_file, request
from thumb import create_styled_thumbnail

app = Flask(__name__)

@app.route("/")
def home():
    return "Thumbnail Generator is Running ✅"

@app.route("/thumb")
def thumb():
    details = {
        "Title": request.args.get("title", "One Piece"),
        "Type": request.args.get("type", "TV"),
        "Episodes": request.args.get("episodes", "1000"),
        "Score": request.args.get("score", "9.2"),
        "Status": request.args.get("status", "Ongoing"),
    }

    os.makedirs("output", exist_ok=True)

    create_styled_thumbnail(
        "images/img1.jpg",
        "images/img2.png",
        details,
        "output/thumb.jpg"
    )

    return send_file("output/thumb.jpg", mimetype="image/jpeg")

if __name__ == "__main__":
    app.run()
