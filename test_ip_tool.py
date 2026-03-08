#!/usr/bin/env python3
"""
Unit Tests for IP Geolocation Lookup Tool
ST5062CEM – Programming and Algorithms 2

Author: Yukesh Tamang  |  Student ID: 240466

Run with:
    python3 -m unittest test_ip_tool -v
"""

import sys, types, unittest, json, csv, os, socket, tempfile
from unittest.mock import patch, MagicMock

# ---------------------------------------------------------------------------
# Stub out tkinter before importing main.py so tests run without a display
# ---------------------------------------------------------------------------
class _Any:
    def __init__(self, *a, **kw): pass
    def __call__(self, *a, **kw): return self
    def __getattr__(self, item): return _Any()

_TKINTER_ATTRS = [
    'Tk','Frame','Label','Entry','Button','Text','Scrollbar',
    'BooleanVar','StringVar','IntVar','END','WORD','X','Y','BOTH',
    'LEFT','RIGHT','TOP','BOTTOM','NW','SE','N','S','E','W',
    'Notebook','Treeview','Progressbar','Spinbox','Style','Combobox',
    'LabelFrame','askopenfilename','asksaveasfilename',
    'showinfo','showwarning','showerror','askyesno','ScrolledText',
]

def _make_stub(name):
    mod = types.ModuleType(name)
    mod.__path__ = []
    for attr in _TKINTER_ATTRS:
        setattr(mod, attr, _Any)
    sys.modules[name] = mod

for _n in ('tkinter','tkinter.ttk','tkinter.messagebox',
           'tkinter.filedialog','tkinter.scrolledtext'):
    _make_stub(_n)

from main import (IPValidator, GeolocationService, PortScannerService,
                  HistoryManager, ReverseDNSService, Config)


# =============================================================================
# TEST 1 – IPValidator: valid IPv4 addresses are accepted
# =============================================================================
class TestIPValidatorValidIPv4(unittest.TestCase):
    """IPValidator.is_valid() must return True for well-formed IPv4 addresses."""

    def test_common_public_ipv4(self):
        """8.8.8.8 (Google DNS) is a canonical valid IPv4 address."""
        self.assertTrue(IPValidator.is_valid("8.8.8.8"))

    def test_all_zeros(self):
        """0.0.0.0 (unspecified address) is syntactically valid."""
        self.assertTrue(IPValidator.is_valid("0.0.0.0"))

    def test_broadcast(self):
        """255.255.255.255 is the global broadcast address and must be accepted."""
        self.assertTrue(IPValidator.is_valid("255.255.255.255"))


# =============================================================================
# TEST 2 – IPValidator: invalid strings are rejected
# =============================================================================
class TestIPValidatorInvalidInputs(unittest.TestCase):
    """IPValidator.is_valid() must return False for anything that is not a valid IP."""

    def test_plain_text(self):
        self.assertFalse(IPValidator.is_valid("not-an-ip"))

    def test_octet_out_of_range(self):
        """999.999.999.999 exceeds the 0-255 per-octet range."""
        self.assertFalse(IPValidator.is_valid("999.999.999.999"))

    def test_empty_string(self):
        self.assertFalse(IPValidator.is_valid(""))

    def test_partial_address(self):
        """192.168.1 is an incomplete IPv4 address and must be rejected."""
        self.assertFalse(IPValidator.is_valid("192.168.1"))

    def test_url_string(self):
        """A full URL string should never be treated as a valid IP."""
        self.assertFalse(IPValidator.is_valid("http://8.8.8.8"))


# =============================================================================
# TEST 3 – IPValidator: IPv6 recognition
# =============================================================================
class TestIPValidatorIPv6(unittest.TestCase):
    """IPValidator must correctly detect and classify IPv6 addresses."""

    def test_full_ipv6_valid(self):
        self.assertTrue(IPValidator.is_valid("2001:4860:4860::8888"))

    def test_loopback_ipv6(self):
        self.assertTrue(IPValidator.is_valid("::1"))

    def test_version_returns_6(self):
        self.assertEqual(IPValidator.ip_version("2001:4860:4860::8888"), 6)

    def test_version_returns_4(self):
        self.assertEqual(IPValidator.ip_version("8.8.8.8"), 4)

    def test_version_returns_none_for_invalid(self):
        self.assertIsNone(IPValidator.ip_version("not-an-ip"))


