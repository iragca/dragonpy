from unittest.mock import Mock, call, patch

from dragonpy.account import User
from dragonpy.data.account import Fund, Stock


def test_user_logged_in():
    with patch.object(User, "_login_totp") as login_user:
        User("dev@mail.com", password="jahsdf701234", totp="123467")

        login_user.assert_called_once_with(
            "dev@mail.com", "jahsdf701234", "123467"
        )


def test_login_totp_calls_services_in_order_and_updates_auth_header():
    headers = {}
    header_update = Mock(side_effect=headers.update)

    user = User.__new__(User)
    user._dpy = Mock()
    user._dpy._client.headers.update = header_update
    user._dpy.authorization.get_anonymous_session.return_value = "anon-token"
    user._dpy.authorization.login.return_value = {"loginToken": "login-token"}
    user._dpy.clients.verify_totp.return_value = {"token": "totp-token"}

    events = Mock()
    events.attach_mock(
        user._dpy.authorization.get_anonymous_session,
        "get_anonymous_session",
    )
    events.attach_mock(header_update, "update_header")
    events.attach_mock(user._dpy.authorization.login, "login")
    events.attach_mock(user._dpy.clients.verify_totp, "verify_totp")

    user._login_totp("dev@mail.com", "password", "123456")

    assert events.mock_calls == [
        call.get_anonymous_session(),
        call.update_header({"Authorization": "Bearer anon-token"}),
        call.login("dev@mail.com", "password"),
        call.update_header({"Authorization": "Bearer login-token"}),
        call.verify_totp("dev@mail.com", "123456"),
        call.update_header({"Authorization": "Bearer totp-token"}),
    ]
    assert headers == {"Authorization": "Bearer totp-token"}


def test_accounts_with_metrics_strips_default_prefix():
    accounts = [
        {"accountCode": "default:ACC1"},
        {"accountCode": "ACC2"},
    ]
    with_metrics = [
        [{"accountCode": "ACC1", "balance": 100}],
        [{"accountCode": "ACC2", "balance": 200}],
    ]

    user = User.__new__(User)
    user._dpy = Mock()
    get_accounts = user._dpy.client_profile.get_client_accounts
    get_accounts.side_effect = [accounts, *with_metrics]

    result = user._accounts_with_metrics()

    assert result == [with_metrics[0][0], with_metrics[1][0]]
    assert get_accounts.call_args_list == [
        call(),
        call(isShowMetrics=True, accountCode="ACC1"),
        call(isShowMetrics=True, accountCode="ACC2"),
    ]


def test_stocks_empty_when_no_accounts_with_metrics():
    user = User.__new__(User)
    user._accounts_with_metrics = Mock(return_value=[])

    assert user.stocks == []


def test_stocks_translates_positions_and_skips_empty_metrics():
    accounts = [
        {
            "dxAccountMetrics": {
                "metrics": [
                    {
                        "positions": [
                            {
                                "symbol": "ACEN",
                                "averagePrice": 5.0,
                                "quantity": 100,
                                "rate": 1.2,
                                "marketValue": 600.0,
                                "grossAmount": 500.0,
                                "percentGainLoss": 20.0,
                            }
                        ]
                    }
                ]
            }
        },
        {"dxAccountMetrics": {"metrics": []}},
    ]
    user = User.__new__(User)
    user._accounts_with_metrics = Mock(return_value=accounts)

    assert user.stocks == [
        Stock(
            symbol="ACEN",
            average_price=5.0,
            quantity=100,
            rate=1.2,
            market_value=600.0,
            gross_amount=500.0,
            pct_gain_loss=20.0,
        )
    ]


def test_funds_empty_when_no_client_accounts():
    user = User.__new__(User)
    user._dpy = Mock()
    user._dpy.client_profile.get_client_accounts.return_value = []

    assert user.funds == []
    user._dpy.funds.get_fund_position_page_list.assert_not_called()


def test_funds_translates_fund_positions():
    user = User.__new__(User)
    user._dpy = Mock()
    user._dpy.client_profile.get_client_accounts.return_value = [
        {"accountCode": "ACC1"},
        {"accountCode": "ACC2"},
    ]
    user._dpy.funds.get_fund_position_page_list.side_effect = [
        {
            "fundPositionList": [
                {
                    "fundCode": "FUND1",
                    "fundName": "Fund One",
                    "fundId": 1,
                    "unit": 10.5,
                    "avgPrice": 100.0,
                    "grossAmount": 1050.0,
                    "currentNAVPU": 110.0,
                    "marketValue": 1155.0,
                }
            ]
        },
        {},
    ]

    assert user.funds == [
        Fund(
            code="FUND1",
            name="Fund One",
            id=1,
            unit=10.5,
            average_price=100.0,
            gross_amount=1050.0,
            current_navpu=110.0,
            market_value=1155.0,
        )
    ]
    assert user._dpy.funds.get_fund_position_page_list.call_args_list == [
        call("ACC1"),
        call("ACC2"),
    ]
