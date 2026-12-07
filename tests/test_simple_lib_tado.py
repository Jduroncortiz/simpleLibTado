import io
import json
import os
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

from src import (
    auth_manager,
    full_ambient,
    get_ambient,
    get_dashboard_data,
    get_home_info,
    get_perday,
    get_perdayraw,
    get_weather,
    get_zones,
    rotate_token,
    tado_config,
)


def _mock_response(status_code=200, json_data=None, text=""):
    resp = MagicMock()
    resp.status_code = status_code
    resp.ok = 200 <= status_code < 300
    resp.text = text
    if isinstance(json_data, Exception):
        resp.json.side_effect = json_data
    else:
        resp.json.return_value = json_data if json_data is not None else {}
    return resp


class AuthManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.token_path = os.path.join(self.temp_dir.name, "tokens.json")
        self.token_patch = patch.object(auth_manager, "TOKEN_FILE", self.token_path)
        self.token_patch.start()

    def tearDown(self):
        self.token_patch.stop()
        self.temp_dir.cleanup()

    def test_tado_config_exports_defaults(self):
        self.assertTrue(isinstance(tado_config.CLIENT_ID, str) and len(tado_config.CLIENT_ID) > 0)
        self.assertIsInstance(tado_config.HOME_ID, str)
        self.assertIsInstance(tado_config.ZONE_ID, str)

    def test_load_tokens_returns_none_when_missing(self):
        self.assertIsNone(auth_manager.load_tokens())

    def test_save_and_load_tokens_computes_expires_at(self):
        before = time.time()
        saved = auth_manager.save_tokens({"access_token": "abc", "refresh_token": "ref", "expires_in": 600})
        loaded = auth_manager.load_tokens()
        self.assertEqual(loaded["access_token"], "abc")
        self.assertGreaterEqual(saved["expires_at"], before + 599)
        self.assertEqual(saved["expires_at"], loaded["expires_at"])

    def test_get_valid_token_returns_cached_token_when_fresh(self):
        with open(self.token_path, "w", encoding="utf-8") as f:
            json.dump({"access_token": "fresh-tok", "refresh_token": "r1", "expires_at": time.time() + 300}, f)

        with patch.object(auth_manager, "refresh_access_token") as mock_refresh:
            tok = auth_manager.get_valid_token()
            self.assertEqual(tok, "fresh-tok")
            mock_refresh.assert_not_called()

    def test_get_valid_token_refreshes_when_expired_or_empty(self):
        # Empty access_token despite future expires_at should still trigger refresh
        with open(self.token_path, "w", encoding="utf-8") as f:
            json.dump({"access_token": "", "refresh_token": "r1", "expires_at": time.time() + 300}, f)

        with patch.object(auth_manager, "refresh_access_token", return_value="new-tok") as mock_refresh:
            self.assertEqual(auth_manager.get_valid_token(), "new-tok")
            mock_refresh.assert_called_once()

    def test_get_valid_token_raises_without_token_file(self):
        with self.assertRaises(RuntimeError):
            auth_manager.get_valid_token()

    @patch("src.auth_manager.requests.post")
    def test_refresh_access_token_rotates_and_persists(self, mock_post):
        auth_manager.save_tokens({"access_token": "old", "refresh_token": "old-ref", "expires_in": 1})
        mock_post.return_value = _mock_response(
            200,
            {"access_token": "rotated-access", "refresh_token": "rotated-ref", "expires_in": 600},
        )

        token = auth_manager.refresh_access_token()
        self.assertEqual(token, "rotated-access")
        persisted = auth_manager.load_tokens()
        self.assertEqual(persisted["refresh_token"], "rotated-ref")

    @patch("src.auth_manager.requests.post")
    def test_refresh_access_token_preserves_refresh_token_if_omitted(self, mock_post):
        auth_manager.save_tokens({"access_token": "old", "refresh_token": "keep-ref", "expires_in": 1})
        mock_post.return_value = _mock_response(200, {"access_token": "new-access", "expires_in": 600})

        auth_manager.refresh_access_token()
        self.assertEqual(auth_manager.load_tokens()["refresh_token"], "keep-ref")

    @patch("src.auth_manager.time.sleep", return_value=None)
    @patch("src.auth_manager.requests.post")
    def test_device_flow_login_prints_verification_url_without_debug(self, mock_post, _mock_sleep):
        mock_post.side_effect = [
            _mock_response(
                200,
                {
                    "device_code": "dev-123",
                    "verification_uri_complete": "https://login.tado.com/oauth2/device?user_code=ABCD",
                    "interval": 1,
                    "expires_in": 30,
                },
            ),
            _mock_response(400, {"error": "authorization_pending"}),
            _mock_response(
                200,
                {"access_token": "dev-tok", "refresh_token": "dev-ref", "expires_in": 600},
            ),
        ]

        buf = io.StringIO()
        with patch.object(auth_manager, "DEBUG", False), redirect_stdout(buf):
            tokens = auth_manager.device_flow_login()

        output = buf.getvalue()
        self.assertIn("https://login.tado.com/oauth2/device?user_code=ABCD", output)
        self.assertEqual(tokens["access_token"], "dev-tok")
        self.assertEqual(auth_manager.load_tokens()["refresh_token"], "dev-ref")


