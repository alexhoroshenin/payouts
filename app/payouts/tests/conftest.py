import pytest

from payouts.models import Payout, PayoutStatus, Currency


@pytest.fixture
def payout(user, db):
    return Payout.objects.create(
        owner=user,
        amount="100.50",
        currency=Currency.RUB,
        recipient_details="Счёт 123",
        status=PayoutStatus.CREATED,
        description="Тестовая заявка",
    )


@pytest.fixture
def payouts_list(user, db):
    return [
        Payout.objects.create(
            owner=user,
            amount="100.00",
            currency=Currency.RUB,
            recipient_details="Счёт 1",
            status=PayoutStatus.CREATED,
        ),
        Payout.objects.create(
            owner=user,
            amount="200.00",
            currency=Currency.USD,
            recipient_details="Счёт 2",
            status=PayoutStatus.PROCESSING,
        ),
        Payout.objects.create(
            owner=user,
            amount="50.00",
            currency=Currency.EUR,
            recipient_details="Счёт 3",
            status=PayoutStatus.COMPLETED,
        ),
    ]


@pytest.fixture
def payout_check_fail(user, db):
    return Payout.objects.create(
        owner=user,
        amount="50.00",
        currency=Currency.RUB,
        recipient_details="raise_exception_check",
        status=PayoutStatus.CREATED,
    )


@pytest.fixture
def payout_process_fail(user, db):
    return Payout.objects.create(
        owner=user,
        amount="50.00",
        currency=Currency.RUB,
        recipient_details="raise_exception_process",
        status=PayoutStatus.CREATED,
    )
