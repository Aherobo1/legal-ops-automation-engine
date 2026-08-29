import unittest
import datetime
from unittest.mock import patch
from services.time_engine import apply_g2, calculate_deadlines

class TestTimeEngine(unittest.TestCase):
    def test_apply_g2_weekend(self):
        # Saturday, March 14, 2026 -> rolls to Monday, March 16, 2026
        d = datetime.date(2026, 3, 14)
        rolled = apply_g2(d)
        self.assertEqual(rolled, datetime.date(2026, 3, 16))

    def test_apply_g2_holiday(self):
        # MLK Day 2026 is Jan 19, 2026 (Monday).
        d = datetime.date(2026, 1, 19)
        rolled = apply_g2(d)
        self.assertEqual(rolled, datetime.date(2026, 1, 20))

    def test_chain_1_complaint(self):
        payload = {
            "chain_type": "COMPLAINT",
            "service_date": "2026-03-01",
            "served_with_interrogatories": False,
            "service_method": "HAND"
        }
        res = calculate_deadlines(payload)
        events = res["calculated_events"]
        
        # 30 days from 2026-03-01 is 2026-03-31
        answer_due = next(e for e in events if e["label"] == "Answer Due")
        self.assertEqual(answer_due["date"], "2026-03-31")
        
        # Auto default: 2026-04-01
        auto_default = next(e for e in events if e["label"] == "Auto-Default if No Answer")
        self.assertEqual(auto_default["date"], "2026-04-01")

    def test_chain_3_msj_mail_modifier(self):
        payload = {
            "chain_type": "SUMMARY_JUDGEMENT",
            "msj_service_date": "2026-03-01",
            "service_method": "MAIL"
        }
        res = calculate_deadlines(payload)
        events = res["calculated_events"]
        
        # 30 days + 3 days mail = 33 days from 2026-03-01 -> 2026-04-03
        opp_due = next(e for e in events if e["label"] == "Opposition to MSJ Due")
        self.assertEqual(opp_due["date"], "2026-04-03")

    def test_chain_4_rfa(self):
        payload = {
            "chain_type": "DISCOVERY",
            "discovery_service_date": "2026-03-01",
            "service_method": "EMAIL",
            "discovery_type": "REQUESTS_FOR_ADMISSION",
            "direction": "RECEIVED"
        }
        res = calculate_deadlines(payload)
        events = res["calculated_events"]
        
        rfa_due = next(e for e in events if "OUR RFA Responses Due" in e["label"])
        # 30 days + 3 days email = 33 days from 2026-03-01 -> 2026-04-03
        self.assertEqual(rfa_due["date"], "2026-04-03")


    @patch('services.ai_extractor._get_gemini_key')
    @patch('services.ai_extractor.requests.post')
    def test_classify_event_mocked(self, mock_post, mock_get_key):
        from services.ai_extractor import classify_legal_event_with_gemini
        import json
        
        mock_get_key.return_value = "fake_key"
        
        mock_response = mock_post.return_value
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps({
                                    "chain_type": "COMPLAINT",
                                    "service_date": "2026-10-14",
                                    "served_with_interrogatories": True,
                                    "service_method": "HAND"
                                })
                            }
                        ]
                    }
                }
            ]
        }
        
        result = classify_legal_event_with_gemini("Example text indicating a complaint was hand delivered on 2026-10-14")
        
        self.assertEqual(result["chain_type"], "COMPLAINT")
        self.assertEqual(result["service_date"], "2026-10-14")
        self.assertEqual(result["served_with_interrogatories"], True)
        self.assertEqual(result["service_method"], "HAND")


if __name__ == '__main__':
    unittest.main()
