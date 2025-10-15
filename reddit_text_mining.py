import os
import pandas as pd
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.sentiment import SentimentIntensityAnalyzer
from collections import Counter
import nltk

# Download NLTK dependencies (only first time)
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')
nltk.download('vader_lexicon')

# Define data path
DATA_PATH = "data/reddit_posts.csv"  # Adjust if you keep it elsewhere

# Check file existence
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"❌ Could not find {DATA_PATH}. Run reddit_scraper.py first!")

# Load Reddit data
df = pd.read_csv(DATA_PATH)

# Combine post titles and top comments
text_data = " ".join(df["title"].astype(str) + " " + df["top_comments"].astype(str))

# Tokenize and clean
tokens = word_tokenize(text_data.lower())
words = [word for word in tokens if word.isalpha() and word not in stopwords.words("english")]

# Count top keywords
word_freq = Counter(words)
top_keywords = word_freq.most_common(30)

print("\n🔑 Top keywords mentioned in r/CampingGear:\n")
for word, freq in top_keywords:
    print(f"{word}: {freq}")

# Sentiment analysis
sia = SentimentIntensityAnalyzer()
df["sentiment_score"] = df["title"].apply(lambda x: sia.polarity_scores(str(x))["compound"])
avg_sentiment = df["sentiment_score"].mean()

print(f"\n🧭 Average sentiment across posts: {avg_sentiment:.2f}")
if avg_sentiment > 0.05:
    print("🙂 Overall sentiment: Positive")
elif avg_sentiment < -0.05:
    print("☹️ Overall sentiment: Negative")
else:
    print("😐 Overall sentiment: Neutral")

# Save keyword results
os.makedirs("data", exist_ok=True)
output_path = "data/reddit_keywords.csv"
pd.DataFrame(top_keywords, columns=["keyword", "count"]).to_csv(output_path, index=False)
print(f"\n💾 Saved keyword frequencies to {output_path}")
