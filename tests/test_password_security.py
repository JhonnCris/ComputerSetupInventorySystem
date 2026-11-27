import sys
import types
import unittest


# The password helpers are standard-library code. Stub PyMySQL so these tests
# can run without a database server or the optional application dependencies.
pymysql = types.ModuleType("pymysql")
pymysql.Error = Exception
pymysql.cursors = types.SimpleNamespace(DictCursor=object, Cursor=object)
sys.modules.setdefault("pymysql", pymysql)
sys.modules.setdefault("pymysql.cursors", pymysql.cursors)

from backend.models import hash_password, verify_password


class PasswordSecurityTests(unittest.TestCase):
    def test_hash_is_salted_and_verifiable(self):
        first = hash_password("correct horse battery staple")
        second = hash_password("correct horse battery staple")

        self.assertNotEqual(first, second)
        self.assertTrue(verify_password("correct horse battery staple", first)[0])
        self.assertFalse(verify_password("incorrect", first)[0])

    def test_legacy_passwords_are_only_accepted_for_migration(self):
        self.assertEqual(verify_password("legacy-password", "legacy-password"), (True, True))
        self.assertEqual(verify_password("incorrect", "legacy-password"), (False, True))


if __name__ == "__main__":
    unittest.main()
