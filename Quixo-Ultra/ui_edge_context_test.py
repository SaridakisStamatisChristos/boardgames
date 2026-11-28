"""Browser context ownership regression for the independent edge contract suite."""
import unittest
from unittest.mock import patch
from playwright.sync_api import sync_playwright, Error
from browser_support import launch
from ui_edge_contracts import exercise_edges

HTML = '<p id="probe">fresh edge page</p>'
PROBE = """() => [{name:'context probe',status:document.querySelector('#probe').textContent==='fresh edge page'&&matchMedia('(prefers-reduced-motion: reduce)').matches?'PASS':'FAIL'}]"""

class EdgeContextTests(unittest.TestCase):
    def test_explicit_and_implicit_contexts_are_isolated_and_cleaned(self):
        with sync_playwright() as p:
            browser = launch(p)
            try:
                for implicit in (True, False):
                    with self.subTest(implicit=implicit):
                        owner = None if implicit else browser.new_context()
                        primary = browser.new_page() if implicit else owner.new_page()
                        try:
                            primary.set_content('<p id="original">unchanged</p>')
                            before = list(browser.contexts)
                            with patch('ui_edge_contracts.JS', PROBE):
                                self.assertEqual(exercise_edges(primary.context.browser, HTML),
                                                 [{'name':'context probe','status':'PASS'}])
                            self.assertEqual(browser.contexts, before)
                            self.assertFalse(primary.is_closed())
                            self.assertEqual(primary.locator('#original').inner_text(), 'unchanged')
                            with patch('ui_edge_contracts.JS', "() => {throw Error('injected failure')}"):
                                with self.assertRaisesRegex(Error, 'injected failure'):
                                    exercise_edges(primary.context.browser, HTML)
                            self.assertEqual(browser.contexts, before)
                            self.assertFalse(primary.is_closed())
                            self.assertEqual(primary.locator('#original').inner_text(), 'unchanged')
                        finally:
                            primary.close()
                            if owner is not None:
                                owner.close()
                self.assertEqual(browser.contexts, [])
            finally:
                browser.close()

if __name__ == '__main__':
    unittest.main()
