from flask import Flask, request, jsonify, send_file, render_template
import requests
import subprocess
import uuid
import os
import shutil

app = Flask(__name__)

TEMP = "temp"
OUTPUT = "output"

os.makedirs(TEMP, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

def fix_link(url):
    if "dropbox.com" in url:
        return url.replace("?dl=0", "?dl=1")
    return url

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/optimize", methods=["POST"])
def optimize():
    data = request.json
    url = fix_link(data.get("url"))

    uid = str(uuid.uuid4())
    input_path = f"{TEMP}/{uid}.zip"
    output_path = f"{OUTPUT}/{uid}.zip"

    try:
        # download file
        with requests.get(url, stream=True) as r:
            with open(input_path, "wb") as f:
                for chunk in r.iter_content(8192):
                    f.write(chunk)

        # jalankan bash script
        subprocess.run([
            "bash",
            "optimizer/optimize_script.sh",
            input_path
        ], check=True)

        # copy hasil (anggap overwrite input)
        shutil.copy(input_path, output_path)

        return jsonify({
            "status": "success",
            "download": f"/download/{uid}"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

@app.route("/download/<id>")
def download(id):
    return send_file(f"{OUTPUT}/{id}.zip", as_attachment=True)

app.run(host="0.0.0.0", port=5000)
