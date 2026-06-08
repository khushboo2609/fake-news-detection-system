# Fake News Detection System

## Overview

The Fake News Detection System is a Machine Learning and Natural Language Processing (NLP) based web application that analyzes news articles and predicts whether they are REAL or FAKE. The system uses text preprocessing, TF-IDF feature extraction, and trained machine learning models to classify news content and provide detailed feedback to users.

## Features

* Fake and real news classification
* News article analysis from text input
* URL-based news article extraction and analysis
* TF-IDF feature extraction
* NLP-based text preprocessing
* Confidence score generation
* Detailed prediction feedback
* Web-based user interface
* Fallback prediction mechanism for improved reliability

## Technologies Used

* Python
* Flask
* Machine Learning
* Natural Language Processing (NLP)
* Scikit-learn
* Pandas
* NumPy
* NLTK
* BeautifulSoup
* Joblib

## Project Workflow

1. News Article Input
2. Text Preprocessing
3. Tokenization and Stopword Removal
4. Stemming using Porter Stemmer
5. TF-IDF Vectorization
6. Machine Learning Prediction
7. Confidence Score Calculation
8. Result and Feedback Generation

## Project Structure

```text
Fake-News-Detection/
│
├── app.py
├── requirements.txt
├── README.md
├── models/
│   ├── best_fake_news_model.pkl
│   ├── random_forest_model.pkl
│   ├── logistic_regression_model.pkl
│   └── tfidf_vectorizer.pkl
│
├── templates/
├── static/
└── screenshots/
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/your-username/fake-news-detection-system.git
```

2. Move to the project directory:

```bash
cd fake-news-detection-system
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
python app.py
```

5. Open your browser and visit:

```text
http://localhost:5000
```

## Results

* Detects fake and real news articles with high accuracy.
* Provides confidence scores for predictions.
* Supports article extraction directly from URLs.
* Generates detailed explanations and verification recommendations.

## Future Enhancements

* Deep Learning based models
* Real-time fact-checking integration
* Multilingual fake news detection
* API support for external applications
* News source credibility analysis

Note: Large dataset and trained model files were excluded due to GitHub size limitations.

## Author

Khushboo Kumari

B.Tech CSE| M.Tech AI & DS with cyber security
