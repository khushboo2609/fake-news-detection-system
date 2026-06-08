from flask import Flask, render_template, request, jsonify
import joblib
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
import os
import re
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
import nltk
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# Download NLTK data if not available
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

class FakeNewsDetector:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.preprocess_func = None
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
        self.load_model()
    
    def load_model(self):
        """Load the trained model and components"""
        try:
            # Try to load the best model first
            model_path = os.path.join('models', 'best_fake_news_model.pkl')
            if os.path.exists(model_path):
                try:
                    self.model = joblib.load(model_path)
                    print("✓ Best model loaded successfully")
                except Exception as e:
                    print(f"✗ Error loading best model: {e}")
                    # Try alternative models
                    for alt_model in ['random_forest_model.pkl', 'logistic_regression_model.pkl', 'naive_bayes_model.pkl']:
                        alt_path = os.path.join('models', alt_model)
                        if os.path.exists(alt_path):
                            try:
                                self.model = joblib.load(alt_path)
                                print(f"✓ Alternative model loaded: {alt_model}")
                                break
                            except Exception as alt_e:
                                print(f"✗ Error loading {alt_model}: {alt_e}")
            else:
                print("✗ Model file not found")
            
            # Load vectorizer
            vectorizer_path = os.path.join('models', 'tfidf_vectorizer.pkl')
            if os.path.exists(vectorizer_path):
                try:
                    self.vectorizer = joblib.load(vectorizer_path)
                    print("✓ Vectorizer loaded successfully")
                    
                    # Test if vectorizer is properly fitted
                    test_transform = self.vectorizer.transform(["test"])
                    print("✓ Vectorizer is properly fitted")
                except Exception as e:
                    print(f"✗ Error with vectorizer: {e}")
                    print("✓ Creating new TF-IDF vectorizer as fallback")
                    self.vectorizer = self.create_fallback_vectorizer()
            else:
                print("✗ Vectorizer file not found")
                print("✓ Creating new TF-IDF vectorizer as fallback")
                self.vectorizer = self.create_fallback_vectorizer()
            
            # Skip loading preprocessing function due to version incompatibility
            # Use built-in preprocessing instead
            print("✓ Using built-in preprocessing function")
            
        except Exception as e:
            print(f"Error loading model components: {e}")
            self.model = None
            self.vectorizer = None
    
    def create_fallback_vectorizer(self):
        """Create a new TF-IDF vectorizer as fallback when saved one fails"""
        try:
            # Create a new vectorizer with similar parameters
            vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                lowercase=True,
                ngram_range=(1, 2)
            )
            
            # Train it with some sample data to make it functional
            sample_texts = [
                "This is a sample news article about politics and current events.",
                "Breaking news: Important political developments happening today.",
                "Sports news and entertainment updates from around the world.",
                "Technology and science news covering latest innovations.",
                "Economic news and financial market updates for investors.",
                "Health and medical news covering latest research findings.",
                "Weather and climate news affecting local communities.",
                "Education news and academic research developments.",
                "Business news covering corporate and industry updates.",
                "International news covering global events and politics."
            ]
            
            # Preprocess sample texts
            processed_samples = [self.preprocess_text(text) for text in sample_texts]
            
            # Fit the vectorizer
            vectorizer.fit(processed_samples)
            
            print("✓ Fallback vectorizer created and trained successfully")
            return vectorizer
            
        except Exception as e:
            print(f"✗ Error creating fallback vectorizer: {e}")
            return None
    
    def preprocess_text(self, text):
        """Preprocess text for prediction"""
        if pd.isna(text) or text == '':
            return ''
        
        try:
            # Convert to lowercase
            text = str(text).lower()
            
            # Remove special characters and digits
            text = re.sub(r'[^a-zA-Z\s]', ' ', text)
            
            # Remove extra whitespace
            text = ' '.join(text.split())
            
            # Tokenize
            try:
                tokens = word_tokenize(text)
            except:
                tokens = text.split()
            
            # Remove stopwords and short words
            tokens = [word for word in tokens if word not in self.stop_words and len(word) > 2]
            
            # Stemming
            try:
                tokens = [self.stemmer.stem(word) for word in tokens]
            except:
                pass
            
            return ' '.join(tokens)
        
        except Exception as e:
            print(f"Error preprocessing text: {e}")
            return ''
    
    def predict(self, text):
        """Predict if news is fake or real"""
        if not self.model or not self.vectorizer:
            return self.fallback_prediction(text, 'Model or vectorizer not loaded properly. Please check if model files exist.')
        
        try:
            # Always use built-in preprocessing
            processed_text = self.preprocess_text(text)
            
            if not processed_text or len(processed_text.strip()) == 0:
                return {
                    'error': 'Text could not be processed or is too short after preprocessing',
                    'prediction': 'UNKNOWN',
                    'confidence': 0.0
                }
            
            # Vectorize
            text_vector = self.vectorizer.transform([processed_text])
            
            # Predict
            prediction = self.model.predict(text_vector)[0]
            probabilities = self.model.predict_proba(text_vector)[0]
            confidence = max(probabilities)
            
            # Generate detailed feedback
            feedback = self.generate_detailed_feedback(text, 'REAL' if prediction == 1 else 'FAKE', confidence, processed_text)
            
            return {
                'prediction': 'REAL' if prediction == 1 else 'FAKE',
                'confidence': float(confidence),
                'probabilities': {
                    'fake': float(probabilities[0]),
                    'real': float(probabilities[1])
                },
                'processed_text': processed_text[:100] + '...' if len(processed_text) > 100 else processed_text,
                'feedback': feedback
            }
            
        except Exception as e:
            return self.fallback_prediction(text, f'Prediction failed: {str(e)}')
    
    def generate_detailed_feedback(self, original_text, prediction, confidence, processed_text):
        """Generate detailed feedback about the prediction"""
        feedback = []
        text_lower = original_text.lower()
        word_count = len(original_text.split())
        
        # Confidence level feedback
        if confidence > 0.9:
            feedback.append(f"🎯 High confidence ({confidence:.1%}) in {prediction} classification.")
        elif confidence > 0.7:
            feedback.append(f"⚖️ Moderate confidence ({confidence:.1%}) in {prediction} classification.")
        else:
            feedback.append(f"⚠️ Low confidence ({confidence:.1%}) in {prediction} classification. Consider additional verification.")
        
        # Prediction-specific analysis
        if prediction == "FAKE":
            feedback.append("🚨 This content shows characteristics commonly associated with fake news:")
            
            # Check for sensational language
            sensational_words = ['breaking', 'urgent', 'shocking', 'unbelievable', 'exclusive', 'leaked', 'secret', 'exposed']
            found_sensational = [word for word in sensational_words if word in text_lower]
            if found_sensational:
                feedback.append(f"   • Sensational language detected: {', '.join(found_sensational)}")
            
            # Check for clickbait patterns
            clickbait_patterns = ['you won\'t believe', 'doctors hate', 'this one trick', 'what happens next', 'will shock you']
            found_clickbait = [pattern for pattern in clickbait_patterns if pattern in text_lower]
            if found_clickbait:
                feedback.append(f"   • Clickbait patterns found: {', '.join(found_clickbait)}")
            
            # Check for emotional manipulation
            emotional_words = ['outraged', 'furious', 'devastated', 'terrified', 'amazing', 'incredible']
            found_emotional = [word for word in emotional_words if word in text_lower]
            if found_emotional:
                feedback.append(f"   • Emotional manipulation indicators: {', '.join(found_emotional)}")
            
            feedback.append("📋 Recommendations:")
            feedback.append("   • Verify with multiple reliable news sources")
            feedback.append("   • Check for official statements or press releases")
            feedback.append("   • Look for credible journalist bylines and publication dates")
            
        else:  # REAL
            feedback.append("✅ This content appears to be legitimate news based on:")
            
            # Positive indicators for real news
            real_indicators = []
            
            if any(word in text_lower for word in ['according to', 'sources say', 'reported', 'announced', 'stated']):
                real_indicators.append("Proper attribution and sourcing language")
            
            if any(word in text_lower for word in ['data', 'study', 'research', 'statistics', 'report']):
                real_indicators.append("Reference to data or research")
            
            if word_count > 100:
                real_indicators.append("Substantial content length suggesting detailed reporting")
            
            if not any(word in text_lower for word in ['breaking', 'urgent', 'shocking', 'unbelievable']):
                real_indicators.append("Absence of sensational language")
            
            for indicator in real_indicators:
                feedback.append(f"   • {indicator}")
            
            if not real_indicators:
                feedback.append("   • Content structure follows standard news reporting patterns")
            
            feedback.append("📋 Still recommended:")
            feedback.append("   • Cross-reference with other reputable news sources")
            feedback.append("   • Check the publication date and author credentials")
        
        # General content analysis
        if word_count < 50:
            feedback.append("⚠️ Note: Short text length may affect prediction accuracy.")
        elif word_count > 500:
            feedback.append("📄 Comprehensive content length supports analysis reliability.")
        
        # Final advice
        feedback.append("💡 Remember: Always practice media literacy and verify important news through multiple sources.")
        
        return feedback
    
    def fallback_prediction(self, text, error_reason):
        """Provide a basic fallback prediction when main model fails"""
        try:
            processed_text = self.preprocess_text(text)
            
            # Simple heuristic-based prediction as fallback
            fake_indicators = [
                'breaking', 'urgent', 'shocking', 'unbelievable', 'exclusive',
                'leaked', 'secret', 'hidden', 'exposed', 'revealed',
                'you won\'t believe', 'doctors hate', 'this one trick',
                'click here', 'share if you agree', 'like and share'
            ]
            
            text_lower = text.lower()
            found_indicators = [indicator for indicator in fake_indicators if indicator in text_lower]
            fake_score = len(found_indicators)
            
            # Basic scoring system
            if fake_score >= 3:
                prediction = "FAKE"
                confidence = min(70 + fake_score * 5, 95)
            elif fake_score >= 1:
                prediction = "FAKE"
                confidence = min(55 + fake_score * 10, 85)
            else:
                prediction = "REAL"
                confidence = max(60 - len(text_lower.split()) // 50, 55)
            
            # Generate detailed feedback for fallback prediction
            feedback = self.generate_fallback_feedback(text, prediction, confidence, found_indicators, error_reason)
            
            return {
                'prediction': prediction,
                'confidence': float(confidence / 100),
                'probabilities': {
                    'fake': float((100 - confidence) / 100) if prediction == 'REAL' else float(confidence / 100),
                    'real': float(confidence / 100) if prediction == 'REAL' else float((100 - confidence) / 100)
                },
                'processed_text': processed_text[:100] + '...' if len(processed_text) > 100 else processed_text,
                'note': f'Fallback prediction used due to: {error_reason}',
                'feedback': feedback
            }
            
        except Exception as e:
            return {
                'error': f'Both main and fallback prediction failed: {str(e)}',
                'prediction': 'ERROR',
                'confidence': 0.0
            }
    
    def generate_fallback_feedback(self, text, prediction, confidence, found_indicators, error_reason):
        """Generate detailed feedback for fallback predictions"""
        feedback = []
        
        # Start with the main classification reasoning
        if prediction == "FAKE":
            feedback.append("🚨 This content appears to be FAKE NEWS based on the following analysis:")
            
            # Analyze content characteristics for fake news
            if found_indicators:
                feedback.append(f"• Sensational language detected: '{', '.join(found_indicators)}'")
                feedback.append("• These words are commonly used in misleading headlines to grab attention")
            
            # Check for other fake news indicators
            text_lower = text.lower()
            fake_indicators = []
            
            if any(word in text_lower for word in ['breaking', 'urgent', 'shocking', 'unbelievable']):
                fake_indicators.append("Uses urgent/sensational language")
            
            if any(word in text_lower for word in ['click here', 'you won\'t believe', 'doctors hate', 'secret']):
                fake_indicators.append("Contains clickbait phrases")
            
            if any(word in text_lower for word in ['government hiding', 'they don\'t want you to know', 'cover-up']):
                fake_indicators.append("Promotes conspiracy theories")
            
            if len(text.split()) < 20:
                fake_indicators.append("Very short content (typical of misleading headlines)")
            
            if '!' in text and text.count('!') > 2:
                fake_indicators.append("Excessive use of exclamation marks")
            
            for indicator in fake_indicators:
                feedback.append(f"• {indicator}")
            
            if not fake_indicators and not found_indicators:
                feedback.append("• Content structure and language patterns suggest unreliable information")
            
            feedback.append(f"• Confidence: {confidence}% - Based on content analysis")
            
        else:  # REAL news
            feedback.append("✅ This content appears to be REAL NEWS based on the following analysis:")
            
            # Analyze content characteristics for real news
            real_indicators = []
            text_lower = text.lower()
            
            if any(word in text_lower for word in ['announced', 'reported', 'according to', 'officials said']):
                real_indicators.append("Uses formal reporting language")
            
            if any(word in text_lower for word in ['percent', '%', 'data', 'study', 'research']):
                real_indicators.append("Contains factual data and statistics")
            
            if len(text.split()) > 30:
                real_indicators.append("Substantial content length (typical of real news)")
            
            if not any(word in text_lower for word in ['breaking', 'shocking', 'unbelievable', 'secret']):
                real_indicators.append("Avoids sensational language")
            
            if text.count('!') <= 1:
                real_indicators.append("Appropriate use of punctuation")
            
            if any(word in text_lower for word in ['federal', 'government', 'official', 'department']):
                real_indicators.append("References official sources or institutions")
            
            for indicator in real_indicators:
                feedback.append(f"• {indicator}")
            
            if not real_indicators:
                feedback.append("• Content follows standard news reporting patterns")
                feedback.append("• No significant fake news indicators detected")
            
            feedback.append(f"• Confidence: {confidence}% - Based on content analysis")
        
        # Add verification advice
        feedback.append("")
        feedback.append("📋 Verification Tips:")
        feedback.append("• Check multiple reliable news sources")
        feedback.append("• Look for author credentials and publication date")
        feedback.append("• Verify facts with official sources")
        feedback.append("• Be cautious of emotional or sensational language")
        
        return feedback

# Initialize detector
detector = FakeNewsDetector()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text or len(text.strip()) < 10:
            return jsonify({
                'error': 'Please provide a longer text (at least 10 characters)',
                'success': False
            })
        
        result = detector.predict(text)
        result['success'] = True
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}',
            'success': False
        })

