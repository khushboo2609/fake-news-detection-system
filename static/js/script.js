// =====================================================
//    FAKE NEWS DETECTION - JAVASCRIPT FUNCTIONALITY
// =====================================================

document.addEventListener('DOMContentLoaded', function() {
    // === NAVIGATION FUNCTIONALITY === 
    const navToggle = document.getElementById('nav-toggle');
    const navMenu = document.getElementById('nav-menu');
    const navLinks = document.querySelectorAll('.nav-link');
    
    // Mobile menu toggle
    if (navToggle) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            navToggle.classList.toggle('active');
        });
    }
    
    // Close mobile menu when clicking on a link
    navLinks.forEach(link => {
        link.addEventListener('click', function() {
            navMenu.classList.remove('active');
            navToggle.classList.remove('active');
        });
    });
    
    // === SMOOTH SCROLLING ===
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                targetSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // === ACTIVE NAVIGATION HIGHLIGHTING ===
    window.addEventListener('scroll', function() {
        let current = '';
        const sections = document.querySelectorAll('section[id]');
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop - 100;
            const sectionHeight = section.clientHeight;
            
            if (scrollY >= sectionTop && scrollY < sectionTop + sectionHeight) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}`) {
                link.classList.add('active');
            }
        });
    });
    
    // === NEWS CHECKER FUNCTIONALITY ===
    const newsText = document.getElementById('news-text');
    const charCount = document.getElementById('char-count');
    const checkBtn = document.getElementById('check-btn');
    const resultSection = document.getElementById('result-section');
    const resultContent = document.getElementById('result-content');
    const loading = document.getElementById('loading');
    
    // Character counter
    if (newsText && charCount) {
        newsText.addEventListener('input', function() {
            const count = this.value.length;
            charCount.textContent = count;
            
            // Enable/disable check button based on content
            if (checkBtn) {
                checkBtn.disabled = count < 10;
            }
        });
    }
    
    // Check news functionality
    if (checkBtn) {
        checkBtn.addEventListener('click', async function() {
            const text = newsText.value.trim();
            
            if (text.length < 10) {
                showError('Please enter at least 10 characters of news text.');
                return;
            }
            
            // Show loading
            showLoading(true);
            checkBtn.disabled = true;
            checkBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
            
            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text: text })
                });
                
                if (!response.ok) {
                    throw new Error(`Server error: ${response.status} ${response.statusText}`);
                }
                
                const result = await response.json();
                
                if (result.success && !result.error) {
                    displayResult(result);
                } else {
                    // Show specific error from server
                    showError(result.error || 'An error occurred during analysis.');
                }
                
            } catch (error) {
                console.error('Error:', error);
                
                // Distinguish between network errors and other errors
                if (error.name === 'TypeError' && error.message.includes('fetch')) {
                    showError('Network error. Please check your connection and try again.');
                } else if (error.message.includes('Server error:')) {
                    showError(`Server error: ${error.message}`);
                } else {
                    showError(`Error: ${error.message || 'An unexpected error occurred.'}`);
                }
            } finally {
                // Hide loading
                showLoading(false);
                checkBtn.disabled = false;
                checkBtn.innerHTML = '<i class="fas fa-search"></i> Analyze News';
            }
        });
    }
    
    // === UTILITY FUNCTIONS ===
    function showLoading(show) {
        if (loading) {
            loading.style.display = show ? 'flex' : 'none';
        }
    }
    
    function showError(message) {
        if (resultContent && resultSection) {
            resultContent.innerHTML = `
                <div class="error-result">
                    <i class="fas fa-exclamation-triangle" style="font-size: 3rem; margin-bottom: 1rem;"></i>
                    <h3>Analysis Error</h3>
                    <p>${message}</p>
                </div>
            `;
            resultSection.style.display = 'block';
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    }
    
    function displayResult(result) {
        if (!resultContent || !resultSection) return;
        
        const isFake = result.prediction === 'FAKE';
        const confidence = Math.round(result.confidence * 100);
        const fakeProb = Math.round(result.probabilities.fake * 100);
        const realProb = Math.round(result.probabilities.real * 100);
        
        const resultHTML = `
            <div class="result-main ${isFake ? 'fake' : 'real'}">
                <div class="result-label">
                    <div class="result-icon ${isFake ? 'fake' : 'real'}">
                        <i class="fas fa-${isFake ? 'times' : 'check'}"></i>
                    </div>
                    <div class="result-text ${isFake ? 'fake' : 'real'}">
                        <h3>${result.prediction} NEWS</h3>
                        <p>Our AI model has classified this content as ${isFake ? 'likely fake' : 'likely authentic'}</p>
                    </div>
                </div>
                <div class="confidence-badge ${isFake ? 'fake' : 'real'}">
                    ${confidence}% Confident
                </div>
            </div>
            
            <div class="probability-bars">
                <h4 style="margin-bottom: 1.5rem; color: var(--text-primary);">
                    <i class="fas fa-chart-bar"></i> Probability Breakdown
                </h4>
                <div class="probability-item">
                    <div class="prob-label fake">FAKE</div>
                    <div class="prob-bar">
                        <div class="prob-fill fake" style="width: ${fakeProb}%"></div>
                    </div>
                    <div class="prob-value">${fakeProb}%</div>
                </div>
                <div class="probability-item">
                    <div class="prob-label real">REAL</div>
                    <div class="prob-bar">
                        <div class="prob-fill real" style="width: ${realProb}%"></div>
                    </div>
                    <div class="prob-value">${realProb}%</div>
                </div>
            </div>
            
            ${result.feedback ? `
            <div class="feedback-section">
                <h4><i class="fas fa-brain"></i> AI Analysis Explanation</h4>
                <div class="feedback-content">
                    ${result.feedback.map(item => `<p class="feedback-item">${item}</p>`).join('')}
                </div>
            </div>
            ` : ''}
            
            <div class="result-details">
                <h4><i class="fas fa-info-circle"></i> Technical Details</h4>
                <p><strong>Model Used:</strong> Random Forest Classifier (99.76% accuracy)</p>
                <p><strong>Processing:</strong> Advanced NLP with TF-IDF vectorization and stemming</p>
                <p><strong>Confidence Level:</strong> ${getConfidenceDescription(confidence)}</p>
                ${result.processed_text ? `<p><strong>Processed Text Preview:</strong> ${result.processed_text}</p>` : ''}
                ${result.note ? `<p><strong>Note:</strong> ${result.note}</p>` : ''}
                <p><strong>Timestamp:</strong> ${new Date().toLocaleString()}</p>
            </div>
            
            <div style="margin-top: 2rem; padding: 1.5rem; background: var(--bg-input); border-radius: 12px; border-left: 4px solid var(--primary);">
                <h4 style="margin-bottom: 1rem; color: var(--primary);">
                    <i class="fas fa-lightbulb"></i> Important Note
                </h4>
                <p style="color: var(--text-secondary); line-height: 1.6;">
                    This analysis is provided by an AI model and should be used as a supporting tool. 
                    Always verify information through multiple reliable sources and use critical thinking 
                    when evaluating news content. The model achieved 99.76% accuracy in testing, but 
                    no automated system is 100% accurate.
                </p>
            </div>
        `;
        
        resultContent.innerHTML = resultHTML;
        resultSection.style.display = 'block';
        
        // Smooth scroll to results
        setTimeout(() => {
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 100);
        
        // Animate progress bars
        setTimeout(() => {
            const progressBars = document.querySelectorAll('.prob-fill');
            progressBars.forEach(bar => {
                bar.style.transition = 'width 1.5s ease';
            });
        }, 200);
    }
    
    function getConfidenceDescription(confidence) {
        if (confidence >= 95) return 'Very High - The model is very confident in this prediction';
        if (confidence >= 85) return 'High - The model is confident in this prediction';
        if (confidence >= 75) return 'Moderate - The model has reasonable confidence';
        if (confidence >= 60) return 'Low - The model has some uncertainty';
        return 'Very Low - The model is uncertain about this prediction';
    }
    
    // === SCROLL ANIMATIONS ===
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-fade-in');
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const animatedElements = document.querySelectorAll('.about-card, .feature-item, .stat-card');
    animatedElements.forEach(el => observer.observe(el));
    
    // === CONTACT FORM ===
    const contactForm = document.querySelector('.contact-form form');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Get form data
            const formData = new FormData(this);
            const name = this.querySelector('input[type="text"]').value;
            const email = this.querySelector('input[type="email"]').value;
            const message = this.querySelector('textarea').value;
            
            // Simple validation
            if (!name || !email || !message) {
                alert('Please fill in all fields.');
                return;
            }
            
            // Simulate form submission
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
            submitBtn.disabled = true;
            
            setTimeout(() => {
                alert('Thank you for your message! We\'ll get back to you soon.');
                this.reset();
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }, 2000);
        });
    }
    
    // === STATISTICS ANIMATION ===
    function animateProgressRings() {
        const progressRings = document.querySelectorAll('.progress-ring-circle');
        progressRings.forEach((ring, index) => {
            const percentages = [99.76, 99.33, 98.71, 94.03];
            const percent = percentages[index] || 0;
            const circumference = 2 * Math.PI * 40;
            const offset = circumference - (percent / 100) * circumference;
            
            ring.style.strokeDasharray = circumference;
            ring.style.strokeDashoffset = offset;
        });
    }
    
    // Animate progress rings when stats section is visible
    const statsSection = document.getElementById('stats');
    if (statsSection) {
        const statsObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateProgressRings();
                    statsObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });
        
        statsObserver.observe(statsSection);
    }
    
    // === NAVBAR BACKGROUND ON SCROLL ===
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.style.background = 'rgba(15, 23, 42, 0.98)';
        } else {
            navbar.style.background = 'rgba(15, 23, 42, 0.95)';
        }
    });
    
    // === HERO STATS COUNTER ANIMATION ===
    function animateCounters() {
        const counters = document.querySelectorAll('.stat-number');
        const values = ['99.76%', '50K+', '4'];
        
        counters.forEach((counter, index) => {
            const target = values[index];
            counter.textContent = target;
        });
    }
    
    // Animate counters when hero is visible
    const heroSection = document.getElementById('home');
    if (heroSection) {
        const heroObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounters();
                    heroObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.3 });
        
        heroObserver.observe(heroSection);
    }
});

// === GLOBAL UTILITIES ===
window.showNotification = function(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 8px;
        color: var(--text-primary);
        box-shadow: 0 10px 30px var(--shadow);
        z-index: 10000;
        transform: translateX(400px);
        transition: transform 0.3s ease;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remove after 5 seconds
    setTimeout(() => {
        notification.style.transform = 'translateX(400px)';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 5000);
};

// Error handling for unhandled promise rejections
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showNotification('An unexpected error occurred. Please try again.', 'error');
    event.preventDefault();
});

// =====================================================
//    URL ANALYSIS + TAB SWITCHING (ADDED FEATURE)
// =====================================================

// Switch between Text and URL input
function switchTab(tab) {
    const textArea = document.getElementById('text-input-area');
    const urlArea  = document.getElementById('url-input-area');
    const tabText  = document.getElementById('tab-text');
    const tabUrl   = document.getElementById('tab-url');

    if (!textArea || !urlArea) return;

    if (tab === 'text') {
        textArea.style.display = 'block';
        urlArea.style.display  = 'none';
        tabText.className = 'btn btn-primary';
        tabUrl.className  = 'btn btn-secondary';
    } else {
        textArea.style.display = 'none';
        urlArea.style.display  = 'block';
        tabText.className = 'btn btn-secondary';
        tabUrl.className  = 'btn btn-primary';
    }
}

// Fetch URL + Analyze
async function fetchAndAnalyzeURL() {
    const urlInput = document.getElementById('news-url');
    const statusEl = document.getElementById('url-status');
    const loading  = document.getElementById('loading');

    if (!urlInput || !statusEl) return;

    const url = urlInput.value.trim();

    if (!url) {
        statusEl.textContent = '⚠️ Please enter a URL.';
        return;
    }

    loading.style.display = 'flex';
    statusEl.textContent = '🔄 Fetching article...';

    try {
        // Step 1: Fetch article text
        const fetchRes = await fetch('/fetch-url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });

        const fetchData = await fetchRes.json();

        if (!fetchData.success) {
            statusEl.textContent = '❌ ' + fetchData.error;
            loading.style.display = 'none';
            return;
        }

        statusEl.textContent = '✅ Article fetched. Analyzing...';

        // Step 2: Send text for prediction
        const predictRes = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: fetchData.text })
        });

        const result = await predictRes.json();

        loading.style.display = 'none';

        // Use NEW function (no conflict)
        displayURLResult(result, fetchData.title, url);

    } catch (err) {
        statusEl.textContent = '❌ Error: ' + err.message;
        loading.style.display = 'none';
    }
}

// Separate display function (avoids conflict)
function displayURLResult(result, title, url) {
    const section = document.getElementById('result-section');
    const content = document.getElementById('result-content');

    if (!section || !content) return;

    section.style.display = 'block';

    const isReal = result.prediction === 'REAL';
    const confidence = (result.confidence * 100).toFixed(1);

    const feedbackHTML = (result.feedback || [])
        .map(f => `<p>${f}</p>`)
        .join('');

    content.innerHTML = `
        <div style="text-align:center; padding:20px;">
            ${url ? `<p style="font-size:12px;color:#888;">Source: <a href="${url}" target="_blank">${url}</a></p>` : ''}
            ${title ? `<h4>${title}</h4>` : ''}
            
            <div style="font-size:48px;">${isReal ? '✅' : '🚨'}</div>
            
            <div style="font-size:28px;font-weight:bold;color:${isReal ? 'green' : 'red'};">
                ${result.prediction}
            </div>
            
            <div>Confidence: <strong>${confidence}%</strong></div>
            
            <div style="margin-top:20px;background:#f9f9f9;padding:16px;border-radius:8px;text-align:left;">
                ${feedbackHTML}
            </div>
        </div>
    `;

    section.scrollIntoView({ behavior: 'smooth' });
}