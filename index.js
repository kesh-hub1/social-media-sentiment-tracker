 class SentimentTracker {
            constructor() {
                this.isRunning = false;
                this.posts = [];
                this.sentimentHistory = [];
                this.stats = {
                    total: 0,
                    positive: 0,
                    negative: 0,
                    neutral: 0
                };
                
                this.positiveWords = ['love', 'great', 'amazing', 'awesome', 'fantastic', 'excellent', 'wonderful', 'good', 'happy', 'excited', 'beautiful', 'perfect', 'brilliant'];
                this.negativeWords = ['hate', 'terrible', 'awful', 'bad', 'horrible', 'worst', 'angry', 'frustrated', 'disappointed', 'sad', 'boring', 'stupid', 'annoying'];
                
                this.samplePosts = [
                    "I love this new product! Amazing quality and fast delivery!",
                    "This is terrible. Worst customer service experience ever.",
                    "Just had lunch at the new restaurant downtown. Pretty good!",
                    "The weather is absolutely beautiful today! Perfect for a walk in the park.",
                    "Frustrated with this app. It keeps crashing and losing my work.",
                    "So excited about the weekend plans! Going to be amazing!",
                    "The new movie was fantastic! Highly recommend to everyone.",
                    "Traffic is absolutely awful today. Running super late again.",
                    "Beautiful sunset tonight. Nature never fails to amaze me.",
                    "Can't believe how expensive everything is getting these days.",
                    "This coffee shop has the most wonderful atmosphere!",
                    "Disappointed with the quality. Expected much better for the price.",
                    "Having an amazing time at the concert! The band is incredible!",
                    "The new update is great! Much faster and smoother now.",
                    "Terrible weather ruining all my outdoor plans this weekend."
                ];
                
                this.platforms = ['Twitter', 'Facebook', 'Instagram', 'Reddit', 'TikTok'];
                
                this.initializeElements();
                this.setupChart();
                this.setupEventListeners();
            }
            
            initializeElements() {
                this.startBtn = document.getElementById('startBtn');
                this.stopBtn = document.getElementById('stopBtn');
                this.statusIndicator = document.getElementById('statusIndicator');
                this.statusText = document.getElementById('statusText');
                this.postsFeed = document.getElementById('postsFeed');
                this.totalPostsEl = document.getElementById('totalPosts');
                this.positiveCountEl = document.getElementById('positiveCount');
                this.negativeCountEl = document.getElementById('negativeCount');
                this.neutralCountEl = document.getElementById('neutralCount');
                this.trendIndicator = document.getElementById('trendIndicator');
            }
            
            setupChart() {
                const ctx = document.getElementById('sentimentChart').getContext('2d');
                this.chart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Sentiment Score',
                            data: [],
                            borderColor: 'rgb(75, 192, 192)',
                            backgroundColor: 'rgba(75, 192, 192, 0.2)',
                            borderWidth: 3,
                            fill: true,
                            tension: 0.4
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            y: {
                                beginAtZero: true,
                                min: -1,
                                max: 1,
                                grid: {
                                    color: 'rgba(0,0,0,0.1)'
                                }
                            },
                            x: {
                                grid: {
                                    color: 'rgba(0,0,0,0.1)'
                                }
                            }
                        },
                        plugins: {
                            legend: {
                                display: true,
                                position: 'top'
                            }
                        },
                        elements: {
                            point: {
                                radius: 4,
                                hoverRadius: 8
                            }
                        }
                    }
                });
            }
            
            setupEventListeners() {
                this.startBtn.addEventListener('click', () => this.startTracking());
                this.stopBtn.addEventListener('click', () => this.stopTracking());
            }
            
            startTracking() {
                this.isRunning = true;
                this.startBtn.disabled = true;
                this.stopBtn.disabled = false;
                this.statusIndicator.className = 'status-indicator status-running';
                this.statusText.textContent = 'Running';
                
                // Clear the loading message
                this.postsFeed.innerHTML = '';
                
                // Start generating posts
                this.generatePost();
            }
            
            stopTracking() {
                this.isRunning = false;
                this.startBtn.disabled = false;
                this.stopBtn.disabled = true;
                this.statusIndicator.className = 'status-indicator status-stopped';
                this.statusText.textContent = 'Stopped';
            }
            
            generatePost() {
                if (!this.isRunning) return;
                
                const post = {
                    id: `post_${Date.now()}`,
                    content: this.samplePosts[Math.floor(Math.random() * this.samplePosts.length)],
                    platform: this.platforms[Math.floor(Math.random() * this.platforms.length)],
                    user: `user_${Math.floor(Math.random() * 900) + 100}`,
                    timestamp: new Date()
                };
                
                // Analyze sentiment
                const sentiment = this.analyzeSentiment(post.content);
                post.sentiment = sentiment;
                
                // Add to posts array
                this.posts.unshift(post);
                if (this.posts.length > 50) this.posts.pop(); // Keep only last 50 posts
                
                // Update statistics
                this.updateStats(sentiment);
                
                // Update UI
                this.displayPost(post);
                this.updateStatsDisplay();
                this.updateChart();
                this.updateTrend();
                
                // Schedule next post
                const delay = Math.random() * 3000 + 1000; // 1-4 seconds
                setTimeout(() => this.generatePost(), delay);
            }
            
            analyzeSentiment(text) {
                const words = text.toLowerCase().split(/\W+/);
                let positiveScore = 0;
                let negativeScore = 0;
                
                words.forEach(word => {
                    if (this.positiveWords.includes(word)) positiveScore++;
                    if (this.negativeWords.includes(word)) negativeScore++;
                });
                
                const score = (positiveScore - negativeScore) / words.length;
                let label;
                
                if (score > 0.05) {
                    label = 'positive';
                } else if (score < -0.05) {
                    label = 'negative';
                } else {
                    label = 'neutral';
                }
                
                return { score, label };
            }
            
            displayPost(post) {
                const postElement = document.createElement('div');
                postElement.className = `post ${post.sentiment.label}`;
                
                const timeStr = post.timestamp.toLocaleTimeString();
                
                postElement.innerHTML = `
                    <div class="post-header">
                        <span><strong>${post.platform}</strong> • ${post.user}</span>
                        <span>${timeStr}</span>
                    </div>
                    <div class="post-content">${post.content}</div>
                    <div class="post-sentiment">
                        <span class="sentiment-badge ${post.sentiment.label}">
                            ${post.sentiment.label.toUpperCase()}
                        </span>
                        <span>Score: ${post.sentiment.score.toFixed(3)}</span>
                    </div>
                `;
                
                this.postsFeed.insertBefore(postElement, this.postsFeed.firstChild);
                
                // Remove old posts to prevent overflow
                while (this.postsFeed.children.length > 20) {
                    this.postsFeed.removeChild(this.postsFeed.lastChild);
                }
            }
            
            updateStats(sentiment) {
                this.stats.total++;
                this.stats[sentiment.label]++;
                this.sentimentHistory.push(sentiment.score);
                
                // Keep only last 50 sentiment scores for trend analysis
                if (this.sentimentHistory.length > 50) {
                    this.sentimentHistory.shift();
                }
            }
            
            updateStatsDisplay() {
                this.totalPostsEl.textContent = this.stats.total;
                this.positiveCountEl.textContent = this.stats.positive;
                this.negativeCountEl.textContent = this.stats.negative;
                this.neutralCountEl.textContent = this.stats.neutral;
            }
            
            updateChart() {
                if (this.sentimentHistory.length === 0) return;
                
                const labels = this.sentimentHistory.map((_, index) => index + 1);
                
                this.chart.data.labels = labels;
                this.chart.data.datasets[0].data = this.sentimentHistory;
                
                // Update chart colors based on recent sentiment
                const recentAvg = this.sentimentHistory.slice(-5).reduce((a, b) => a + b, 0) / 5;
                let color;
                
                if (recentAvg > 0.1) {
                    color = 'rgb(40, 167, 69)'; // Green
                } else if (recentAvg < -0.1) {
                    color = 'rgb(220, 53, 69)'; // Red
                } else {
                    color = 'rgb(108, 117, 125)'; // Gray
                }
                
                this.chart.data.datasets[0].borderColor = color;
                this.chart.data.datasets[0].backgroundColor = color + '33'; // Add transparency
                
                this.chart.update('none'); // Update without animation for smooth real-time feel
            }
            
            updateTrend() {
                if (this.sentimentHistory.length < 10) {
                    this.trendIndicator.innerHTML = `
                        <span class="emoji">⏳</span>
                        <span>Trend: Collecting data...</span>
                    `;
                    return;
                }
                
                const recent = this.sentimentHistory.slice(-5);
                const earlier = this.sentimentHistory.slice(-10, -5);
                
                const recentAvg = recent.reduce((a, b) => a + b, 0) / recent.length;
                const earlierAvg = earlier.reduce((a, b) => a + b, 0) / earlier.length;
                
                const trend = recentAvg - earlierAvg;
                
                let emoji, text, bgColor;
                
                if (trend > 0.05) {
                    emoji = '📈';
                    text = 'Improving';
                    bgColor = '#d4edda';
                } else if (trend < -0.05) {
                    emoji = '📉';
                    text = 'Declining';
                    bgColor = '#f8d7da';
                } else {
                    emoji = '➡️';
                    text = 'Stable';
                    bgColor = '#e2e3e5';
                }
                
                this.trendIndicator.style.backgroundColor = bgColor;
                this.trendIndicator.innerHTML = `
                    <span class="emoji">${emoji}</span>
                    <span>Trend: ${text} (${trend > 0 ? '+' : ''}${trend.toFixed(3)})</span>
                `;
            }
        }
        
        // Initialize the application
        document.addEventListener('DOMContentLoaded', () => {
            new SentimentTracker();
        });