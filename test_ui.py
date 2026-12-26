"""Exercise Streamlit widgets with the same request as the API example."""
import unittest

from streamlit.testing.v1 import AppTest

from app.prediction import estimate


class StreamlitTest(unittest.TestCase):
    def test_estimate_and_optional_measurement(self):
        page = AppTest.from_file("streamlit_app.py", default_timeout=20).run()
        self.assertFalse(page.exception)
        self.assertNotIn("Id", page.multiselect[0].options)
        page.multiselect[0].set_value([]).run()
        self.assertEqual(len(page.number_input), 3)
        for widget, value in zip(page.number_input, [9500, 6, 1972]):
            widget.set_value(value)
        page.button[0].click().run()
        self.assertFalse(page.exception)
        self.assertEqual(page.metric[0].value, "$164,588.15")
        page.multiselect[0].set_value(["GrLivArea"]).run()
        page.number_input[3].set_value(1800)
        page.button[0].click().run()
        self.assertFalse(page.exception)
        value = estimate(dict(LotArea=9500, OverallQual=6, YearBuilt=1972, GrLivArea=1800))
        self.assertEqual(page.metric[0].value, f"${value:,.2f}")
