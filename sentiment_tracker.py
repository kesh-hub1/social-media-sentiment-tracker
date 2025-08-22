#!/usr/bin/env python3
"""
Real-time Social Media Sentiment Tracker
Simulates social media data and performs real-time sentiment analysis
"""

import threading
import time
import random
import json
from datetime import datetime
from collections import deque
from dataclasses import dataclass
from typing import List, Dict
import queue
import tkinter as tk
from tkinter import ttk, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

# Simple sentiment analysis (you can replace with TextBlob or VADER)
POSITIVE_WORDS = ['love', 'great', 'amazing', 'awesome', 'fantastic', 'excellent', 'wonderful', 'good', 'happy', 'excited']
NEGATIVE_WORDS = ['hate', 'terrible', 'awful', 'bad', 'horrible', 'worst', 'angry', 'frustrated', 'disappointed', 'sad']

@dataclass
class SocialPost:
    """Represents a social media post"""
    id: str
    content: str
    timestamp: datetime
    platform: str
    user: str
    sentiment_score: float = 0.0
    sentiment_label: str = "neutral"

class SentimentAnalyzer:
    """Simple rule-based sentiment analyzer"""
    
    def analyze(self, text: str) -> tuple:
        """
        Analyze sentiment of text
        Returns (score, label) where score is -1 to 1, label is pos/neg/neutral
        """
        text = text.lower()
        words = text.split()
        
        positive_count = sum(1 for word in words if word in POSITIVE_WORDS)
        negative_count = sum(1 for word in words if word in NEGATIVE_WORDS)
        
        # Calculate score
        total_words = len(words)
        if total_words == 0:
            return 0.0, "neutral"
            
        score = (positive_count - negative_count) / total_words
        
        # Determine label
        if score > 0.1:
            label = "positive"
        elif score < -0.1:
            label = "negative"
        else:
            label = "neutral"
            
        return score, label

class SocialMediaSimulator:
    """Simulates real-time social media data"""
    
    def __init__(self):
        self.platforms = ["Twitter", "Facebook", "Instagram", "Reddit"]
        self.sample_posts = [
            "I love this new product! Amazing quality!",
            "This is terrible. Worst experience ever.",
            "Just had lunch at the new restaurant downtown.",
            "The weather is great today! Perfect for a walk.",
            "Frustrated with the customer service. Very disappointing.",
            "Excited about the weekend plans!",
            "The new movie was fantastic! Highly recommend.",
            "Traffic is awful today. Running late again.",
            "Beautiful sunset tonight. Nature is wonderful.",
            "Can't believe how expensive everything is getting."
        ]
        
    def generate_post(self) -> SocialPost:
        """Generate a random social media post"""
        post_id = f"post_{random.randint(1000, 9999)}"
        content = random.choice(self.sample_posts)
        platform = random.choice(self.platforms)
        user = f"user_{random.randint(100, 999)}"
        timestamp = datetime.now()
        
        return SocialPost(
            id=post_id,
            content=content,
            timestamp=timestamp,
            platform=platform,
            user=user
        )