class EndpointModulesTests(unittest.TestCase):
    @patch("src.get_ambient.get_valid_token", return_value="tok")
    @patch("src.get_ambient.requests.get")
    def test_get_ambient_uses_defaults_and_explicit_args(self, mock_get, _mock_tok):
        mock_get.return_value = _mock_response(
            200,
            {
                "sensorDataPoints": {
                    "insideTemperature": {"celsius": 21.4},
                    "humidity": {"percentage": 48.2},
                }
            },
        )

        with patch.object(get_ambient, "HOME_ID", "111"), patch.object(get_ambient, "ZONE_ID", "2"):
            temp, hum = get_ambient.get_zone_data()
            self.assertEqual((temp, hum), (21.4, 48.2))

        temp2, hum2 = get_ambient.get_zone_data(zone_id="5", home_id="999")
        self.assertEqual((temp2, hum2), (21.4, 48.2))
        self.assertIn("/homes/999/zones/5/state", mock_get.call_args[0][0])

    @patch("src.get_dashboard_data.get_valid_token", return_value="tok")
    @patch("src.get_dashboard_data.requests.get")
    def test_dashboard_data_combines_ambient_and_weather(self, mock_get, _mock_tok):
        mock_get.side_effect = [
            _mock_response(
                200,
                {
                    "sensorDataPoints": {
                        "insideTemperature": {"celsius": 20.56},
                        "humidity": {"percentage": 51.23},
                    }
                },
            ),
            _mock_response(
                200,
                {
                    "outsideTemperature": {"celsius": 11.84},
                    "solarIntensity": {"percentage": 64.91},
                    "weatherState": {"value": "CLOUDY"},
                },
            ),
        ]

        ambient = get_dashboard_data.get_ambient(home_id="10", zone_id="1")
        weather = get_dashboard_data.get_weather(home_id="10")
        combined = {**ambient, **weather}
        self.assertEqual(
            combined,
            {
                "tempInt": 20.6,
                "humInt": 51.2,
                "tempExt": 11.8,
                "intExt": 64.9,
                "weather": "CLOUDY",
            },
        )

    @patch("src.get_perday.get_valid_token", return_value="tok")
    @patch("src.get_perday.requests.get")
    def test_get_perday_and_perdayraw_use_today_date_by_default(self, mock_get, _mock_tok):
        sample_report = {
            "measuredData": {
                "insideTemperature": {
                    "dataPoints": [{"timestamp": "2026-12-07T08:00:00Z", "value": {"celsius": 19.5}}]
                },
                "humidity": {
                    "dataPoints": [{"timestamp": "2026-12-07T08:00:00Z", "value": 0.47}]
                },
            }
        }
        mock_get.return_value = _mock_response(200, sample_report)

        report = get_perday.get_day_report(home_id="10", zone_id="1")
        self.assertIn("measuredData", report)

        with patch("src.get_perdayraw.get_valid_token", return_value="tok"), patch(
            "src.get_perdayraw.requests.get", return_value=_mock_response(200, sample_report)
        ):
            raw = get_perdayraw.get_raw_day_report(home_id="10", zone_id="1")
            self.assertEqual(raw, sample_report)

    @patch("src.full_ambient.get_valid_token", return_value="tok")
    @patch("src.full_ambient.requests.get")
    def test_full_ambient_handles_failed_day_report_without_name_error(self, mock_get, _mock_tok):
        mock_get.side_effect = [
            _mock_response(
                200,
                {
                    "outsideTemperature": {"celsius": 9.0},
                    "solarIntensity": {"percentage": 20.0},
                    "weatherState": {"value": "RAIN"},
                },
            ),
            _mock_response(502, {}, text="Bad Gateway"),
        ]
        buf = io.StringIO()
        with redirect_stdout(buf):
            full_ambient.print_full_ambient(home_id="10", zone_id="1")
        out = buf.getvalue()
        self.assertIn("Live weather:", out)
        self.assertIn("Failed to fetch day report: 502 — Bad Gateway", out)

    @patch("src.get_home_info.get_valid_token", return_value="tok")
    @patch("src.get_home_info.requests.get")
    def test_home_info_zones_weather_and_rotate(self, mock_get, _mock_tok):
        mock_get.return_value = _mock_response(200, {"homes": [{"id": 12345, "name": "Home"}]})
        self.assertEqual(get_home_info.fetch_home_info()["homes"][0]["id"], 12345)

        with patch("src.get_zones.get_valid_token", return_value="tok"), patch(
            "src.get_zones.requests.get",
            return_value=_mock_response(200, [{"id": 1, "name": "Living Room"}]),
        ):
            zones = get_zones.fetch_zones(home_id="12345")
            self.assertEqual(zones[0]["name"], "Living Room")

        with patch("src.get_weather.get_valid_token", return_value="tok"), patch(
            "src.get_weather.requests.get",
            return_value=_mock_response(
                200,
                {
                    "outsideTemperature": {"celsius": 14.2},
                    "solarIntensity": {"percentage": 80.0},
                    "weatherState": {"value": "SUN"},
                },
            ),
        ):
            w = get_weather.fetch_weather(home_id="12345")
            self.assertEqual(w["weatherState"]["value"], "SUN")

        with patch("src.rotate_token.refresh_access_token", return_value="rotated") as mock_rot:
            self.assertEqual(rotate_token.rotate_token(), "rotated")
            mock_rot.assert_called_once()


if __name__ == "__main__":
    unittest.main()
