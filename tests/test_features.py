import unittest, json, hashlib
from pathlib import Path
from features import extract_url_features
class FeaturesTest(unittest.TestCase):
    def test_schema(self):
        root=Path(__file__).resolve().parents[1]/'phishguard_artifacts'
        meta=json.loads((root/'metadata.json').read_text())
        self.assertEqual(list(extract_url_features('https://example.com/a?x=1')),meta['feature_columns'])
        self.assertEqual(hashlib.sha256((root/'model.joblib').read_bytes()).hexdigest(),meta['model_sha256'])
    def test_ip(self):
        self.assertEqual(extract_url_features('http://127.0.0.1')['has_ip_host'],1)
    def test_https(self):
        self.assertEqual(extract_url_features('https://example.com')['uses_https'],1)
