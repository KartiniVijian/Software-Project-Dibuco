import unittest

from flask import Flask

from app import create_app


class TestExample(unittest.TestCase):
    """
    An example test case with empty test methods for future implementation.
    """

    def test_app_creation(self):
        """
        Test that the Flask app is created successfully and has the expected configuration and blueprints.
        """
        app = create_app()
        self.assertIsInstance(app, Flask, "create_app should return a Flask app instance")
        self.assertIn('main', app.blueprints, "The 'main' blueprint should be registered")

        # Test that the app context works
        with app.app_context():
            self.assertEqual(app.url_map.bind('').match('/'), ('main.index', {}), "Root URL should route to main.index")
