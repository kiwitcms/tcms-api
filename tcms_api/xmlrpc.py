# pylint: disable=protected-access,too-few-public-methods

import ssl
import sys

from typing import Optional
from xmlrpc.client import _Method, SafeTransport, Transport, ServerProxy

from tcms_api.version import __version__

VERBOSE = 0
_PYTHON_VERSION = sys.version.replace("\n", "")


class TCMSProxy(ServerProxy):
    def __request(self, methodname, params):
        self._ServerProxy__transport._extra_headers = [
            ("Referer", f"{methodname}@{self._ServerProxy__host}")
        ]
        return self._ServerProxy__request(methodname, params)

    def __getattr__(self, name):
        return _Method(self.__request, name)


class CookieTransport(Transport):
    """A subclass of xmlrpc.client.Transport that supports cookies."""

    scheme = "http"
    user_agent = f"tcms-api/{__version__}/Python {_PYTHON_VERSION}"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cookies = []

    def send_headers(self, connection, headers):
        if self._cookies:
            connection.putheader("Cookie", "; ".join(self._cookies))
        super().send_headers(connection, headers)

    def parse_response(self, response):
        for header in response.msg.get_all("Set-Cookie", []):
            cookie = header.split(";", 1)[0]
            self._cookies.append(cookie)
        return super().parse_response(response)


class SafeCookieTransport(SafeTransport, CookieTransport):
    """SafeTransport subclass that supports cookies."""

    scheme = "https"


class TCMSXmlrpc:
    """
    XML-RPC client for username/password authentication.
    """

    session_cookie_name = "sessionid"
    transport = None

    def __init__(
        self,
        username,
        password,
        url,
        allow_unverified_ssl: bool = False,
        extra_headers: Optional[list[tuple[str, str]]] = None,
    ):
        if self.transport is None:
            if url.startswith("https://"):
                self.transport = SafeCookieTransport()
            elif url.startswith("http://"):
                self.transport = CookieTransport()
            else:
                raise RuntimeError("Unrecognized URL scheme")

        if allow_unverified_ssl:
            ssl._create_default_https_context = ssl._create_unverified_context

        if extra_headers:
            self.transport._headers += extra_headers

        self.server = TCMSProxy(
            url, transport=self.transport, verbose=VERBOSE, allow_none=1
        )

        self.username = username
        self.password = password
        self.url = url

        self.login()

    def login(self):
        # note: do not override .login()
        self._do_login()

    def _do_login(self):
        """
        Login in the web app to save a session cookie in the cookie jar!
        """
        self.server.Auth.login(self.username, self.password)