# =============================================================================
# TEST 4 – IPValidator: private range detection
# =============================================================================
class TestIPValidatorPrivateRanges(unittest.TestCase):
    """is_private() must correctly classify RFC 1918 and loopback addresses."""

    def test_rfc1918_10_block(self):
        self.assertTrue(IPValidator.is_private("10.0.0.1"))

    def test_rfc1918_192168_block(self):
        self.assertTrue(IPValidator.is_private("192.168.1.100"))

    def test_rfc1918_172_block(self):
        self.assertTrue(IPValidator.is_private("172.16.0.5"))

    def test_loopback(self):
        self.assertTrue(IPValidator.is_private("127.0.0.1"))

    def test_public_not_private(self):
        """8.8.8.8 is a public address and must not be flagged private."""
        self.assertFalse(IPValidator.is_private("8.8.8.8"))

    def test_invalid_returns_false(self):
        """An invalid string must return False rather than raise."""
        self.assertFalse(IPValidator.is_private("not-an-ip"))


# =============================================================================
# TEST 5 – GeolocationService: successful API response parsed correctly
# =============================================================================
class TestGeolocationServiceSuccess(unittest.TestCase):
    """GeolocationService.lookup_ip() must return a correctly shaped dict on success."""

    def setUp(self):
        self.service = GeolocationService()
        self.api_resp = {
            "status": "success", "query": "8.8.8.8",
            "country": "United States", "countryCode": "US",
            "regionName": "California", "city": "Mountain View",
            "zip": "94043", "lat": 37.386, "lon": -122.0838,
            "timezone": "America/Los_Angeles", "isp": "Google LLC",
            "org": "AS15169 Google LLC", "as": "AS15169 Google LLC",
        }

    @patch("main.requests.get")
    def test_status_and_ip(self, m):
        m.return_value.status_code = 200
        m.return_value.json.return_value = self.api_resp
        r = self.service.lookup_ip("8.8.8.8")
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["ip"], "8.8.8.8")

    @patch("main.requests.get")
    def test_country_fields(self, m):
        m.return_value.status_code = 200
        m.return_value.json.return_value = self.api_resp
        r = self.service.lookup_ip("8.8.8.8")
        self.assertEqual(r["country"], "United States")
        self.assertEqual(r["country_code"], "US")

    @patch("main.requests.get")
    def test_coordinates(self, m):
        m.return_value.status_code = 200
        m.return_value.json.return_value = self.api_resp
        r = self.service.lookup_ip("8.8.8.8")
        self.assertAlmostEqual(r["latitude"],   37.386)
        self.assertAlmostEqual(r["longitude"], -122.0838)

    @patch("main.requests.get")
    def test_timestamp_included(self, m):
        """Every successful result must contain a timestamp string."""
        m.return_value.status_code = 200
        m.return_value.json.return_value = self.api_resp
        r = self.service.lookup_ip("8.8.8.8")
        self.assertIn("timestamp", r)
        self.assertIsInstance(r["timestamp"], str)


# =============================================================================
# TEST 6 – GeolocationService: errors return dicts, not exceptions
# =============================================================================
class TestGeolocationServiceErrors(unittest.TestCase):
    """GeolocationService must return error dicts rather than raising on failure."""

    def setUp(self):
        self.service = GeolocationService()

    @patch("main.requests.get")
    def test_timeout_returns_error_dict(self, m):
        import requests as req
        m.side_effect = req.exceptions.Timeout()
        r = self.service.lookup_ip("8.8.8.8")
        self.assertEqual(r["status"], "error")
        self.assertIn("timed out", r["message"])

    @patch("main.requests.get")
    def test_connection_error_returns_error_dict(self, m):
        import requests as req
        m.side_effect = req.exceptions.ConnectionError()
        r = self.service.lookup_ip("8.8.8.8")
        self.assertEqual(r["status"], "error")
        self.assertIn("Connection", r["message"])

    @patch("main.requests.get")
    def test_http_429_returns_error_dict(self, m):
        """A 429 Too Many Requests response must produce a clean error dict."""
        m.return_value.status_code = 429
        r = self.service.lookup_ip("8.8.8.8")
        self.assertEqual(r["status"], "error")
        self.assertIn("429", r["message"])

    @patch("main.requests.get")
    def test_api_fail_status_returns_error_dict(self, m):
        """When ip-api.com returns status='fail' the result must reflect that."""
        m.return_value.status_code = 200
        m.return_value.json.return_value = {"status": "fail", "message": "invalid query"}
        r = self.service.lookup_ip("999.999.999.999")
        self.assertEqual(r["status"], "error")
        self.assertEqual(r["message"], "invalid query")


