import unittest

from tools.validate_chatplus_brand import validate


class ChatPlusBrandTests(unittest.TestCase):
    def test_launcher_and_brand_resources_are_consistent(self):
        self.assertEqual(len(validate()), 6)


if __name__ == "__main__":
    unittest.main()
