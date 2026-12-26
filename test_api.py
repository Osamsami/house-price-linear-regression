import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app
from app.prediction import estimate


class ApiTest(unittest.TestCase):
    client = TestClient(app)
    sample = {"LotArea": 9500, "OverallQual": 6, "YearBuilt": 1972}

    def test_prediction(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        reply = self.client.post("/predict", json=self.sample)
        self.assertEqual(reply.json(), {"predicted_price": 164588.15})
        self.assertEqual(estimate(self.sample), reply.json()["predicted_price"])

    def test_rejected(self):
        for payload in ({}, [], {"unknown": 5}, {"Id": 1}, {"YearBuilt": 3000},
                        {"LotArea": -1}, {"OverallQual": True}, {"FullBath": 1.5},
                        {"GarageArea": "0"}, {"OverallQual": None}):
            body = {**self.sample, **payload} if payload else payload
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/predict", json=body).status_code, 422)
        for v in (float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                estimate({**self.sample, "LotArea": v})

    @patch("app.prediction.MODEL")
    def test_model_outage(self, path):
        path.read_text.return_value = "{}"
        self.assertEqual(self.client.get("/").status_code, 503)
        path.read_text.side_effect = OSError("sensitive path")
        response = self.client.post("/predict", json=self.sample)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("sensitive", response.text)

    @patch("app.main.estimate", side_effect=Exception("private details"))
    def test_no_internal_errors(self, mock):
        response = self.client.post("/predict", json=self.sample)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private", response.text)
