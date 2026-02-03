import exolve_clients.helpers.telegram_sender as telegram_sender
import pytest
from exolve_clients.helpers.addopt_parser import parse_add_option_testit_and_telegram_id


def pytest_addoption(parser):
    parse_add_option_testit_and_telegram_id(parser)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    service_name = "MASS API"
    text = telegram_sender.get_text_results_autotest(session, service_name=service_name)
    terminal_reporter = session.config.pluginmanager.get_plugin('terminalreporter')
    if session.config.option.telegram_token and not hasattr(terminal_reporter.config, 'workerinput'):
        telegram_uri = f'https://api.telegram.org/bot{session.config.option.telegram_token}'
        telegram_sender.send_notify_telegram(
            telegram_uri=telegram_uri,
            chat_id=session.config.option.telegram_id,
            text=text,
            message_thread_id=session.config.option.message_thread_id,
        )
