import os
import uuid
from flask import Flask, render_template, request, send_from_directory, url_for
from manifest_generator import generate_manifest

app = Flask(__name__)

GEN_DIR = os.path.join(app.root_path, "static", "generated")
os.makedirs(GEN_DIR, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():
    image_url = None

    if request.method == "POST":
        # Pull form fields (with sensible fallbacks)
        tracking_number = request.form.get("tracking_number", "SGX 0000 0000 0000")
        status = request.form.get("status", "In Transit")

        sender = {
            "name": request.form.get("sender_name", ""),
            "address": request.form.get("sender_address", ""),
            "city_country": request.form.get("sender_city_country", ""),
            "contact": request.form.get("sender_contact", ""),
        }
        receiver = {
            "name": request.form.get("receiver_name", ""),
            "address": request.form.get("receiver_address", ""),
            "city_country": request.form.get("receiver_city_country", ""),
            "contact": request.form.get("receiver_contact", ""),
        }

        ship_date = request.form.get("ship_date", "")
        delivery_date = request.form.get("delivery_date", "")
        service_type = request.form.get("service_type", "Express Priority")
        reference = request.form.get("reference", "")
        origin_hub = request.form.get("origin_hub", "")
        destination_hub = request.form.get("destination_hub", "")

        # Single content row from the simple form (extend this to multiple rows if needed)
        contents = [{
            "qty": request.form.get("item_qty", "1"),
            "desc": request.form.get("item_desc", "Package"),
            "weight": request.form.get("item_weight", "1.0 kg"),
            "value": request.form.get("item_value", "0.00"),
        }]

        # Unique filename per request so multiple users don't overwrite each other
        filename = f"manifest_{uuid.uuid4().hex[:10]}.png"
        output_path = os.path.join(GEN_DIR, filename)

        generate_manifest(
            tracking_number=tracking_number,
            status=status,
            sender=sender,
            receiver=receiver,
            ship_date=ship_date,
            delivery_date=delivery_date,
            service_type=service_type,
            contents=contents,
            reference=reference,
            origin_hub=origin_hub,
            destination_hub=destination_hub,
            output_path=output_path,
        )

        image_url = url_for("static", filename=f"generated/{filename}")

    return render_template("index.html", image_url=image_url)


if __name__ == "__main__":
    # debug=True gives auto-reload + in-browser tracebacks while developing
    app.run(debug=True, host="0.0.0.0", port=5000)
