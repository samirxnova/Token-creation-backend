import logging
from django.conf import settings
from eth_account import Account
from web3 import Web3


logger = logging.getLogger(__name__)
logger_info = logging.getLogger("info")
logger_error = logging.getLogger("error")

w3 = Web3(Web3.HTTPProvider(settings.ZG_TESTNET_URL))

def create_wallet():
    """
    Create a new Ethereum wallet.
    """
    account = Account.create()
    keys = {
        "wallet_address": account.address,
        "private_key": account.key.hex(),
    }
    return keys


def import_wallet(private_key):
    """
    Import an existing Ethereum wallet using the private key.
    """
    return Account.from_key(private_key).address


def check_balance(address):
    """
    Check the Ether balance of an Ethereum wallet address.
    """
    balance = w3.eth.get_balance(address)
    return w3.from_wei(balance, "ether")


def transfer_token(private_key, wallet_address, receiver_address, amount):
    """
    Transfer Ether from one wallet to another.

    Raises:
        ValueError: If there are insufficient funds to cover the transfer and gas fees.
    """
    balance = check_balance(wallet_address)
    gas_price = w3.eth.gas_price
    gas_limit = 21000

    if amount == balance:
        gas_cost = gas_price * gas_limit
        value = w3.to_wei(balance, "ether") - gas_cost
        if value < 0:
            raise ValueError("Insufficient funds to cover gas fees.")
    else:
        value = w3.to_wei(amount, "ether")
        if balance < amount:
            raise ValueError(
                f"Insufficient funds as available balance is {balance} ETH, but {amount} ETH was requested."
            )

    nonce = w3.eth.get_transaction_count(wallet_address)
    logger_info.info(f"transfer token nonce for {wallet_address} : {nonce}")
    transaction = {
        "nonce": nonce,
        "to": receiver_address,
        "value": value,
        "gasPrice": gas_price,
        "gas": gas_limit,
    }
    logger_info.info(f"Transfering {amount} eth to {receiver_address}")
    signed_transaction = w3.eth.account.sign_transaction(transaction, private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_transaction.rawTransaction)
    logger_info.info(f"Transfered {amount} eth to {receiver_address}")
    return tx_hash.hex()
