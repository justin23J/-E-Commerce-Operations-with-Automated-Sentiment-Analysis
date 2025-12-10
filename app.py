import nltk
from flask import Flask, request, jsonify, render_template_string
from textblob import TextBlob
from nltk.tokenize import sent_tokenize
import webbrowser
import threading
from datetime import datetime

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('brown', quiet=True)

app = Flask(__name__)

# HTML Template with Enhanced CSS
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Product Review Analyzer</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
    <style>
        :root {
            --primary: #4361ee;
            --primary-light: #4895ef;
            --secondary: #3f37c9;
            --success: #4cc9f0;
            --warning: #f72585;
            --danger: #f72585;
            --light: #f8f9fa;
            --dark: #212529;
            --gray: #6c757d;
            --light-gray: #e9ecef;
            --border-radius: 12px;
            --box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
            --transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Poppins', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.7;
            color: #4a4a4a;
            background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
            min-height: 100vh;
        }

        /* Header */
        .header {
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: white;
            padding: 1.5rem 0;
            box-shadow: 0 4px 12px rgba(67, 97, 238, 0.15);
            position: relative;
            overflow: hidden;
        }

        .header::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #4cc9f0, #f72585, #7209b7, #3a0ca3, #4361ee);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
        }

        @keyframes gradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .logo {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            font-size: 1.75rem;
            font-weight: 700;
            color: white;
            text-decoration: none;
        }

        .logo i {
            font-size: 2rem;
            color: #4cc9f0;
        }

        .nav-links {
            display: flex;
            gap: 2rem;
        }

        .nav-links a {
            color: rgba(255, 255, 255, 0.9);
            text-decoration: none;
            font-weight: 500;
            transition: var(--transition);
            position: relative;
        }

        .nav-links a:hover {
            color: white;
        }

        .nav-links a::after {
            content: '';
            position: absolute;
            bottom: -5px;
            left: 0;
            width: 0;
            height: 2px;
            background: white;
            transition: var(--transition);
        }

        .nav-links a:hover::after {
            width: 100%;
        }

        /* Main Container */
        .main-container {
            max-width: 1400px;
            margin: 2rem auto;
            padding: 0 2rem;
            display: grid;
            grid-template-columns: 1fr 2fr;
            gap: 2rem;
        }

        /* Sidebar */
        .sidebar {
            background: white;
            border-radius: var(--border-radius);
            box-shadow: var(--box-shadow);
            padding: 2rem;
            height: fit-content;
            position: sticky;
            top: 2rem;
        }

        .sidebar-header {
            margin-bottom: 1.5rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid var(--light-gray);
        }

        .sidebar-header h2 {
            color: var(--dark);
            font-size: 1.5rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .sidebar-header h2 i {
            color: var(--primary);
        }

        .metric-card {
            background: #f8f9ff;
            border-radius: var(--border-radius);
            padding: 1.25rem;
            margin-bottom: 1.25rem;
            border-left: 4px solid var(--primary);
            transition: var(--transition);
        }

        .metric-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
        }

        .metric-card h3 {
            font-size: 1rem;
            color: var(--gray);
            margin-bottom: 0.75rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .metric-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: var(--dark);
            margin-bottom: 0.5rem;
        }

        .progress-bar {
            height: 8px;
            background: var(--light-gray);
            border-radius: 4px;
            overflow: hidden;
            margin: 0.75rem 0;
        }

        .progress-fill {
            height: 100%;
            border-radius: 4px;
            background: linear-gradient(90deg, var(--primary), var(--primary-light));
        }

        /* Main Content */
        .content {
            background: white;
            border-radius: var(--border-radius);
            box-shadow: var(--box-shadow);
            padding: 2.5rem;
            margin-bottom: 2rem;
        }

        .content-header {
            margin-bottom: 2rem;
            text-align: center;
        }

        .content-header h1 {
            font-size: 2.25rem;
            color: var(--dark);
            margin-bottom: 1rem;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .content-header p {
            color: var(--gray);
            max-width: 600px;
            margin: 0 auto;
        }

        .input-group {
            margin-bottom: 2rem;
        }

        .input-group label {
            display: block;
            margin-bottom: 0.75rem;
            font-weight: 500;
            color: var(--dark);
        }

        textarea {
            width: 100%;
            min-height: 180px;
            padding: 1.25rem;
            border: 2px solid #e1e5ee;
            border-radius: var(--border-radius);
            font-family: inherit;
            font-size: 1rem;
            line-height: 1.6;
            resize: vertical;
            transition: var(--transition);
            background: #f8fafc;
        }

        textarea:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 4px rgba(67, 97, 238, 0.15);
            background: white;
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: white;
            border: none;
            padding: 0.875rem 2rem;
            border-radius: 50px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
            box-shadow: 0 4px 15px rgba(67, 97, 238, 0.3);
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(67, 97, 238, 0.4);
        }

        .btn:active {
            transform: translateY(0);
        }

        .btn i {
            font-size: 1.1rem;
        }

        /* Results Section */
        .result-card {
            background: #f8f9ff;
            border-radius: var(--border-radius);
            padding: 2rem;
            margin-top: 2rem;
            border-left: 4px solid var(--primary);
            transition: var(--transition);
        }

        .result-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        }

        .result-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #e9ecef;
        }

        .result-header h3 {
            font-size: 1.5rem;
            color: var(--dark);
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .sentiment-badge {
            display: inline-flex;
            align-items: center;
            padding: 0.35rem 1rem;
            border-radius: 50px;
            font-size: 0.875rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .sentiment-positive {
            background: rgba(40, 201, 240, 0.15);
            color: #28c9f0;
        }

        .sentiment-neutral {
            background: rgba(255, 193, 7, 0.15);
            color: #ffc107;
        }

        .sentiment-negative {
            background: rgba(247, 37, 133, 0.15);
            color: #f72585;
        }

        .rating {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin: 1.5rem 0;
        }

        .stars {
            display: flex;
            gap: 0.25rem;
        }

        .star {
            color: #ffd700;
            font-size: 1.5rem;
        }

        .rating-value {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--dark);
        }

        .key-points {
            margin-top: 1.5rem;
        }

        .key-points h4 {
            font-size: 1.1rem;
            color: var(--dark);
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .key-points ul {
            list-style: none;
            padding-left: 0;
        }

        .key-points li {
            padding: 0.75rem 1rem;
            background: white;
            border-radius: 8px;
            margin-bottom: 0.75rem;
            display: flex;
            align-items: flex-start;
            gap: 0.75rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
            transition: var(--transition);
        }

        .key-points li:hover {
            transform: translateX(5px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
        }

        .key-points li::before {
            content: '•';
            color: var(--primary);
            font-size: 1.5rem;
            line-height: 1;
        }

        /* Loading State */
        .loading {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 2rem;
            color: var(--gray);
        }

        .spinner {
            width: 3rem;
            height: 3rem;
            border: 3px solid rgba(67, 97, 238, 0.1);
            border-radius: 50%;
            border-top-color: var(--primary);
            animation: spin 1s ease-in-out infinite;
            margin-bottom: 1rem;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        /* Footer */
        .footer {
            background: var(--dark);
            color: rgba(255, 255, 255, 0.8);
            padding: 3rem 0;
            margin-top: 4rem;
        }

        .footer-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 2rem;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 2rem;
        }

        .footer-section h3 {
            color: white;
            margin-bottom: 1.5rem;
            font-size: 1.25rem;
            position: relative;
            padding-bottom: 0.75rem;
        }

        .footer-section h3::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 50px;
            height: 2px;
            background: var(--primary);
        }

        .footer-section p {
            margin-bottom: 1rem;
            line-height: 1.7;
        }

        .footer-links {
            list-style: none;
        }

        .footer-links li {
            margin-bottom: 0.75rem;
        }

        .footer-links a {
            color: rgba(255, 255, 255, 0.7);
            text-decoration: none;
            transition: var(--transition);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .footer-links a:hover {
            color: white;
            transform: translateX(5px);
        }

        .footer-links i {
            font-size: 0.8rem;
            color: var(--primary);
        }

        .social-links {
            display: flex;
            gap: 1rem;
            margin-top: 1.5rem;
        }

        .social-link {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.1);
            color: white;
            transition: var(--transition);
        }

        .social-link:hover {
            background: var(--primary);
            transform: translateY(-3px);
        }

        .footer-bottom {
            text-align: center;
            padding-top: 2rem;
            margin-top: 2rem;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            font-size: 0.875rem;
            color: rgba(255, 255, 255, 0.6);
        }

        /* Responsive Design */
        @media (max-width: 1024px) {
            .main-container {
                grid-template-columns: 1fr;
                padding: 0 1.5rem;
            }

            .sidebar {
                position: static;
                margin-bottom: 2rem;
            }

            .content {
                padding: 2rem;
            }
        }

        @media (max-width: 768px) {
            .header-content {
                flex-direction: column;
                gap: 1rem;
                text-align: center;
            }

            .nav-links {
                margin-top: 1rem;
                flex-wrap: wrap;
                justify-content: center;
            }

            .content-header h1 {
                font-size: 1.875rem;
            }

            .content {
                padding: 1.5rem;
            }
        }

        @media (max-width: 480px) {
            .logo {
                font-size: 1.5rem;
            }

            .content-header h1 {
                font-size: 1.625rem;
            }

            .result-header {
                flex-direction: column;
                align-items: flex-start;
                gap: 1rem;
            }

            .sentiment-badge {
                align-self: flex-start;
            }
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb {
            background: var(--primary);
            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: var(--secondary);
        }
    </style>
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="header-content">
            <a href="#" class="logo">
                <i class="fas fa-chart-line"></i>
                <span>Product Review Analyzer</span>
            </a>
            <nav class="nav-links">
                <a href="#"><i class="fas fa-home"></i> Home</a>
                <a href="#"><i class="fas fa-chart-pie"></i> Analytics</a>
                <a href="#"><i class="fas fa-info-circle"></i> About</a>
                <a href="#"><i class="fas fa-envelope"></i> Contact</a>
            </nav>
        </div>
    </header>

    <!-- Main Content -->
    <main class="main-container">
        <!-- Sidebar -->
        <aside class="sidebar">
            <div class="sidebar-header">
                <h2><i class="fas fa-tachometer-alt"></i> Analysis Metrics</h2>
            </div>

            <div class="metric-card">
                <h3><i class="fas fa-bolt"></i> Processing Speed</h3>
                <div class="metric-value">0.8s</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 90%"></div>
                </div>
                <small>Average response time</small>
            </div>

            <div class="metric-card">
                <h3><i class="fas fa-check-circle"></i> Accuracy</h3>
                <div class="metric-value">89.5%</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 89.5%"></div>
                </div>
                <small>Based on test data</small>
            </div>

            <div class="metric-card">
                <h3><i class="fas fa-chart-line"></i> Daily Analysis</h3>
                <div class="metric-value">1,248</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 75%"></div>
                </div>
                <small>Reviews analyzed today</small>
            </div>

            <div class="metric-card">
                <h3><i class="fas fa-star"></i> Avg. Rating</h3>
                <div class="metric-value">4.2/5</div>
                <div class="stars">
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star"></i>
                    <i class="fas fa-star-half-alt"></i>
                </div>
                <small>Across all reviews</small>
            </div>
        </aside>

        <!-- Main Content Area -->
        <div class="content">
            <div class="content-header">
                <h1>Product Review Analysis</h1>
                <p>Paste your product review below to analyze sentiment, extract key points, and get an overall rating.</p>
            </div>

            <div class="input-group">
                <label for="text">Enter your product review:</label>
                <textarea id="text" placeholder="Paste your product review here..."></textarea>
                <button onclick="analyze()" class="btn">
                    <i class="fas fa-search"></i> Analyze Review
                </button>
            </div>

            <div id="result" class="result-card" style="display: none;">
                <div class="result-header">
                    <h3><i class="fas fa-chart-pie"></i> Analysis Results</h3>
                    <span id="sentimentBadge" class="sentiment-badge">Positive</span>
                </div>

                <div class="rating">
                    <div class="stars" id="ratingStars">
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="far fa-star"></i>
                        <i class="far fa-star"></i>
                    </div>
                    <span class="rating-value" id="ratingValue">3.0/5</span>
                </div>

                <div class="key-points">
                    <h4><i class="fas fa-key"></i> Key Points</h4>
                    <ul id="keyPointsList">
                        <!-- Key points will be added here by JavaScript -->
                    </ul>
                </div>
            </div>

            <div id="loading" class="loading" style="display: none;">
                <div class="spinner"></div>
                <p>Analyzing your review...</p>
            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="footer">
        <div class="footer-content">
            <div class="footer-section">
                <h3>About Us</h3>
                <p>Product Review Analyzer helps businesses understand customer feedback through advanced sentiment analysis and natural language processing.</p>
                <div class="social-links">
                    <a href="#" class="social-link"><i class="fab fa-twitter"></i></a>
                    <a href="#" class="social-link"><i class="fab fa-facebook-f"></i></a>
                    <a href="#" class="social-link"><i class="fab fa-linkedin-in"></i></a>
                    <a href="#" class="social-link"><i class="fab fa-github"></i></a>
                </div>
            </div>

            <div class="footer-section">
                <h3>Quick Links</h3>
                <ul class="footer-links">
                    <li><a href="#"><i class="fas fa-chevron-right"></i> Home</a></li>
                    <li><a href="#"><i class="fas fa-chevron-right"></i> Features</a></li>
                    <li><a href="#"><i class="fas fa-chevron-right"></i> Pricing</a></li>
                    <li><a href="#"><i class="fas fa-chevron-right"></i> API</a></li>
                    <li><a href="#"><i class="fas fa-chevron-right"></i> Documentation</a></li>
                </ul>
            </div>

            <div class="footer-section">
                <h3>Contact Info</h3>
                <ul class="footer-links">
                    <li><i class="fas fa-map-marker-alt"></i> 123 Business St, City, Country</li>
                    <li><i class="fas fa-phone"></i> +1 (555) 123-4567</li>
                    <li><i class="fas fa-envelope"></i> info@productanalyzer.com</li>
                    <li><i class="fas fa-clock"></i> Mon - Fri: 9:00 - 18:00</li>
                </ul>
            </div>
        </div>

        <div class="footer-bottom">
            <p>&copy; <span id="currentYear"></span> Product Review Analyzer. All rights reserved.</p>
        </div>
    </footer>

    <script>
        // Set current year in footer
        document.getElementById('currentYear').textContent = new Date().getFullYear();

        // Show welcome message on first visit
        if (!localStorage.getItem('welcomeShown')) {
            setTimeout(() => {
                alert('Welcome to Product Review Analyzer! Get instant insights from customer reviews.');
                localStorage.setItem('welcomeShown', 'true');
            }, 1000);
        }

        function analyze() {
            const text = document.getElementById('text').value.trim();
            const resultDiv = document.getElementById('result');
            const loadingDiv = document.getElementById('loading');
            const analysisDiv = document.getElementById('analysis');
            
            if (!text) {
                showResult('error', 'Please enter a review to analyze.');
                return;
            }
            
            // Show loading state
            resultDiv.style.display = 'none';
            loadingDiv.style.display = 'flex';
            
            fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({text: text})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showResult('error', data.error);
                } else {
                    displayResults(data);
                }
            })
            .catch(error => {
                showResult('error', 'An error occurred while analyzing the review. Please try again.');
                console.error('Error:', error);
            })
            .finally(() => {
                loadingDiv.style.display = 'none';
            });
        }

        function displayResults(data) {
            const resultDiv = document.getElementById('result');
            const sentimentBadge = document.getElementById('sentimentBadge');
            const ratingStars = document.getElementById('ratingStars');
            const ratingValue = document.getElementById('ratingValue');
            const keyPointsList = document.getElementById('keyPointsList');
            
            // Update sentiment badge
            sentimentBadge.className = 'sentiment-badge sentiment-' + data.sentiment;
            sentimentBadge.textContent = data.sentiment.toUpperCase();
            
            // Update rating
            const rating = data.rating || 3;
            ratingValue.textContent = `${rating}/5`;
            
            // Update stars
            const stars = ratingStars.querySelectorAll('i');
            stars.forEach((star, index) => {
                if (index < Math.floor(rating)) {
                    star.className = 'fas fa-star';
                } else if (index < Math.ceil(rating)) {
                    star.className = 'fas fa-star-half-alt';
                } else {
                    star.className = 'far fa-star';
                }
            });
            
            // Update key points
            keyPointsList.innerHTML = '';
            const sentences = data.summary.split('. ').filter(Boolean);
            sentences.forEach(sentence => {
                if (sentence.trim()) {
                    const li = document.createElement('li');
                    li.textContent = sentence + (sentence.endsWith('.') ? '' : '.');
                    keyPointsList.appendChild(li);
                }
            });
            
            // Show results
            resultDiv.style.display = 'block';
            resultDiv.scrollIntoView({ behavior: 'smooth' });
        }

        function showResult(type, message) {
            const resultDiv = document.getElementById('result');
            const analysisDiv = document.getElementById('analysis');
            
            analysisDiv.innerHTML = `
                <div class="alert alert-${type}">
                    <i class="fas fa-${type === 'error' ? 'exclamation-triangle' : 'info-circle'}"></i>
                    ${message}
                </div>
            `;
            
            resultDiv.style.display = 'block';
            resultDiv.scrollIntoView({ behavior: 'smooth' });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Custom word scores
        custom_sentiment = {
            'nice': 0.5,  # Reduce positive impact
            'but': -0.3,  # Negation indicator
            'not': -0.5,
            "don't": -0.5,
            "doesn't": -0.5,
            'except': -0.5,
            'no': -0.5,
            'never': -1.0,
            'terrible': -1.5,  # Strong negative
            'awful': -1.5,
            'excellent': 1.5,  # Strong positive
            'perfect': 1.5
        }
        
        # Create TextBlob object
        blob = TextBlob(text.lower())
        
        # Calculate base sentiment
        sentiment_score = blob.sentiment.polarity
        
        # Check for negation patterns
        negation_indicators = ['not', "don't", "doesn't", 'no', 'never']
        has_negation = any(word in text.lower() for word in negation_indicators)
        
        # Check for contrast words
        contrast_words = ['but', 'however', 'although', 'except']
        has_contrast = any(word in text.lower() for word in contrast_words)
        
        # Adjust sentiment based on custom rules
        for word, score in custom_sentiment.items():
            if word in text.lower():
                sentiment_score += score * text.lower().count(word)
        
        # If there's a negation or contrast, be more conservative with positive scores
        if has_negation or has_contrast:
            sentiment_score = max(-1, min(1, sentiment_score * 0.7))  # Reduce confidence
        
        # Convert sentiment score to rating (1-5)
        rating = min(5, max(1, round((sentiment_score + 1) * 2.5)))
        
        # Simple extractive summary (first 3 sentences)
        sentences = sent_tokenize(text)
        summary = ' '.join(sentences[:3])
        
        # Determine sentiment label with adjusted thresholds
        if sentiment_score > 0.3:  # Increased threshold for positive
            sentiment = 'positive'
        elif sentiment_score < -0.1:  # More sensitive to negative
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        # Special case: if text contains both positive and negative words, consider it neutral
        positive_words = ['good', 'great', 'nice', 'excellent', 'perfect', 'love', 'like']
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'dislike']
        has_positive = any(word in text.lower() for word in positive_words)
        has_negative = any(word in text.lower() for word in negative_words)
        
        if has_positive and has_negative:
            sentiment = 'neutral'
            rating = 3  # Middle rating for mixed sentiment
        
        return jsonify({
            'sentiment': sentiment,
            'rating': rating,
            'summary': summary,
            'status': 'success',
            'confidence': abs(sentiment_score)  # Add confidence score
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def open_browser():
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    # Open browser after 1 second
    threading.Timer(1, open_browser).start()
    # Run the app
    app.run(debug=True)