@app.route('/stats')
def get_stats():
    """Get model statistics"""
    stats = {
        'model_loaded': detector.model is not None,
        'vectorizer_loaded': detector.vectorizer is not None,
        'preprocessing_loaded': detector.preprocess_func is not None,
        'model_type': 'Random Forest' if detector.model else 'Unknown',
        'accuracy': '99.76%',
        'total_predictions': 0  # You can implement a counter
    }
    return jsonify(stats)


@app.route('/fetch-url', methods=['POST'])
def fetch_url():
    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'No URL provided', 'success': False})

        # Validate URL format
        parsed = urlparse(url)
        if not parsed.scheme in ['http', 'https']:
            return jsonify({'error': 'Invalid URL. Must start with http:// or https://', 'success': False})

        # Fetch the page
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; FakeNewsAI/1.0)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')

        # Remove scripts, styles, navbars, ads
        for tag in soup(['script', 'style', 'nav', 'footer', 'aside', 'advertisement']):
            tag.decompose()

        # Try to get article body (common tags used by news sites)
        article_text = ''
        for selector in ['article', '[class*="article"]', '[class*="content"]', 'main', '.story-body', '.post-content']:
            container = soup.select_one(selector)
            if container:
                article_text = container.get_text(separator=' ', strip=True)
                break

        # Fallback: grab all paragraph text
        if not article_text or len(article_text) < 100:
            paragraphs = soup.find_all('p')
            article_text = ' '.join(p.get_text(strip=True) for p in paragraphs)

        # Get title
        title = ''
        if soup.title:
            title = soup.title.string or ''

        if len(article_text.strip()) < 50:
            return jsonify({'error': 'Could not extract enough text from this URL. The site may block scraping.', 'success': False})

        return jsonify({
            'success': True,
            'text': article_text[:5000],  # Limit to 5000 chars
            'title': title,
            'url': url
        })

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timed out. The website took too long to respond.', 'success': False})
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Could not connect to the URL. Check if the link is valid.', 'success': False})
    except Exception as e:
        return jsonify({'error': f'Failed to fetch URL: {str(e)}', 'success': False})
    
    
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
