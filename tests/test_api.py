
import unittest

from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


class TestSpotifyAPI(unittest.TestCase):

    def test_root(self):

        response = client.get("/")

        self.assertEqual(
            response.status_code,
            200
        )


    def test_health(self):

        response = client.get("/health")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.json()["database"],

            "connected"

        )


    def test_tracks(self):

        response = client.get(
            "/tracks?limit=5"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertLessEqual(

            len(response.json()["data"]),

            5

        )


    def test_invalid_limit(self):

        response = client.get(
            "/tracks?limit=1000"
        )

        self.assertEqual(
            response.status_code,
            422
        )


    def test_invalid_popularity(self):

        response = client.get(
            "/tracks?min_popularity=150"
        )

        self.assertEqual(
            response.status_code,
            422
        )


    def test_missing_track(self):

        response = client.get(
            "/tracks/nonexistent_track_id"
        )

        self.assertEqual(
            response.status_code,
            404
        )


    def test_artists(self):

        response = client.get(
            "/artists?limit=5"
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_analytics(self):

        response = client.get(
            "/analytics/overview"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(

            "total_tracks",

            response.json()

        )


    def test_pipeline_status(self):

        response = client.get(
            "/pipeline/status"
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_request_id(self):

        response = client.get("/")

        self.assertIn(

            "X-Request-ID",

            response.headers

        )


if __name__ == "__main__":

    unittest.main()
