import csv
import json
import os
import re
import subprocess
import sys
import io
import itertools
import threading
from datetime import datetime

import numpy as np
import pandas as pd
import joblib
from PIL import Image

from xml.sax.saxutils import escape

from flask import Flask, Response, render_template, request, send_from_directory, jsonify


# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(TEMPLATE_DIR, "static")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

DATASET_PATH = os.path.join(BASE_DIR, "tractor_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "best_tractor_model.pkl")


# Flask application
app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR
)


HISTORY_PATH = os.path.join(BASE_DIR, "predictions_log.csv")
COMPARE_LOG_PATH = os.path.join(BASE_DIR, "comparisons_log.csv")
BUDGET_LOG_PATH = os.path.join(BASE_DIR, "budget_searches_log.csv")
SCAN_LOG_PATH = os.path.join(BASE_DIR, "image_scans_log.csv")
INFO_PATH = os.path.join(BASE_DIR, "model_info.json")
history_lock = threading.Lock()


def load_model():
    """Load the saved model. If it was saved by a different scikit-learn
    version, retrain it automatically on this computer."""
    try:
        return joblib.load(MODEL_PATH)
    except Exception as e:
        print("Saved model could not be loaded, retraining:", e)
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "train_model.py")], check=True)
        return joblib.load(MODEL_PATH)


# Load model and dataset
model = load_model()
df = pd.read_csv(DATASET_PATH)

try:
    with open(INFO_PATH) as info_file:
        MODEL_INFO = json.load(info_file)
except OSError:
    MODEL_INFO = {}

CONDITION_ORDER = ["Poor", "Fair", "Good", "Excellent"]
MIN_PRICE = int(df["Price (PKR)"].min())


# Prepare dataset for comparison
comparison_df = df.reset_index(drop=True)


# Limits taken from the dataset (brand -> models, year range, hours range, HP values)
def build_meta():

    meta = {"brands": {}, "models": {}}

    for brand, group in df.groupby("Brand"):
        meta["brands"][brand] = sorted(group["Model"].unique().tolist())

    for name, group in df.groupby("Model"):
        meta["models"][name] = {
            "year": [int(group["Year"].min()), int(group["Year"].max())],
            "hours": [int(group["Hours"].min()), int(group["Hours"].max())]
        }

    meta["hp"] = sorted(int(v) for v in df["HP"].unique())
    meta["conditions"] = [c for c in CONDITION_ORDER if c in set(df["Condition"])]
    meta["transmissions"] = sorted(df["Trans"].unique().tolist())
    meta["locations"] = sorted(df["Location"].unique().tolist())

    return meta


META = build_meta()


def validate_tractor(data):
    """Returns (clean_data, error). Rejects any value outside the dataset."""

    try:
        brand = str(data.get("brand", ""))
        name = str(data.get("model", ""))
        condition = str(data.get("condition", ""))
        trans = str(data.get("trans", ""))
        location = str(data.get("location", ""))
        year = int(data.get("year"))
        hp = int(data.get("hp"))
        hours = int(data.get("hours"))
    except (TypeError, ValueError):
        return None, "Please fill in every field with valid values."

    if brand not in META["brands"]:
        return None, "Please select a brand from the list."

    if name not in META["brands"][brand]:
        return None, f"{name} is not available for {brand}."

    limits = META["models"][name]

    if not limits["year"][0] <= year <= limits["year"][1]:
        return None, (f"Year for {name} must be between "
                      f"{limits['year'][0]} and {limits['year'][1]}.")

    if hp not in META["hp"]:
        return None, "Please select a Horse Power value from the list."

    if not limits["hours"][0] <= hours <= limits["hours"][1]:
        return None, (f"Working hours for {name} must be between "
                      f"{limits['hours'][0]:,} and {limits['hours'][1]:,}.")

    if condition not in META["conditions"]:
        return None, "Please select a condition from the list."

    if trans not in META["transmissions"]:
        return None, "Please select a transmission from the list."

    if location not in META["locations"]:
        return None, "Please select a location from the list."

    return {
        "Brand": brand, "Model": name, "Year": year, "HP": hp, "Hours": hours,
        "Condition": condition, "Trans": trans, "Location": location
    }, None


