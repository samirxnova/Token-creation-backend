import base58
import logging
import requests
from solana.rpc.api import Client
from solana.rpc.types import TxOpts
from solana.transaction import Transaction
from solders.pubkey import Pubkey
from solders.keypair import Keypair
from solders.system_program import TransferParams, transfer
from base58 import b58decode

from django.conf import settings

logger = logging.getLogger(__name__)
logger_info = logging.getLogger("info")
logger_error = logging.getLogger("error")


solana_client = Client(settings.SOLANA_PROVIDER_URL)


def create_solana_wallet():
    """
    Create a new Solana wallet.
    """
    account = Keypair()
    private_key = base58.b58encode(
        account.secret() + base58.b58decode(str(account.pubkey()))
    ).decode("utf-8")
    keys = {"wallet_address": str(account.pubkey()), "private_key": private_key}
    return keys


def import_solana_wallet(private_key):
    """
    Import an existing Solana wallet using the private key.
    """
    # Decode the private key from Base58
    secret_key_bytes = b58decode(private_key)

    # Create the Keypair from the secret key
    keypair = Keypair.from_bytes(secret_key_bytes)

    # Return the public key as a string
    return str(keypair.pubkey())


def check_solana_balance(wallet_address):
    """
    Check the SOL balance of a Solana wallet address.
    """
    try:
        # Convert the wallet address to a Pubkey object
        pubkey = Pubkey.from_string(wallet_address)
        # Get the balance
        response = solana_client.get_balance(pubkey)
        # Access the balance directly from the response object
        balance = response.value / 1e9  # Convert lamports to SOL
        return balance
    except Exception as e:
        logger_error.error(f"An error occurred: {e}")
        return 0


def transfer_sol(
    private_key: bytes, wallet_address: str, receiver_address: str, amount: float
):
    """
    Transfer SOL from one wallet to another.

    Args:
        private_key (bytes): The private key of the sender's wallet.
        wallet_address (str): The sender's wallet address.
        receiver_address (str): The recipient's wallet address.
        amount (float): The amount of SOL to transfer.

    Raises:
        ValueError: If there are insufficient funds to cover the transfer and fees.
    """
    sender_keypair = Keypair.from_base58_string(private_key)
    sender_pubkey = Pubkey.from_string(wallet_address)
    receiver_pubkey = Pubkey.from_string(receiver_address)

    sender_balance = solana_client.get_balance(sender_pubkey).value / 1e9
    if sender_balance < amount:
        raise ValueError(
            f"Insufficient funds. Available: {sender_balance} SOL, required: {amount} SOL"
        )

    txn = Transaction()
    txn.add(
        transfer(
            TransferParams(
                from_pubkey=sender_pubkey,
                to_pubkey=receiver_pubkey,
                lamports=int(amount * 1e9),
            )
        )
    )

    transaction_signature = solana_client.send_transaction(
        txn, sender_keypair, opts=TxOpts(skip_confirmation=False)
    )
    return str(transaction_signature.value)


def revoke_authority(token_address, user_private_key, authority_type):
    if authority_type == "mint":
        url = f"{settings.SOLANA_TOKEN_ENDPOINT}/revoke-mint-authority"
    elif authority_type == "freeze":
        url = f"{settings.SOLANA_TOKEN_ENDPOINT}/revoke-freeze-authority"
    data = {"tokenAddress": token_address, "userPrivateKey": user_private_key}
    try:
        response = requests.post(url, json=data)
        response.raise_for_status()
        print("Freeze authority revoked successfully:", response.json())
    except requests.exceptions.HTTPError as errh:
        print("Http Error:", errh)
    except requests.exceptions.ConnectionError as errc:
        print("Error Connecting:", errc)
    except requests.exceptions.Timeout as errt:
        print("Timeout Error:", errt)
    except requests.exceptions.RequestException as err:
        print("Error:", err)
    except Exception as e:
        print("An error occurred:", e)
