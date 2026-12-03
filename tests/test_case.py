import unittest
from unittest.mock import MagicMock

from tcms_api.plugin_helpers import TestCase as TcmsTestCaseDecorator
from tcms_api.plugin_helpers import get_test_case_fields

from . import PluginTestCase


class GivenTestCaseExistsInDatabase(PluginTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.backend.product_id = 42
        cls.backend.rpc = MagicMock()
        cls.backend.rpc.TestCase.filter = MagicMock(return_value=[{"case_id": 34}])
        cls.backend.rpc.TestCase.create = MagicMock()

    def test_when_test_case_get_or_create_then_reuses_it(self):
        test_case, created = self.backend.test_case_get_or_create("Automated test case")
        self.assertEqual(test_case["case_id"], 34)
        self.assertFalse(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with(
            {"summary": "Automated test case", "category__product": 42}
        )
        self.backend.rpc.TestCase.create.assert_not_called()


class GivenTestCaseDoesNotExistInDatabase(PluginTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.backend.rpc = MagicMock()
        cls.backend.rpc.TestCase.filter = MagicMock(return_value=[])
        cls.backend.rpc.TestCase.create = MagicMock(return_value={"case_id": 43})
        cls.backend.product_id = 42
        cls.backend.category_id = 999
        cls.backend.priority_id = 777
        cls.backend.confirmed_id = 666

    def test_when_test_case_get_or_create_then_creates_it(self):
        test_case, created = self.backend.test_case_get_or_create("Automated test case")
        self.assertEqual(test_case["case_id"], 43)
        self.assertTrue(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with(
            {"summary": "Automated test case", "category__product": 42}
        )
        self.backend.rpc.TestCase.create.assert_called_with(
            {
                "summary": "Automated test case",
                "category": 999,
                "priority": 777,
                "case_status": 666,
                "notes": self.backend.created_by_text,
                "is_automated": True,
            }
        )


class TestTcmsTestCaseDecorator(unittest.TestCase):
    def test_fields_are_attached_to_callable(self):
        @TcmsTestCaseDecorator(id=45, summary="Guest can apply a coupon at checkout")
        def test_coupon_guest():
            """This docstring is not used as a summary."""

        self.assertEqual(
            get_test_case_fields(test_coupon_guest),
            {"id": 45, "summary": "Guest can apply a coupon at checkout"},
        )

    def test_fields_are_returned_for_dicts_and_empty_for_none(self):
        self.assertEqual(get_test_case_fields({"id": 1}), {"id": 1})
        self.assertEqual(get_test_case_fields(None), {})


class GivenDecoratedTestCaseExistsInDatabase(PluginTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.backend.product_id = 42
        cls.backend.rpc = MagicMock()
        cls.backend.rpc.TestCase.filter = MagicMock(
            return_value=[{"id": 45, "summary": "test_coupon_guest"}]
        )
        cls.backend.rpc.TestCase.create = MagicMock()

    def setUp(self):
        self.backend.rpc.reset_mock()

    def test_when_id_is_specified_then_reuses_case_by_id(self):
        @TcmsTestCaseDecorator(id=45)
        def test_coupon_guest():
            pass

        test_case, created = self.backend.test_case_get_or_create(
            "test_coupon_guest", test_case_data=test_coupon_guest
        )

        self.assertEqual(test_case["id"], 45)
        self.assertFalse(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with({"id": 45})
        self.backend.rpc.TestCase.create.assert_not_called()

    def test_when_decorator_supplies_fields_then_uses_them_in_filter(self):
        @TcmsTestCaseDecorator(id=45, summary="Guest can apply a coupon at checkout")
        def test_renamed_by_a_healer():
            pass

        test_case, created = self.backend.test_case_get_or_create(
            test_case_data=test_renamed_by_a_healer
        )

        self.assertEqual(test_case["id"], 45)
        self.assertFalse(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with(
            {"id": 45, "summary": "Guest can apply a coupon at checkout"}
        )
        self.backend.rpc.TestCase.create.assert_not_called()

    def test_when_decorator_supplies_only_summary_then_uses_it_in_filter(self):
        @TcmsTestCaseDecorator(summary="Guest can apply a coupon at checkout")
        def test_coupon_guest():
            pass

        test_case, created = self.backend.test_case_get_or_create(
            "test_coupon_guest", test_case_data=test_coupon_guest
        )

        self.assertEqual(test_case["id"], 45)
        self.assertFalse(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with(
            {"summary": "Guest can apply a coupon at checkout"}
        )
        self.backend.rpc.TestCase.create.assert_not_called()


class GivenDecoratedTestCaseDoesNotExistInDatabase(PluginTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.backend.product_id = 42
        cls.backend.category_id = 999
        cls.backend.priority_id = 777
        cls.backend.confirmed_id = 666
        cls.backend.rpc = MagicMock()
        cls.backend.rpc.TestCase.filter = MagicMock(return_value=[])
        cls.backend.rpc.TestCase.create = MagicMock(return_value={"id": 43})

    def test_when_test_case_is_not_found_then_creates_it(self):
        @TcmsTestCaseDecorator(
            id=45, summary="Guest can apply a coupon at checkout", priority=1
        )
        def test_coupon_guest():
            pass

        test_case, created = self.backend.test_case_get_or_create(
            test_case_data=test_coupon_guest
        )

        self.assertEqual(test_case["id"], 43)
        self.assertTrue(created)
        self.backend.rpc.TestCase.filter.assert_called_once_with(
            {
                "id": 45,
                "summary": "Guest can apply a coupon at checkout",
                "priority": 1,
            }
        )
        self.backend.rpc.TestCase.create.assert_called_once_with(
            {
                "summary": "Guest can apply a coupon at checkout",
                "category": 999,
                "priority": 1,
                "case_status": 666,
                "notes": self.backend.created_by_text,
                "is_automated": True,
            }
        )