# =============================================================================
# TEST 7 – PortScannerService: open and closed port detection
# =============================================================================
class TestPortScannerService(unittest.TestCase):
    """PortScannerService.scan_port() must correctly report open and closed ports."""

    def setUp(self):
        self.scanner = PortScannerService(timeout=1.0)

    @patch("main.socket.create_connection")
    def test_successful_connection_returns_true(self, m):
        """A successful TCP connection indicates an open port."""
        m.return_value.__enter__ = MagicMock(return_value=None)
        m.return_value.__exit__  = MagicMock(return_value=False)
        self.assertTrue(self.scanner.scan_port("8.8.8.8", 53))

    @patch("main.socket.create_connection")
    def test_refused_returns_false(self, m):
        """ConnectionRefusedError must be treated as a closed port."""
        m.side_effect = ConnectionRefusedError()
        self.assertFalse(self.scanner.scan_port("8.8.8.8", 9999))

    @patch("main.socket.create_connection")
    def test_socket_timeout_returns_false(self, m):
        """A socket timeout must indicate a closed or filtered port."""
        m.side_effect = socket.timeout()
        self.assertFalse(self.scanner.scan_port("192.0.2.1", 80))

    @patch("main.socket.create_connection")
    def test_os_error_returns_false(self, m):
        """An OSError (e.g. network unreachable) must return False, not raise."""
        m.side_effect = OSError("Network unreachable")
        self.assertFalse(self.scanner.scan_port("10.255.255.1", 22))

    def test_custom_timeout_stored_on_instance(self):
        s = PortScannerService(timeout=2.5)
        self.assertEqual(s.timeout, 2.5)


# =============================================================================
# TEST 8 – HistoryManager: add, search, clear, statistics
# =============================================================================
class TestHistoryManager(unittest.TestCase):
    """HistoryManager must correctly manage the in-memory record list."""

    def setUp(self):
        self.manager = HistoryManager()
        tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w")
        tmp.write("[]"); tmp.close()
        self.manager.history_file = tmp.name
        self.manager.history = []
        self._tmp = tmp.name
        self.sample = {
            "status": "success", "ip": "8.8.8.8",
            "country": "United States", "city": "Mountain View",
            "isp": "Google LLC", "latitude": 37.386,
            "longitude": -122.0838, "timestamp": "2026-02-01 12:00:00",
        }

    def tearDown(self):
        if os.path.exists(self._tmp): os.unlink(self._tmp)

    def test_add_record_increases_length(self):
        self.manager.add_record(self.sample)
        self.assertEqual(len(self.manager.history), 1)

    def test_add_record_stores_correct_ip(self):
        self.manager.add_record(self.sample)
        self.assertEqual(self.manager.history[0]["ip"], "8.8.8.8")

    def test_error_record_is_ignored(self):
        """Records with status != 'success' must be silently dropped."""
        self.manager.add_record({"status": "error", "message": "fail"})
        self.assertEqual(len(self.manager.history), 0)

    def test_search_by_ip_finds_match(self):
        self.manager.add_record(self.sample)
        self.assertEqual(len(self.manager.search_by_ip("8.8.8.8")), 1)

    def test_search_by_ip_no_match_returns_empty(self):
        self.manager.add_record(self.sample)
        self.assertEqual(self.manager.search_by_ip("1.1.1.1"), [])

    def test_clear_history_empties_list(self):
        self.manager.add_record(self.sample)
        self.manager.clear_history()
        self.assertEqual(self.manager.history, [])

    def test_statistics_total_lookups(self):
        self.manager.add_record(self.sample)
        self.manager.add_record(self.sample)
        self.assertEqual(self.manager.get_statistics()["total_lookups"], 2)

    def test_statistics_unique_ips(self):
        self.manager.add_record(self.sample)
        self.manager.add_record(dict(self.sample, ip="1.1.1.1"))
        self.assertEqual(self.manager.get_statistics()["unique_ips"], 2)

    def test_statistics_none_when_empty(self):
        """get_statistics() must return None rather than crashing on empty history."""
        self.assertIsNone(self.manager.get_statistics())

    def test_statistics_most_common_country(self):
        self.manager.add_record(self.sample)
        self.manager.add_record(self.sample)
        self.manager.add_record(dict(self.sample, country="United Kingdom"))
        self.assertEqual(
            self.manager.get_statistics()["most_common_country"],
            "United States"
        )


