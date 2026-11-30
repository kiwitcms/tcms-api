# pylint: disable=invalid-name,protected-access
import unittest
from unittest.mock import patch

from tcms_api.xmlrpc import TCMSXmlrpc


class TestExtraHeaders(unittest.TestCase):
    @staticmethod
    def _make_rpc(url, extra_headers=None):
        # skip the network round-trip performed by TCMSXmlrpc.__init__
        with patch.object(TCMSXmlrpc, "login"):
            return TCMSXmlrpc("user", "password", url, extra_headers=extra_headers)

    def test_headers_are_passed_to_http_transport(self):
        rpc = self._make_rpc(
            "http://example.com/xml-rpc/",
            {"X-Test": "yes", "Authorization": "Bearer x"},
        )
        self.assertEqual(
            rpc.transport._headers,
            [("X-Test", "yes"), ("Authorization", "Bearer x")],
        )

    def test_headers_are_passed_to_https_transport(self):
        rpc = self._make_rpc("https://example.com/xml-rpc/", {"X-Test": "yes"})
        self.assertEqual(rpc.transport._headers, [("X-Test", "yes")])

    def test_no_headers(self):
        rpc = self._make_rpc("http://example.com/xml-rpc/")
        self.assertEqual(rpc.transport._headers, [])
