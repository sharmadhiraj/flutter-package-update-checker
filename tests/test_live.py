import pytest
import requests

from flutter_package_update_checker.checker import fetch_package

pytestmark = pytest.mark.live


def test_pub_dev_returns_latest_version():
    package = fetch_package(requests.Session(), "http")
    assert package["latest"]["version"]
