
import os
import time

import requests

from pathlib import Path
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from dotenv import load_dotenv

from src.utils import setup_logger


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

logger = setup_logger()


class MusicBrainzClient:

    def __init__(self):

        self.base_url = os.getenv(
            "MUSICBRAINZ_BASE_URL",
            "https://musicbrainz.org/ws/2"
        ).rstrip("/")

        self.user_agent = os.getenv(
            "MUSICBRAINZ_USER_AGENT"
        )

        if not self.user_agent:
            raise ValueError(
                "MusicBrainz User-Agent is missing"
            )

        self.timeout = int(
            os.getenv("MUSICBRAINZ_TIMEOUT", "30")
        )

        self.max_retries = int(
            os.getenv("MUSICBRAINZ_MAX_RETRIES", "3")
        )

        self.request_interval = max(
            1.1,
            float(
                os.getenv(
                    "MUSICBRAINZ_REQUEST_INTERVAL",
                    "1.1"
                )
            )
        )

        self.last_request_time = 0.0

        self.session = requests.Session()

        self.session.headers.update({

            "User-Agent": self.user_agent,

            "Accept": "application/json"

        })


    # =====================================
    # RATE LIMITING
    # =====================================

    def wait_for_rate_limit(self):

        elapsed = (
            time.monotonic()
            - self.last_request_time
        )

        remaining = (
            self.request_interval - elapsed
        )

        if remaining > 0:

            time.sleep(remaining)

        self.last_request_time = time.monotonic()


    # =====================================
    # RETRY DELAY
    # =====================================

    def retry_delay(self, response, attempt):

        delay = 2 ** attempt

        if response is None:
            return delay

        retry_after = response.headers.get(
            "Retry-After"
        )

        if retry_after:

            try:

                delay = max(
                    delay,
                    float(retry_after)
                )

            except ValueError:

                try:

                    retry_time = parsedate_to_datetime(
                        retry_after
                    )

                    delay = max(
                        delay,
                        (
                            retry_time
                            - datetime.now(timezone.utc)
                        ).total_seconds()
                    )

                except (ValueError, TypeError):

                    pass

        return delay


    # =====================================
    # GENERIC GET REQUEST
    # =====================================

    def get(self, endpoint, params=None):

        url = (
            f"{self.base_url}/"
            f"{endpoint.lstrip('/')}"
        )

        params = dict(params or {})

        params["fmt"] = "json"

        retryable_status = {
            429, 500, 502, 503, 504
        }

        for attempt in range(
            self.max_retries + 1
        ):

            self.wait_for_rate_limit()

            response = None

            try:

                logger.info(
                    f"GET {url}"
                )

                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.timeout
                )

            except (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError
            ):

                if attempt == self.max_retries:
                    raise

            else:

                if (
                    response.status_code
                    not in retryable_status
                ):

                    response.raise_for_status()

                    return response.json()

                if attempt == self.max_retries:

                    response.raise_for_status()

            delay = self.retry_delay(
                response,
                attempt
            )

            logger.warning(
                f"Temporary API failure. "
                f"Retrying in {delay:.1f} seconds"
            )

            time.sleep(delay)


    # =====================================
    # SEARCH ARTISTS
    # =====================================

    def search_artist(
        self,
        artist_name,
        limit=5,
        offset=0
    ):

        escaped_name = (
            artist_name
            .replace("\\", "\\\\")
            .replace('"', '\\"')
        )

        return self.get(

            "artist",

            params={

                "query": f'artist:"{escaped_name}"',

                "limit": limit,

                "offset": offset

            }

        )


    # =====================================
    # LOOKUP ARTIST BY MUSICBRAINZ ID
    # =====================================

    def get_artist(self, mbid):

        return self.get(

            f"artist/{mbid}",

            params={

                "inc": "aliases+url-rels+tags"

            }

        )


    # =====================================
    # LOOKUP BY SPOTIFY URL
    # =====================================

    def lookup_spotify_artist(self, spotify_id):

        spotify_url = (
            "https://open.spotify.com/artist/"
            f"{spotify_id}"
        )

        return self.get(

            "url",

            params={

                "resource": spotify_url,

                "inc": "artist-rels"

            }

        )


    def close(self):

        self.session.close()


# =========================================
# TEST API CLIENT
# =========================================

if __name__ == "__main__":

    client = MusicBrainzClient()

    try:

        result = client.search_artist(
            "Arijit Singh",
            limit=5
        )

        print("\nMUSICBRAINZ API TEST")
        print("=" * 60)

        print(
            f"Total matches: "
            f"{result.get('count', 0)}"
        )

        for artist in result.get("artists", []):

            print("-" * 60)

            print(
                "Name:",
                artist.get("name")
            )

            print(
                "MBID:",
                artist.get("id")
            )

            print(
                "Search Score:",
                artist.get("score")
            )

            print(
                "Country:",
                artist.get("country")
            )

            print(
                "Artist Type:",
                artist.get("type")
            )

            print(
                "Life Span:",
                artist.get("life-span")
            )

        print("\nAPI TEST COMPLETED")

    finally:

        client.close()
