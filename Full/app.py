from flask import Flask, render_template, request, jsonify, send_file
import requests
import os

app = Flask(__name__)
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/download", methods=["POST"])
def download():
    url = request.json.get("url")
    quality = request.json.get("quality", "hdplay")
    format_type = request.json.get("format", "video")

    try:
        api_url = "https://tikwm.com/api/"
        payload = {"url": url, "hd": 1}
        resp = requests.post(api_url, data=payload)
        data = resp.json()

        if data["code"] != 0:
            return jsonify({"error": data["msg"]}), 400

        video = data["data"]
        video_id = video["id"]

        if format_type == "audio":
            dl_url = video.get("music")
            filename = f"{video_id}.mp3"
        elif format_type == "photo":
            images = video.get("images", [])
            saved = []
            for i, img_url in enumerate(images):
                r = requests.get(img_url, stream=True)
                fname = f"{video_id}_img_{i+1}.jpg"
                with open(os.path.join(DOWNLOAD_FOLDER, fname), "wb") as f:
                    for chunk in r.iter_content(8192):
                        f.write(chunk)
                saved.append(fname)
            return jsonify({"success": True, "files": saved})
        else:
            dl_url = video.get("hdplay") if quality == "hdplay" else video.get("play")
            filename = f"{video_id}.mp4"

        filepath = os.path.join(DOWNLOAD_FOLDER, filename)
        r = requests.get(dl_url, stream=True)
        with open(filepath, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)

        return jsonify({"success": True, "file": filename})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/file/<filename>")
def get_file(filename):
    return send_file(os.path.join(DOWNLOAD_FOLDER, filename), as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
