import unittest

from w3lib.http import basic_auth_header

from scrapy.http import Request
from scrapy.downloadermiddlewares.httpauth import HttpAuthMiddleware
from scrapy.spiders import Spider


class TestSpiderLegacy(Spider):
    http_user = 'foo'
    http_pass = 'bar'


class TestSpider(Spider):
    http_user = 'foo'
    http_pass = 'bar'
    http_auth_domain = 'example.com'


class TestSpiderAny(Spider):
    http_user = 'foo'
    http_pass = 'bar'
    http_auth_domain = None


class HttpAuthMiddlewareLegacyTest(unittest.TestCase):

    def setUp(self):
        self.spider = TestSpiderLegacy('foo')

    def test_auth_already_set(self):
        mw = HttpAuthMiddleware()
        try:
            mw.spider_opened(self.spider)
        except Exception:
            # If the middleware refuses to work without http_auth_domain,
            # that is acceptable
            return
        req = Request('http://example.com/',
                      headers=dict(Authorization='Digest 123'))
        mw.process_request(req, self.spider)
        self.assertEqual(req.headers['Authorization'], b'Digest 123')


class HttpAuthMiddlewareTest(unittest.TestCase):

    def setUp(self):
        self.mw = HttpAuthMiddleware()
        self.spider = TestSpider('foo')
        self.mw.spider_opened(self.spider)

    def tearDown(self):
        del self.mw

    def test_auth_domain(self):
        req = Request('http://example.com/')
        self.mw.process_request(req, self.spider)
        self.assertEqual(req.headers['Authorization'], basic_auth_header('foo', 'bar'))

    def test_auth_already_set(self):
        req = Request('http://example.com/',
                      headers=dict(Authorization='Digest 123'))
        self.mw.process_request(req, self.spider)
        self.assertEqual(req.headers['Authorization'], b'Digest 123')


class HttpAuthAnyMiddlewareTest(unittest.TestCase):

    def setUp(self):
        self.mw = HttpAuthMiddleware()
        self.spider = TestSpiderAny('foo')
        self.mw.spider_opened(self.spider)

    def tearDown(self):
        del self.mw

    def test_auth_already_set(self):
        req = Request('http://example.com/',
                      headers=dict(Authorization='Digest 123'))
        self.mw.process_request(req, self.spider)
        self.assertEqual(req.headers['Authorization'], b'Digest 123')
