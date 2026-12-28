import pytest
from payment_service import process_payment


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.called_with = None

    def charge(self, payment_id):
        self.called_with = payment_id
        return self.result


def test_process_payment_returns_charge_result():
    gateway = FakeGateway("success")
    result = process_payment(gateway, "pay_123")
    assert result == "success"
    assert gateway.called_with == "pay_123"


import pytest
from payment_service import process_payment


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.called_with = None

    def charge(self, payment_id):
        self.called_with = payment_id
        return self.result


def test_process_payment_returns_dictionary_result():
    gateway = FakeGateway({"status": "paid", "amount": 100})
    result = process_payment(gateway, "pay_999")
    assert result == {"status": "paid", "amount": 100}
    assert gateway.called_with == "pay_999"


import pytest
from payment_service import process_payment


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.called_with = None

    def charge(self, payment_id):
        self.called_with = payment_id
        return self.result


def test_process_payment_with_empty_payment_id():
    gateway = FakeGateway("charged")
    result = process_payment(gateway, "")
    assert result == "charged"
    assert gateway.called_with == ""


import pytest
from payment_service import process_payment


def test_process_payment_with_none_gateway_raises_attribute_error():
    with pytest.raises(AttributeError):
        process_payment(None, "pay_123")


import pytest
from payment_service import process_payment


class FakeGateway:
    def charge(self, payment_id):
        return None


def test_process_payment_charge_returns_none():
    gateway = FakeGateway()
    result = process_payment(gateway, "pay_456")
    assert result is None

