import os
import time
import random
from datetime import datetime
import tweepy

import api
import state
from handlers import Mention, craft_reply

def _in_quiet_hours(now: datetime) -> bool:
    q_start = int(os.getenv("QUIET_HOURS_START", "23")) % 24
    q_end = int(os.getenv("QUIET_HOURS_END", "7")) % 24
    h = now.hour
    if q_start < q_end:
        return q_start <= h < q_end
    else:
        # quiet wraps past midnight, e.g., 23 → 07
        return h >= q_start or h < q_end

def run_poll_loop():
    client = api.make_client()
    me = api.get_me(client).data
    bot_user_id = me.id
    bot_username = os.getenv("BOT_USERNAME", "").lower().strip()

    base_poll = int(os.getenv("BOT_POLL_SECONDS", "30"))
    budget_per_hour = int(os.getenv("REPLY_BUDGET_PER_HOUR", "6"))
    budget_per_day = int(os.getenv("REPLY_BUDGET_PER_DAY", "40"))

    hour_bucket = (datetime.now().date(), datetime.now().hour)
    hour_count = 0
    day_bucket = datetime.now().date()
    day_count = 0

    last_id = state.get_last_mention_id()

    print(f"[bot] logged in as @{me.username} (id={bot_user_id})")
    print(f"[bot] polling ~{base_poll}s with jitter; last_id={last_id}")

    while True:
        now = datetime.now()

        # budgets reset
        if (now.date(), now.hour) != hour_bucket:
            hour_bucket = (now.date(), now.hour)
            hour_count = 0
        if now.date() != day_bucket:
            day_bucket = now.date()
            day_count = 0

        if _in_quiet_hours(now):
            # sleep until next check (longer to be polite)
            sleep_s = 60 + random.randint(0, 60)
            print(f"[bot] quiet hours—sleeping {sleep_s}s")
            time.sleep(sleep_s)
            continue

        # if exhausted budgets, idle
        if hour_count >= budget_per_hour or day_count >= budget_per_day:
            sleep_s = 60 + random.randint(0, 60)
            print(f"[bot] budget reached (hour {hour_count}/{budget_per_hour}, day {day_count}/{budget_per_day}) — sleeping {sleep_s}s")
            time.sleep(sleep_s)
            continue

        try:
            resp = api.fetch_mentions_since(client, user_id=bot_user_id, since_id=last_id, limit=25)
            tweets = list(resp.data) if resp and resp.data else []
            tweets.sort(key=lambda t: int(t.id))  # oldest-first

            for t in tweets:
                text_lower = (t.text or "").lower()
                # avoid obvious self-echo (best-effort without fetching author details)
                if bot_username and bot_username in text_lower:
                    pass  # still reply unless you also check author_id == me.id via expansions

                m = Mention(id=t.id, author_id=t.author_id, text=t.text or "")

                reply = craft_reply(m)
                if reply:
                    # throttle if budgets are gone mid-batch
                    if hour_count >= budget_per_hour or day_count >= budget_per_day:
                        break

                    print(f"[bot] replying to {m.id}: {reply!r}")
                    api.post_reply(client, text=reply, in_reply_to_tweet_id=m.id)
                    hour_count += 1
                    day_count += 1

                last_id = m.id
                state.set_last_mention_id(last_id)

        except tweepy.TooManyRequests:
            print("[bot] rate limit hit; sleeping 90s")
            time.sleep(90)
        except Exception as e:
            print(f"[bot] error: {e!r}; sleeping 20s")
            time.sleep(20)

        # base poll + human-ish jitter
        sleep_s = base_poll + random.randint(5, 35)
        time.sleep(sleep_s)
