from xml.etree import ElementTree

import pytest

from app import app

SITE = app.config["SITE_URL"]


@pytest.fixture
def client():
    return app.test_client()


def test_robots_points_to_sitemap(client):
    res = client.get("/robots.txt")
    assert res.mimetype == "text/plain"
    assert f"Sitemap: {SITE}/sitemap.xml" in res.text


def test_every_sitemap_url_loads_and_names_itself(client):
    res = client.get("/sitemap.xml")
    assert res.mimetype == "application/xml"
    urls = [el.text for el in ElementTree.fromstring(res.data).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert len(urls) > 4
    for url in urls:
        page = client.get(url.removeprefix(SITE))
        assert page.status_code == 200
        assert f'<link rel="canonical" href="{url}">' in page.text
        assert 'property="og:image"' in page.text
        assert "noindex" not in page.text


def test_llms_txt(client):
    res = client.get("/llms.txt")
    assert res.mimetype == "text/plain"
    assert res.text.startswith("# ScholarFinder India")
    assert "&#39;" not in res.text and "&amp;" not in res.text


@pytest.mark.parametrize("path", ["/partner-portal", "/tracker"])
def test_private_pages_are_not_indexed(client, path):
    assert 'content="noindex"' in client.get(path).text
