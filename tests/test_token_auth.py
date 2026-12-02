# pylint: disable=missing-docstring,protected-access

import tempfile
from pathlib import Path
from unittest import TestCase, mock

from tcms_api import TCMS
from tcms_api.xmlrpc import TCMSXmlrpc


class GivenAuthorizationHeader(TestCase):
    url = "https://tcms.example.com/xml-rpc/"
    headers = {"Authorization": "Bearer secret"}

    def test_when_authorization_header_then_login_is_not_attempted(self):
        with mock.patch.object(TCMSXmlrpc, "login") as login:
            rpc = TCMSXmlrpc(None, None, self.url, extra_headers=self.headers)

        login.assert_not_called()
        self.assertIn(("Authorization", "Bearer secret"), rpc.transport._headers)

    def test_when_no_authorization_header_then_login_is_attempted(self):
        with mock.patch.object(TCMSXmlrpc, "login") as login:
            TCMSXmlrpc("user", "secret", self.url)

        login.assert_called_once_with()

    def test_when_authorization_header_then_https_is_required(self):
        with self.assertRaises(RuntimeError):
            TCMSXmlrpc(
                None,
                None,
                "http://tcms.example.com/xml-rpc/",
                extra_headers=self.headers,
            )


class GivenTokenInConfigFile(TestCase):
    url = "https://tcms.example.com/xml-rpc/"

    @staticmethod
    def call_create_connection(contents, extra_headers=None):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "tcms.conf"
            config_path.write_text(contents, encoding="utf-8")

            with mock.patch(
                "tcms_api.os.path.expanduser", return_value=str(config_path)
            ):
                return TCMS(extra_headers=extra_headers).exec.create_connection()

    def test_token_takes_precedence_over_username_and_password(self):
        with mock.patch("tcms_api.TCMSXmlrpc") as xmlrpc:
            self.call_create_connection(
                f"[tcms]\nurl = {self.url}\nusername = user\n"
                f"password = secret\ntoken = token-secret\n"
            )

        xmlrpc.assert_called_once_with(
            None,
            None,
            self.url,
            extra_headers={"Authorization": "Bearer token-secret"},
        )

    def test_explicit_authorization_header_takes_precedence_over_token(self):
        headers = {"Authorization": "Bearer explicit"}
        with mock.patch("tcms_api.TCMSXmlrpc") as xmlrpc:
            self.call_create_connection(
                f"[tcms]\nurl = {self.url}\ntoken = token-secret\n",
                extra_headers=headers,
            )

        xmlrpc.assert_called_once_with(
            None,
            None,
            self.url,
            extra_headers=headers,
        )

    def test_username_and_password_config_still_works(self):
        with mock.patch("tcms_api.TCMSXmlrpc") as xmlrpc:
            self.call_create_connection(
                f"[tcms]\nurl = {self.url}\nusername = user\npassword = secret\n"
            )

        xmlrpc.assert_called_once_with(
            "user",
            "secret",
            self.url,
            extra_headers={},
        )

    def test_no_username_no_password_no_token_fails(self):
        with self.assertRaises(RuntimeError):
            self.call_create_connection(f"[tcms]\nurl = {self.url}\n")

    def test_token_requires_https(self):
        with self.assertRaises(RuntimeError):
            self.call_create_connection(
                "[tcms]\nurl = http://tcms.example.com/xml-rpc/\ntoken = secret\n"
            )


class GivenAuthorizationHeaderInConstructor(TestCase):
    url = "https://tcms.example.com/xml-rpc/"
    headers = {"Authorization": "Bearer secret"}

    def test_extra_headers_are_forwarded_without_credentials(self):
        with mock.patch("tcms_api.TCMSXmlrpc") as xmlrpc:
            TCMS(self.url, extra_headers=self.headers).exec.create_connection()

        xmlrpc.assert_called_once_with(
            None,
            None,
            self.url,
            extra_headers=self.headers,
        )