# =============================================================================
# TEST 9 – HistoryManager: JSON and CSV export
# =============================================================================
class TestHistoryManagerExport(unittest.TestCase):
    """Export methods must produce correctly formatted output files."""

    def setUp(self):
        self.manager = HistoryManager()
        tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w")
        tmp.write("[]"); tmp.close()
        self.manager.history_file = tmp.name
        self.manager.history = []
        self._tmp = tmp.name
        self.manager.add_record({
            "status": "success", "ip": "8.8.8.8",
            "country": "United States", "city": "Mountain View",
            "isp": "Google LLC", "latitude": 37.386,
            "longitude": -122.0838, "timestamp": "2026-02-01 12:00:00",
        })

    def tearDown(self):
        if os.path.exists(self._tmp): os.unlink(self._tmp)

    def test_json_export_creates_file(self):
        out = tempfile.mktemp(suffix=".json")
        try:
            self.manager.export_to_json(out)
            self.assertTrue(os.path.exists(out))
        finally:
            if os.path.exists(out): os.unlink(out)

    def test_json_export_content_valid(self):
        out = tempfile.mktemp(suffix=".json")
        try:
            self.manager.export_to_json(out)
            with open(out) as f:
                data = json.load(f)
            self.assertEqual(data[0]["ip"], "8.8.8.8")
        finally:
            if os.path.exists(out): os.unlink(out)

    def test_csv_export_returns_true(self):
        out = tempfile.mktemp(suffix=".csv")
        try:
            self.assertTrue(self.manager.export_to_csv(out))
        finally:
            if os.path.exists(out): os.unlink(out)

    def test_csv_export_row_content(self):
        out = tempfile.mktemp(suffix=".csv")
        try:
            self.manager.export_to_csv(out)
            with open(out, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["ip"], "8.8.8.8")
        finally:
            if os.path.exists(out): os.unlink(out)

    def test_csv_export_returns_false_on_empty_history(self):
        self.manager.history = []
        out = tempfile.mktemp(suffix=".csv")
        self.assertFalse(self.manager.export_to_csv(out))


# =============================================================================
# TEST 10 – ReverseDNSService: hostname resolution and error handling
# =============================================================================
class TestReverseDNSService(unittest.TestCase):
    """ReverseDNSService.lookup() must return a meaningful string in all cases."""

    @patch("main.socket.gethostbyaddr")
    def test_returns_hostname(self, m):
        """A valid PTR record must return the canonical hostname."""
        m.return_value = ("dns.google", [], ["8.8.8.8"])
        self.assertEqual(ReverseDNSService.lookup("8.8.8.8"), "dns.google")

    @patch("main.socket.gethostbyaddr")
    def test_no_ptr_record_returns_message(self, m):
        """socket.herror (no PTR) must not propagate; returns readable string."""
        m.side_effect = socket.herror()
        self.assertEqual(
            ReverseDNSService.lookup("198.51.100.1"),
            "No reverse DNS record found"
        )

    @patch("main.socket.gethostbyaddr")
    def test_dns_failure_returns_message(self, m):
        """socket.gaierror (DNS query failure) must return a readable string."""
        m.side_effect = socket.gaierror()
        self.assertEqual(
            ReverseDNSService.lookup("0.0.0.0"),
            "DNS resolution failed"
        )


# =============================================================================
# TEST 11 – Config: COMMON_PORTS structure and content
# =============================================================================
class TestConfig(unittest.TestCase):
    """Config.COMMON_PORTS must contain exactly 16 entries with correct mappings."""

    def test_port_count_is_16(self):
        self.assertEqual(len(Config.COMMON_PORTS), 16)

    def test_port_80_is_http(self):
        self.assertEqual(Config.COMMON_PORTS[80], "HTTP")

    def test_port_443_is_https(self):
        self.assertEqual(Config.COMMON_PORTS[443], "HTTPS")

    def test_port_22_is_ssh(self):
        self.assertEqual(Config.COMMON_PORTS[22], "SSH")

    def test_all_values_are_strings(self):
        for port, name in Config.COMMON_PORTS.items():
            self.assertIsInstance(name, str, f"Service name for port {port} must be a str")

    def test_all_keys_are_integers(self):
        for port in Config.COMMON_PORTS:
            self.assertIsInstance(port, int, f"Port key {port} must be an int")


# =============================================================================
if __name__ == "__main__":
    unittest.main(verbosity=2)
