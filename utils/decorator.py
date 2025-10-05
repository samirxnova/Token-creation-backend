import logging

logger = logging.getLogger(__name__)
logger_info = logging.getLogger("info")
logger_error = logging.getLogger("error")


def handle_value_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            logger_error.error(f"On calling {func.__name__}: {str(e)}")
            if "insufficient funds for gas * price + value" in str(e):
                raise ValueError(
                    "Insufficient funds. Please ensure you have enough ETH to cover the transaction amount and gas fees."
                )
            elif "replacement transaction underpriced" in str(e):
                raise ValueError(
                    "Replacement transaction underpriced. Kindly try again after some time."
                )
            raise ValueError(str(e))

    return wrapper
