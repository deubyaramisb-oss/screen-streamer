import numpy as np
from flask import Flask, Response
import cv2
import mss

app = Flask(__name__)


@app.route("/")
def index():
  return """
    <html>
        <head><title>Screen Streamer</title></head>
        <body style="margin:0; background:black; text-align:center;">
            <img src="/video_feed" style="max-width:100%; height:auto;" />
        </body>
    </html>
    """


def generate_frames():
  with mss.mss() as sct:
    monitor = sct.monitors[1]  # Captura el monitor principal
    while True:
      screenshot = sct.grab(monitor)
      frame = np.array(screenshot)
      # Convertir BGRA de mss a BGR de OpenCV
      frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

      # Reducir resolución ligeramente para optimizar el rendimiento de red
      frame = cv2.resize(frame, (0, 0), fx=0.7, fy=0.7)

      success, buffer = cv2.imencode(
          ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70]
      )
      if not success:
        continue
      frame_bytes = buffer.tobytes()
      yield (
          b"--frame\r\n"
          b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
      )


@app.route("/video_feed")
def video_feed():
  return Response(
      generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame"
  )


if __name__ == "__main__":
  # Escucha en todas las interfaces de red para permitir conexiones de otros dispositivos
  app.run(host="0.0.0.0", port=5000, threaded=True)
