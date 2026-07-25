# coding=utf-8
from unittest import TestCase

from lxml import etree

from prodtools.reports import validation_status
from prodtools.utils.xml_utils import node_xml_content
from prodtools.validations.ref_validations import element_in_mixed_citation


def _ref(url):
    """<ref> cujo mixed-citation contem o ext-link com a URL informada"""
    escaped = url.replace("&", "&amp;")
    return etree.fromstring(
        '<ref xmlns:xlink="http://www.w3.org/1999/xlink"><mixed-citation>'
        'Disponivel em: <ext-link ext-link-type="uri" xlink:href="{0}">{0}'
        '</ext-link>.</mixed-citation></ref>'.format(escaped)
    )


class TestElementInMixedCitation(TestCase):

    def _validate(self, url):
        ref = _ref(url)
        return element_in_mixed_citation(
            'ext-link',
            node_xml_content(ref.find('.//ext-link')),
            node_xml_content(ref.find('mixed-citation')),
        )

    def test_url_without_entities_is_found(self):
        self.assertEqual(self._validate('https://example.org/a.pdf'), [])

    def test_url_with_query_string_is_found(self):
        """A URL esta no mixed-citation: `&amp;` e `&` sao o mesmo texto"""
        self.assertEqual(self._validate('https://example.org/b.php?a=1&b=2'), [])

    def test_absent_content_is_reported(self):
        ref = _ref('https://example.org/a.pdf')
        result = element_in_mixed_citation(
            'ext-link',
            'https://example.org/outra-url.pdf',
            node_xml_content(ref.find('mixed-citation')),
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0], 'ext-link')
        self.assertEqual(result[0][1], validation_status.STATUS_ERROR)