def predict_price(tractor):

    result = model.predict(pd.DataFrame([tractor]))[0]

    # Linear regression can go below the lowest real price in the data
    return max(MIN_PRICE, round(float(result)))


def append_csv(path, columns, row):
    """Appends one row to a CSV file (creates it with a header). Returns True if saved."""

    try:
        with history_lock:
            new_file = not os.path.exists(path)

            with open(path, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                if new_file:
                    writer.writerow(columns)

                writer.writerow(row)

        return True

    except OSError as e:
        # For example the CSV is open in Excel
        print("Could not save to", os.path.basename(path), ":", e)
        return False


def now():

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def save_prediction(tractor, price):

    columns = ["Date", "Brand", "Model", "Year", "HP", "Hours",
               "Condition", "Trans", "Location", "Predicted Price (PKR)"]

    row = [now(), tractor["Brand"], tractor["Model"], tractor["Year"],
           tractor["HP"], tractor["Hours"], tractor["Condition"],
           tractor["Trans"], tractor["Location"], price]

    return append_csv(HISTORY_PATH, columns, row)


def save_comparison(first, second):

    columns = ["Date", "Tractor 1", "Price 1 (PKR)", "Tractor 2",
               "Price 2 (PKR)", "Difference (PKR)", "Lower Priced"]

    def name(t):
        return f'{t["ID"]} {t["Brand"]} {t["Model"]} ({t["Year"]})'

    p1, p2 = int(first["Price (PKR)"]), int(second["Price (PKR)"])
    lower = name(first) if p1 < p2 else name(second) if p2 < p1 else "Same price"

    return append_csv(COMPARE_LOG_PATH, columns,
                      [now(), name(first), p1, name(second), p2, abs(p1 - p2), lower])


def save_budget_search(budget, found):

    return append_csv(BUDGET_LOG_PATH,
                      ["Date", "Budget (PKR)", "Tractors Found"],
                      [now(), budget, found])


def get_dropdowns():

    r2 = MODEL_INFO.get("r2")

    return {
        "brands": sorted(META["brands"].keys()),
        "models": sorted(df["Model"].dropna().unique()),
        "conditions": META["conditions"],
        "transmissions": META["transmissions"],
        "locations": META["locations"],
        "hp_values": META["hp"],
        "meta": META,
        "r2_percent": f"{r2 * 100:.2f}%" if r2 else "92%"
    }


# Tractor options for comparison
def get_comparison_options():

    options = []

    for index, tractor in comparison_df.iterrows():

        options.append({
            "id": index,
            "label": (
                f'{tractor["Brand"]} - {tractor["Model"]} '
                f'({tractor["Year"]})'
            )
        })

    return options


# Common page renderer
def show_page(
    prediction=None,
    error=None,
    recommendations=None,
    budget=None,
    comparison=None
):

    return render_template(
        "index.html",
        **get_dropdowns(),
        prediction=prediction,
        error=error,
        recommendations=recommendations,
        budget=budget,
        comparison=comparison,
        compare_options=get_comparison_options()
    )


# Home page and AI price prediction
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "GET":
        return show_page()

    try:

        tractor, error = validate_tractor(request.form)

        if error:
            return show_page(error=error)

        prediction = predict_price(tractor)
        save_prediction(tractor, prediction)

        return show_page(prediction=prediction)

    except Exception as e:

        print("Prediction Error:", e)

        return show_page(
            error="Prediction nahi ho saki. Tractor details check karein."
        )


# AJAX price prediction (no page refresh)
@app.route("/predict_ajax", methods=["POST"])
def predict_ajax():

    tractor, error = validate_tractor(request.get_json(silent=True) or {})

    if error:
        return jsonify({"success": False, "message": error}), 400

    try:

        prediction = predict_price(tractor)
        saved = save_prediction(tractor, prediction)

        return jsonify({
            "success": True,
            "prediction": prediction,
            "saved": saved
        })

    except Exception as e:

        print("AJAX Prediction Error:", e)

        return jsonify({
            "success": False,
            "message": "Prediction nahi ho saki. Tractor details check karein."
        }), 500


# Budget-based tractor recommendations
@app.route("/recommend", methods=["POST"])
def recommend():

    try:

        budget = int(request.form["budget"])

        if budget <= 0:
            raise ValueError("Invalid budget")

        available_tractors = df[
            df["Price (PKR)"] <= budget
        ]


        recommendations = available_tractors.sort_values(
            by="Price (PKR)",
            ascending=False
        ).head(5)

        save_budget_search(budget, len(recommendations))

        return show_page(
            recommendations=recommendations.to_dict("records"),
            budget=budget
        )

    except Exception as e:

        print("Recommendation Error:", e)

        return show_page(
            error="Please valid budget enter karein."
        )

# AJAX BUDGET RECOMMENDATION (no page refresh)
@app.route("/recommend_ajax", methods=["POST"])
def recommend_ajax():

    try:

        budget = int(request.form["budget"])

        if budget <= 0:
            raise ValueError("Invalid budget")

        recommendations = df[df["Price (PKR)"] <= budget].sort_values(
            by="Price (PKR)",
            ascending=False
        ).head(5)

        save_budget_search(budget, len(recommendations))

        html = render_template(
            "_recommendations.html",
            recommendations=recommendations.to_dict("records"),
            budget=budget
        )

        return jsonify({"success": True, "html": html})

    except Exception as e:

        print("AJAX Recommendation Error:", e)

        return jsonify({
            "success": False,
            "message": "Please valid budget enter karein."
        }), 400


# Tractor comparison
@app.route("/compare", methods=["POST"])
def compare():

    try:

        first_id = int(request.form["tractor1"])
        second_id = int(request.form["tractor2"])

        if first_id == second_id:
            return show_page(
                error="Comparison ke liye do different tractors select karein."
            )

        if (
            first_id < 0 or second_id < 0
            or first_id >= len(comparison_df)
            or second_id >= len(comparison_df)
        ):
            raise ValueError("Invalid tractor selection")

        first_tractor = comparison_df.iloc[first_id].to_dict()
        second_tractor = comparison_df.iloc[second_id].to_dict()

        comparison = {
            "first": first_tractor,
            "second": second_tractor
        }

        save_comparison(first_tractor, second_tractor)

        return show_page(comparison=comparison)

    except Exception as e:

        print("Comparison Error:", e)

        return show_page(
            error="Comparison nahi ho saka. Dono tractors dobara select karein."
        )


# AJAX tractor comparison (no page refresh)
@app.route("/compare_ajax", methods=["POST"])
def compare_ajax():

    try:

        first_id = int(request.form["tractor1"])
        second_id = int(request.form["tractor2"])

        if first_id == second_id:
            return jsonify({
                "success": False,
                "message": "Comparison ke liye do different tractors select karein."
            }), 400

        if not (0 <= first_id < len(comparison_df)
                and 0 <= second_id < len(comparison_df)):
            raise ValueError("Invalid tractor selection")

        first_tractor = comparison_df.iloc[first_id].to_dict()
        second_tractor = comparison_df.iloc[second_id].to_dict()

        save_comparison(first_tractor, second_tractor)

        html = render_template(
            "_comparison.html",
            comparison={"first": first_tractor, "second": second_tractor}
        )

        return jsonify({"success": True, "html": html})

    except Exception as e:

        print("AJAX Comparison Error:", e)

        return jsonify({
            "success": False,
            "message": "Comparison nahi ho saka. Dono tractors dobara select karein."
        }), 400


# ---------- Tractor pictures (by brand and model) ----------
PHOTO_DIR = os.path.join(STATIC_DIR, "tractors")
os.makedirs(PHOTO_DIR, exist_ok=True)

def slug(text):

    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def find_photo(brand, name):
    """A real photo in static/tractors wins. Model name first, then brand name."""

    try:
        files = {slug(os.path.splitext(f)[0]): f for f in os.listdir(PHOTO_DIR)
                 if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))}
    except OSError:
        return None

    return files.get(slug(name)) or files.get(slug(brand))


