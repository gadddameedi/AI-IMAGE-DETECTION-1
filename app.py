import base64, io, os

from flask import Flask, render_template, request

from inference import predict

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
ALLOWED = {"jpg", "jpeg", "png", "webp"}

def page(status=200, **context):
    return render_template("index.html", **context), status

@app.get("/")
def home():
    return page()

@app.post("/predict")
def classify():
    file = request.files.get("image")
    if not file or not file.filename:
        return page(400, error="Choose an image first.")
    if file.filename.rsplit(".", 1)[-1].lower() not in ALLOWED:
        return page(400, error="Unsupported file type. Use JPG, PNG or WEBP.")
    data = file.read()
    try:
        result = predict(io.BytesIO(data))
    except Exception:
        app.logger.exception("Could not read upload")
        return page(400, error="That file could not be read as an image. Try another one.")
    preview = f"data:{file.mimetype};base64,{base64.b64encode(data).decode()}"
    return page(result=result, preview=preview, filename=file.filename)

@app.errorhandler(413)
def too_large(_):
    return page(413, error="That file is over 10 MB. Upload a smaller one.")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
