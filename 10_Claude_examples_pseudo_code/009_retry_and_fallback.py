import time, random, anthropic

client = anthropic.Anthropic(max_retries=0)     # we handle retries ourselves

def call_claude(**params):
    for attempt in range(4):                    # at most 4 attempts
        try:
            return client.messages.create(**params)

        except (anthropic.BadRequestError,           # 400: our request is wrong
                anthropic.AuthenticationError,       # 401: bad key
                anthropic.PermissionDeniedError):    # 403: no permission
            raise                                    # DO NOT retry: fix the cause

        except anthropic.RateLimitError as e:        # 429
            wait = float(e.response.headers.get("retry-after", 2 ** attempt))
            time.sleep(wait)                         # obey retry-after

        except (anthropic.InternalServerError,       # 500 and 529
                anthropic.APITimeoutError,
                anthropic.APIConnectionError):
            time.sleep(2 ** attempt + random.random())   # backoff plus small random jitter

    raise RuntimeError("Gave up after retries")      # then use a fallback (below)

# Fallback idea: if all retries fail with overloaded errors,
# call a different model, or return a cached/default answer.