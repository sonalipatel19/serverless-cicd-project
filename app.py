from flask import Flask, jsonify, render_template_string
import os

app = Flask(__name__)

@app.route("/")
def api_home():
    return jsonify({"message": "hello world"})

@app.route("/ui")
def ui_home():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    index_path = os.path.join(base_dir, "serverless_function_app", "index.html")

    with open(index_path, "r") as f:
        html_content = f.read()

    return render_template_string(html_content)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

