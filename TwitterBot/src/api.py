import os
import tweepy
from dotenv import load_dotenv

load_dotenv()

def make_client() -> tweepy.Client:
    return tweepy.Client(
        consumer_key=os.getenv("X_CONSUMER_KEY"),
        consumer_secret=os.getenv("X_CONSUMER_SECRET"),
        access_token=os.getenv("X_ACCESS_TOKEN"),
        access_token_secret=os.getenv("X_ACCESS_TOKEN_SECRET"),
        wait_on_rate_limit=True,
    )

def post_reply(client: tweepy.Client, text: str, in_reply_to_tweet_id: str):
    return client.create_tweet(text=text, in_reply_to_tweet_id=in_reply_to_tweet_id)

def fetch_mentions_since(client: tweepy.Client, user_id: str, since_id: str | None, limit: int = 25):
    return client.get_users_mentions(
        id=user_id,
        since_id=since_id,
        max_results=min(limit, 100),
        tweet_fields=["author_id", "created_at", "conversation_id"],
    )

def get_me(client: tweepy.Client):
    return client.get_me()
