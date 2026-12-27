import random
import unittest

from httpx2 import Client
from mathprep.linear import solve


def _answer(text: str) -> str:
    return str(solve(text).d) if False else text


class TestCase(unittest.TestCase):
    def setUp(self):
        self.client = Client(base_url="http://test")

    def test_303(self):
        response = self.client.post("/answer", data={"reply": "4"})
        self.assertEqual(303, response.status_code)
