# AI Powered Intelligent Tractor Resale Price Prediction and Marketing Analysis
University of Narowal, Department of Computer Science

Semester 5 Machine Learning project (Flask + Multiple Linear Regression).

## Run in VS Code
Open this folder (File > Open Folder), then in the terminal:

    pip install -r requirements.txt
    python train_model.py
    python analysis.py
    python app.py

Open http://127.0.0.1:5000

## Machine learning
- Model: Multiple Linear Regression (sklearn LinearRegression)
- Numeric factors: Year, HP, Hours
- Categorical factors: Brand, Model, Condition, Transmission, Location (one-hot encoded)
- Split: 80% train / 20% test. Scores are printed by train_model.py and saved in model_info.json
- Decision Tree and Random Forest are trained only for comparison

## Saved data
Predictions, tractor comparisons and budget searches are saved in predictions_log.csv, comparisons_log.csv and budget_searches_log.csv (open in Excel).
Close the file in Excel before predicting, otherwise Windows blocks saving.

## Image scanner (no API key, works offline)
Upload a tractor photo. The scanner compares it with the photos in `templates/static/tractors`
and returns the closest model (nearest neighbour on image features). It fills Brand and Model
in the predictor and then asks for HP, year, hours and condition. The price comes from the
Linear Regression model.

It recognises the tractors that are in the photo library. A photo of a tractor that is not in
the library is reported as "not recognised" and the user selects the model by hand.

## Tractor pictures
The photos in `templates/static/tractors` are shown in the price result, the comparison, the budget
results and the scanner. A photo must be named after the model (for example `MF 350.jpg`, `5403.jpg`).
A model without a photo shows a "Photo not available" tile. Add the photo, restart `python app.py`,
and it appears everywhere, including in the scanner.

## Proof that it is regression
Run `python prove_regression.py`. It prints the learned equation, a prediction for a tractor that is not in the dataset (checked by hand with intercept + coefficients) and results on tractors the model never saw.
