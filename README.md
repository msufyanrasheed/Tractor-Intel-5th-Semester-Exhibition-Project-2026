🚜 AI-Powered Intelligent Tractor Resale Price Prediction and Marketing Analysis

<p align="center">
  <b>An Intelligent Machine Learning-Based Tractor Price Prediction System</b>
</p><p align="center">
  Developed at the University of Narowal | Department of Computer Science
</p>---

📌 Project Overview

The AI-Powered Intelligent Tractor Resale Price Prediction and Marketing Analysis System is a web-based application developed using Python, Flask, and Machine Learning.

The main purpose of this project is to predict the resale prices of tractors based on their specifications, manufacturing year, horsepower, engine hours, condition, and other relevant factors.

The system also provides tractor recommendations, image-based tractor lookup, tractor comparison, prediction history, and marketing analysis.

This project demonstrates the practical application of Artificial Intelligence and Machine Learning in the agricultural sector.

🎯 Project Objectives

- Predict tractor resale prices using Machine Learning.
- Help buyers and sellers estimate tractor market values.
- Provide budget-based tractor recommendations.
- Compare different tractor models and specifications.
- Find matching tractor models through image lookup.
- Analyze tractor market trends through data visualization.
- Develop an interactive and user-friendly web application.

✨ Key Features

1. AI-Based Tractor Price Prediction

Predicts estimated tractor resale prices using a trained Machine Learning model.

2. Tractor Image Lookup

Allows users to upload tractor images and find matching tractor models from the available image collection.

3. Budget-Based Recommendations

Suggests suitable tractors according to the user's available budget.

4. Tractor Comparison

Allows users to compare different tractor models and their specifications.

5. Marketing Analysis

Provides graphical insights into tractor prices, brands, manufacturing years, and other dataset characteristics.

6. Prediction History

Maintains records of previous tractor price predictions.

7. Interactive Web Interface

Provides a user-friendly interface developed using Flask, HTML, CSS, and JavaScript.

🧠 Machine Learning Methodology

The primary Machine Learning algorithm used for price prediction is Multiple Linear Regression.

The model uses different tractor features to estimate resale prices.

Numerical Features:

- Manufacturing Year
- Horsepower (HP)
- Engine Hours

Categorical Features:

- Tractor Brand
- Tractor Model
- Tractor Condition
- Transmission
- Location

Categorical features are processed using One-Hot Encoding.

Dataset Splitting:

- 80% Training Data
- 20% Testing Data

The project also includes additional regression model experiments for comparison.

🛠️ Technologies Used

Technology| Purpose
Python| Main programming language
Flask| Web application framework
Pandas| Data processing
NumPy| Numerical operations
Scikit-learn| Machine Learning
Matplotlib| Data visualization
Joblib| Model saving and loading
HTML| Web page structure
CSS| Web page styling
JavaScript| Interactive functionality

📂 Project Structure

Tractor-Intel-5th-Semester-Exhibition-Project-2026/
│
├── charts/
│
├── templates/
│   ├── static/
│   │   ├── tractors/
│   │   ├── script.js
│   │   ├── style.css
│   │   └── university_logo.jpg
│   │
│   ├── index.html
│   ├── _comparison.html
│   └── _recommendations.html
│
├── app.py
├── analysis.py
├── train_model.py
├── check_dataset.py
├── extract_dataset.py
├── prove_regression.py
├── tractor_dataset.csv
├── best_tractor_model.pkl
├── model_info.json
├── requirements.txt
├── README.md
└── .gitignore

⚙️ Installation and Setup

Follow these steps to run the project on your computer.

Step 1: Clone the Repository

git clone https://github.com/msufyanrasheed/Tractor-Intel-5th-Semester-Exhibition-Project-2026.git

Step 2: Open the Project Folder

cd Tractor-Intel-5th-Semester-Exhibition-Project-2026

Step 3: Install Required Libraries

pip install -r requirements.txt

Step 4: Train the Machine Learning Model

python train_model.py

Step 5: Run Marketing Analysis

python analysis.py

Step 6: Start the Flask Application

python app.py

Step 7: Open the Application

Open your browser and visit:

http://127.0.0.1:5000

👥 Project Team

This project was collaboratively developed by a team of four students as part of the 5th Semester University Exhibition Project at the University of Narowal.

No.| Team Member Name
1| M. Sufyan Rasheed
2| Abdullah Saleem
3| Usama Saeed
4| Husnain Abbas

Team Size: 4 Members

University: University of Narowal

Department: Computer Science

Semester: 5th Semester

Project Type: University Exhibition / Semester Project

🚀 Future Improvements

- Integration of real-time tractor market data.
- Advanced image recognition using Deep Learning.
- Improved Machine Learning prediction accuracy.
- Support for additional tractor brands and models.
- Deployment on a cloud hosting platform.

🎓 Academic Information

Project Title: AI-Powered Intelligent Tractor Resale Price Prediction and Marketing Analysis

University: University of Narowal

Department: Computer Science

Semester: 5th Semester

Academic Year: 2026

Project Domain: Artificial Intelligence, Machine Learning, Data Science, and Web Development.

---

<p align="center">
  <b>Developed with Python, Flask and Machine Learning 🚜</b>
  <br>
  University of Narowal | Computer Science
</p>

## 📸 Project Screenshots

### 1. Home Page
![Home Page](Screenshots/home.png)

### 2. Tractor Price Prediction
![Price Prediction](Screenshots/price_prediction.png)

### 3. Tractor Recommendations
![Recommendations](Screenshots/recommendations.png)

### 4. Tractor Comparison
![Tractor Comparison](Screenshots/tractor_comparison.png)

### 5. Analytics Dashboard
![Analytics Dashboard](Screenshots/analytics.png)