class RealTimeSentimentTracker:
    """Main application class for real-time sentiment tracking"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.simulator = SocialMediaSimulator()
        self.data_queue = queue.Queue()
        self.processed_posts = deque(maxlen=100)  # Keep last 100 posts
        self.sentiment_history = deque(maxlen=50)  # For plotting
        self.running = False
        
        # Statistics
        self.stats = {
            'total_posts': 0,
            'positive': 0,
            'negative': 0,
            'neutral': 0
        }
        
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the GUI interface"""
        self.root = tk.Tk()
        self.root.title("Real-time Social Media Sentiment Tracker")
        self.root.geometry("1200x800")
        
        # Create main frames
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Control buttons
        self.start_btn = ttk.Button(control_frame, text="Start Tracking", command=self.start_tracking)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop Tracking", command=self.stop_tracking, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = ttk.Label(control_frame, text="Status: Stopped")
        self.status_label.pack(side=tk.LEFT, padx=20)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Posts tab
        posts_frame = ttk.Frame(notebook)
        notebook.add(posts_frame, text="Live Posts")
        
        # Posts display
        self.posts_text = scrolledtext.ScrolledText(posts_frame, height=15)
        self.posts_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Statistics tab
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="Statistics")
        
        # Statistics display
        self.stats_text = tk.Text(stats_frame, height=10)
        self.stats_text.pack(fill=tk.X, padx=5, pady=5)
        
        # Chart tab
        chart_frame = ttk.Frame(notebook)
        notebook.add(chart_frame, text="Sentiment Chart")
        
        # Setup matplotlib chart
        self.fig, self.ax = plt.subplots(figsize=(10, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def start_tracking(self):
        """Start the real-time tracking"""
        if not self.running:
            self.running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Status: Running")
            
            # Start data generation thread
            self.data_thread = threading.Thread(target=self.data_generator, daemon=True)
            self.data_thread.start()
            
            # Start data processing thread
            self.processor_thread = threading.Thread(target=self.data_processor, daemon=True)
            self.processor_thread.start()
            
            # Start GUI update timer
            self.update_gui()
            
    def stop_tracking(self):
        """Stop the real-time tracking"""
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Status: Stopped")
        
    def data_generator(self):
        """Generate simulated social media data"""
        while self.running:
            post = self.simulator.generate_post()
            self.data_queue.put(post)
            time.sleep(random.uniform(1, 3))  # Random delay between posts
            
    def data_processor(self):
        """Process incoming social media data"""
        while self.running:
            try:
                post = self.data_queue.get(timeout=1)
                
                # Analyze sentiment
                score, label = self.sentiment_analyzer.analyze(post.content)
                post.sentiment_score = score
                post.sentiment_label = label
                
                # Update statistics
                self.stats['total_posts'] += 1
                self.stats[label] += 1
                
                # Store processed post
                self.processed_posts.append(post)
                self.sentiment_history.append(score)
                
                self.data_queue.task_done()
                
            except queue.Empty:
                continue
                
    def update_gui(self):
        """Update GUI with latest data"""
        if self.running:
            # Update posts display
            if self.processed_posts:
                latest_post = self.processed_posts[-1]
                timestamp_str = latest_post.timestamp.strftime("%H:%M:%S")
                sentiment_color = {
                    'positive': 'green',
                    'negative': 'red',
                    'neutral': 'blue'
                }[latest_post.sentiment_label]
                
                post_text = f"[{timestamp_str}] {latest_post.platform} | {latest_post.user}\n"
                post_text += f"Content: {latest_post.content}\n"
                post_text += f"Sentiment: {latest_post.sentiment_label.upper()} (score: {latest_post.sentiment_score:.2f})\n"
                post_text += "-" * 80 + "\n"
                
                self.posts_text.insert(tk.END, post_text)
                self.posts_text.see(tk.END)
                
                # Limit text widget size
                if len(self.posts_text.get(1.0, tk.END).split('\n')) > 100:
                    self.posts_text.delete(1.0, "10.0")
            
            # Update statistics
            total = self.stats['total_posts']
            if total > 0:
                pos_pct = (self.stats['positive'] / total) * 100
                neg_pct = (self.stats['negative'] / total) * 100
                neu_pct = (self.stats['neutral'] / total) * 100
                
                stats_text = f"""REAL-TIME SENTIMENT STATISTICS
=====================================
Total Posts Processed: {total}

Sentiment Distribution:
• Positive: {self.stats['positive']} ({pos_pct:.1f}%)
• Negative: {self.stats['negative']} ({neg_pct:.1f}%)
• Neutral: {self.stats['neutral']} ({neu_pct:.1f}%)

Average Sentiment Score: {np.mean(list(self.sentiment_history)):.3f}
Recent Trend: {self.get_trend()}
"""
                
                self.stats_text.delete(1.0, tk.END)
                self.stats_text.insert(1.0, stats_text)
            
            # Update chart
            self.update_chart()
            
            # Schedule next update
            self.root.after(2000, self.update_gui)  # Update every 2 seconds
            
    def update_chart(self):
        """Update the sentiment chart"""
        if len(self.sentiment_history) > 1:
            self.ax.clear()
            
            # Plot sentiment over time
            x = list(range(len(self.sentiment_history)))
            y = list(self.sentiment_history)
            
            self.ax.plot(x, y, 'b-', linewidth=2, label='Sentiment Score')
            self.ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
            self.ax.axhline(y=0.1, color='green', linestyle=':', alpha=0.7, label='Positive Threshold')
            self.ax.axhline(y=-0.1, color='red', linestyle=':', alpha=0.7, label='Negative Threshold')
            
            self.ax.set_xlabel('Time (posts)')
            self.ax.set_ylabel('Sentiment Score')
            self.ax.set_title('Real-time Sentiment Analysis')
            self.ax.legend()
            self.ax.grid(True, alpha=0.3)
            
            # Color background based on recent sentiment
            recent_avg = np.mean(y[-5:]) if len(y) >= 5 else np.mean(y)
            if recent_avg > 0.05:
                self.ax.set_facecolor('#e8f5e8')  # Light green
            elif recent_avg < -0.05:
                self.ax.set_facecolor('#fde8e8')  # Light red
            else:
                self.ax.set_facecolor('#f8f8f8')  # Light gray
            
            self.canvas.draw()
            
    def get_trend(self):
        """Calculate recent sentiment trend"""
        if len(self.sentiment_history) < 5:
            return "Insufficient data"
            
        recent = list(self.sentiment_history)[-5:]
        trend = np.mean(recent[-3:]) - np.mean(recent[:2])
        
        if trend > 0.05:
            return "📈 Improving"
        elif trend < -0.05:
            return "📉 Declining"
        else:
            return "➡️ Stable"
            
    def run(self):
        """Start the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
        
    def on_closing(self):
        """Handle application closing"""
        self.running = False
        self.root.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("Starting Social Media Sentiment Tracker...")
    print("This demo simulates real-time social media posts and analyzes sentiment.")
    print("Click 'Start Tracking' to begin monitoring!")
    
    app = RealTimeSentimentTracker()
    app.run()
