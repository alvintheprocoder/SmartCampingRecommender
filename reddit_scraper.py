import os
import praw
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
USER_AGENT = os.getenv("REDDIT_USER_AGENT")

# Check credentials
if not CLIENT_ID or not CLIENT_SECRET or not USER_AGENT:
    raise Exception("❌ Missing Reddit credentials. Check your .env file.")

# Initialize Reddit client
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    user_agent=USER_AGENT
)

# Choose subreddit
subreddit_name = "CampingGear"
subreddit = reddit.subreddit(subreddit_name)
print(f"🔍 Fetching top posts from r/{subreddit_name}...")

# Collect data
posts = []
for post in subreddit.hot(limit=20):
    post.comments.replace_more(limit=0)
    top_comments = [comment.body for comment in post.comments[:5]]
    posts.append({
        "title": post.title,
        "score": post.score,
        "url": post.url,
        "num_comments": post.num_comments,
        "top_comments": " | ".join(top_comments)
    })
    print(f"✅ Collected: {post.title} ({post.score} upvotes)")

# Save to CSV
df = pd.DataFrame(posts)
df.to_csv("data/reddit_posts.csv", index=False, encoding='utf-8-sig')
print("\n💾 Saved data to reddit_posts.csv successfully!")
