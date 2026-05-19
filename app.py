import os
import uuid
import threading
from pathlib import Path
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired, TwoFactorRequired

load_dotenv()

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500MB

ALLOWED_EXTENSIONS = {"mp4", "mov", "avi", "mkv"}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# State management
instagram_client: Client | None = None
upload_jobs: dict[str, dict] = {}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_client() -> Client:
    global instagram_client
    if instagram_client is None:
        raise RuntimeError("Belum login ke Instagram")
    return instagram_client


def do_upload(job_id: str, file_path: str, caption: str, post_type: str) -> None:
    job = upload_jobs[job_id]
    try:
        job["status"] = "uploading"
        client = get_client()
        path = Path(file_path)

        if post_type == "reel":
            client.clip_upload(path, caption=caption)
        else:
            client.video_upload(path, caption=caption)

        job["status"] = "done"
    except LoginRequired:
        job["status"] = "error"
        job["error"] = "Sesi Instagram habis, silakan login ulang"
    except Exception as e:
        job["status"] = "error"
        job["error"] = str(e)
    finally:
        try:
            os.remove(file_path)
        except OSError:
            pass


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/login", methods=["POST"])
def login():
    global instagram_client
    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    verification_code = data.get("verification_code", "").strip()

    if not username or not password:
        return jsonify({"success": False, "message": "Username dan password wajib diisi"}), 400

    try:
        cl = Client()
        cl.delay_range = [1, 3]

        session_file = f"session_{username}.json"
        if os.path.exists(session_file) and not verification_code:
            try:
                cl.load_settings(session_file)
                cl.login(username, password)
                instagram_client = cl
                return jsonify({"success": True, "message": f"Login berhasil sebagai @{username}"})
            except Exception:
                pass

        if verification_code:
            # Lanjutkan 2FA jika ada pending challenge
            cl.login(username, password, verification_code=verification_code)
        else:
            cl.login(username, password)

        cl.dump_settings(session_file)
        instagram_client = cl
        return jsonify({"success": True, "message": f"Login berhasil sebagai @{username}"})

    except TwoFactorRequired:
        return jsonify({"success": False, "require_2fa": True, "message": "Masukkan kode 2FA dari aplikasi authenticator"}), 200
    except ChallengeRequired:
        return jsonify({"success": False, "message": "Instagram meminta verifikasi tambahan. Coba dari browser dulu."}), 200
    except Exception as e:
        return jsonify({"success": False, "message": f"Login gagal: {str(e)}"}), 400


@app.route("/api/logout", methods=["POST"])
def logout():
    global instagram_client
    instagram_client = None
    return jsonify({"success": True})


@app.route("/api/status", methods=["GET"])
def status():
    if instagram_client is None:
        return jsonify({"logged_in": False})
    try:
        user = instagram_client.account_info()
        return jsonify({"logged_in": True, "username": user.username, "full_name": user.full_name})
    except Exception:
        return jsonify({"logged_in": False})


@app.route("/api/upload", methods=["POST"])
def upload():
    if instagram_client is None:
        return jsonify({"success": False, "message": "Belum login ke Instagram"}), 401

    if "video" not in request.files:
        return jsonify({"success": False, "message": "Tidak ada file video"}), 400

    file = request.files["video"]
    caption = request.form.get("caption", "")
    post_type = request.form.get("post_type", "feed")  # feed atau reel

    if file.filename == "":
        return jsonify({"success": False, "message": "Nama file kosong"}), 400

    if not allowed_file(file.filename):
        return jsonify({"success": False, "message": "Format video tidak didukung. Gunakan MP4, MOV, AVI, atau MKV"}), 400

    job_id = str(uuid.uuid4())
    filename = secure_filename(f"{job_id}_{file.filename}")
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(file_path)

    upload_jobs[job_id] = {
        "id": job_id,
        "filename": file.filename,
        "status": "queued",
        "error": None,
        "post_type": post_type,
    }

    thread = threading.Thread(target=do_upload, args=(job_id, file_path, caption, post_type), daemon=True)
    thread.start()

    return jsonify({"success": True, "job_id": job_id})


@app.route("/api/job/<job_id>", methods=["GET"])
def job_status(job_id: str):
    job = upload_jobs.get(job_id)
    if not job:
        return jsonify({"success": False, "message": "Job tidak ditemukan"}), 404
    return jsonify({"success": True, "job": job})


@app.route("/api/jobs", methods=["GET"])
def all_jobs():
    return jsonify({"jobs": list(upload_jobs.values())})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
