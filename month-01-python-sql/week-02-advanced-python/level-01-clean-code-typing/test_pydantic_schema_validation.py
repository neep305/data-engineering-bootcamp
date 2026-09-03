import importlib.util
import unittest
from pathlib import Path

from pydantic import ValidationError


MODULE_PATH = Path(__file__).with_name("02_pydantic_schema_validation.py")
SPEC = importlib.util.spec_from_file_location("pydantic_schema_validation", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
UserRegistrationModel = MODULE.UserRegistrationModel


class UserRegistrationModelTest(unittest.TestCase):
    def test_model_parses_and_normalizes_valid_payload(self):
        user = UserRegistrationModel(
            user_id="U101",
            email="valid.user@example.com",
            age="28",
            signup_channel="mobile_app",
        )

        self.assertEqual(user.age, 28)
        self.assertEqual(user.signup_channel, "MOBILE_APP")
        self.assertIsNotNone(user.created_at)

    def test_model_rejects_invalid_email(self):
        with self.assertRaises(ValidationError):
            UserRegistrationModel(
                user_id="U102",
                email="invalid_email_at_domain",
                age=24,
                signup_channel="web",
                created_at="2026-09-02T00:00:00",
            )

    def test_model_rejects_age_outside_allowed_range(self):
        with self.assertRaises(ValidationError):
            UserRegistrationModel(
                user_id="U103",
                email="child@kids.com",
                age="10",
                signup_channel="web",
                created_at="2026-09-02T00:00:00",
            )


if __name__ == "__main__":
    unittest.main()