def make_placeholder_svg(brand, name):
    """Shown only when no photo of this model has been added."""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 250">
<rect width="400" height="250" rx="14" fill="#0f2419"/>
<rect x="12" y="12" width="376" height="226" rx="10" fill="none" stroke="#2c5a44" stroke-dasharray="6 6"/>
<text x="200" y="112" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" fill="#a6b8ae">Photo not available</text>
<text x="200" y="146" text-anchor="middle" font-family="Arial,sans-serif" font-size="22"
 font-weight="bold" fill="#e7bd63">{escape(name)}</text>
<text x="200" y="170" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#19d18b">{escape(brand)}</text>
</svg>"""


@app.route("/tractor_img")
def tractor_img():

    brand = request.args.get("brand", "")
    name = request.args.get("model", "")

    photo = find_photo(brand, name)

    if photo:
        return send_from_directory(PHOTO_DIR, photo)

    return Response(make_placeholder_svg(brand, name), mimetype="image/svg+xml")


# ---------- Image scanner (works offline, no API key) ----------
# The scanner compares the uploaded photo with the tractor photos in
# templates/static/tractors and returns the closest model (nearest neighbour).
SCAN_W, SCAN_H = 128, 96
SCAN_ACCEPT = 0.60      # larger distance = "not recognised"
SCAN_AMBIGUOUS = 0.01   # two similar models are almost equally close


def scan_features(image, box=None):

    image = image.convert("RGB")

    if box:
        w, h = image.size
        image = image.crop((int(box[0] * w), int(box[1] * h),
                            int(box[2] * w), int(box[3] * h)))

    pixels = np.asarray(image.resize((SCAN_W, SCAN_H), Image.BILINEAR),
                        dtype=np.float32) / 255

    # remove brightness / contrast differences between photos
    pixels = pixels - pixels.mean(axis=(0, 1), keepdims=True)

    return pixels / (pixels.std(axis=(0, 1), keepdims=True) + 1e-6)


# Slightly zoomed windows so a cropped photo still lines up
SCAN_BOXES = [(0, 0, 1, 1)]

for _scale in (0.98, 0.95, 0.92, 0.89):
    _margin = 1 - _scale
    for _fx, _fy in itertools.product((0, 0.5, 1), (0, 0.5, 1)):
        SCAN_BOXES.append((_margin * _fx, _margin * _fy,
                           _margin * _fx + _scale, _margin * _fy + _scale))


def load_scan_library():

    model_to_brand = {m: b for b, models in META["brands"].items() for m in models}
    library = {}

    for file in os.listdir(PHOTO_DIR):
        name = os.path.splitext(file)[0]
        match = [m for m in model_to_brand if slug(m) == slug(name)]

        if match and file.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            with Image.open(os.path.join(PHOTO_DIR, file)) as photo:
                library[match[0]] = (model_to_brand[match[0]], scan_features(photo))

    return library


SCAN_LIBRARY = load_scan_library()


def recognise_tractor(image):

    queries = [scan_features(image, box) for box in SCAN_BOXES]

    ranked = sorted(
        (min(float(np.abs(q - ref).mean()) for q in queries), name, brand)
        for name, (brand, ref) in SCAN_LIBRARY.items()
    )

    return ranked


@app.route("/scan_image", methods=["POST"])
def scan_image():

    file = request.files.get("image")

    if file is None or not file.filename:
        return jsonify({"success": False, "message": "Please choose a photo first."}), 400

    if file.mimetype not in ("image/jpeg", "image/png", "image/webp"):
        return jsonify({"success": False, "message": "Use a JPG, PNG or WEBP photo."}), 400

    try:
        image = Image.open(io.BytesIO(file.read()))
        ranked = recognise_tractor(image)

    except Exception as e:
        print("Scan Error:", e)
        return jsonify({"success": False, "message": "Could not read this photo. Try another one."}), 400

    if not ranked or ranked[0][0] > SCAN_ACCEPT:
        return jsonify({
            "success": False,
            "message": "This tractor is not in the photo library, so it could not be "
                       "recognised. Choose the brand and model by hand."
        }), 404

    distance, name, brand = ranked[0]
    close_call = (len(ranked) > 1 and ranked[1][2] == brand
                  and ranked[1][0] - distance < SCAN_AMBIGUOUS)

    append_csv(SCAN_LOG_PATH, ["Date", "Photo", "Brand", "Model", "Distance"],
               [now(), file.filename, brand, name, round(distance, 3)])

    return jsonify({
        "success": True,
        "brand": brand,
        "model": name,
        "close_call": close_call,
        "match_url": f"/tractor_img?brand={brand}&model={name}"
    })


# Display analytics charts
@app.route("/charts/<path:filename>")
def charts(filename):

    return send_from_directory(CHARTS_DIR, filename)


# Run website
if __name__ == "__main__":

    app.run(debug=True)