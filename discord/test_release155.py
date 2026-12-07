import copy
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from verification import RELEASE_155_CHECKS, payload_hash, validate_report
from verify_production import SITE, allowed_public_request

class Release155Tests(unittest.TestCase):
    def test_new_pages_cannot_use_real_ids_or_counted_views(self):
        for slug in ('inner-care-program', 'coupon-simple'):
            for prefix in ('go', 'lp'):
                url = SITE + '/' + prefix + '/' + slug
                self.assertTrue(allowed_public_request(url + '?id=999999&preview=1', 'GET', {}, '999999'))
                for query in ('?id=282500&preview=1', '?id=999999', '?id=999999&preview=0', '?id=999999&preview=1&coupon=REAL', '?id=999999&preview=1&token=secret'):
                    self.assertFalse(allowed_public_request(url + query, 'GET', {}, '999999'))
                self.assertFalse(allowed_public_request(url + '?id=999999&preview=1', 'POST', {}, '999999'))
        self.assertFalse(allowed_public_request('https://estlela.jp/U999999/', 'GET', {}, '999999'))

    def test_all_four_new_checks_required(self):
        payload = json.loads((Path(__file__).parent / 'candidates/estlela-v155.json').read_text())
        report = dict(schema_version=1, status='passed', payload_hash=payload_hash(payload), target=payload['verification_target'], checks={k: True for k in RELEASE_155_CHECKS}, checked_at=datetime.now(timezone.utc).isoformat())
        validate_report(payload, report)
        for key in RELEASE_155_CHECKS:
            incomplete=copy.deepcopy(report)
            del incomplete['checks'][key]
            with self.assertRaises(ValueError):
                validate_report(payload, incomplete)
