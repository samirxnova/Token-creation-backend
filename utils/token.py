import logging
import json
import requests
from django.conf import settings
from eth_utils import to_checksum_address
from web3 import Web3

from .decorator import handle_value_error
from .exceptions import CustomException

logger = logging.getLogger(__name__)
logger_info = logging.getLogger("info")
logger_error = logging.getLogger("error")

w3 = Web3(Web3.HTTPProvider(settings.ZG_TESTNET_URL))


@handle_value_error
def create_standard_token(private_key, name, symbol, decimals, total_supply):
    """
    name = "MyToken"
    symbol = "MTK"
    decimals = 18
    total_supply = Web3.to_wei(0.00000001, "ether")
    """
    wallet_address = w3.eth.account.from_key(private_key).address
    contract_abi = json.loads(
        """[{"inputs":[{"internalType":"address","name":"owner","type":"address"},{"internalType":"address","name":"_feeReceiver","type":"address"},{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"tokenAddress","type":"address"},{"indexed":true,"internalType":"address","name":"creator","type":"address"},{"indexed":false,"internalType":"string","name":"tokenType","type":"string"}],"name":"TokenCreated","type":"event"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint8","name":"decimals_","type":"uint8"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"}],"name":"createStandardToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[],"name":"feeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"getManagedTokens","outputs":[{"internalType":"address[]","name":"","type":"address[]"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"uint256","name":"","type":"uint256"}],"name":"managedTokens","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"serviceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"_feereceiver","type":"address"}],"name":"setFeeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"name":"setServiceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"}]"""
    )
    contract_address = to_checksum_address(settings.STANDARD_ETH_CONTRACT)
    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    total_supply = Web3.to_wei(total_supply, "ether")
    transaction = contract.functions.createStandardToken(
        name, symbol, decimals, total_supply
    ).build_transaction(
        {
            "from": wallet_address,
            "value": 10,
            "gas": 1000000,
            "gasPrice": w3.to_wei("20", "gwei"),
            "nonce": w3.eth.get_transaction_count(wallet_address),
        }
    )

    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


@handle_value_error
def create_basic_token(
    private_key, name, symbol, total_supply, router, buy_fee, sell_fee, marketing_wallet
):
    """
    name="BasicToken"
    symbol="BTK"
    total_supply=Web3.to_wei(0.00001, "ether")
    router="0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506"
    buy_fee=5
    sell_fee=5
    marketing_wallet="0x5969Ad5Abb6D9f1A0336579AD094828d4c3D3140"
    """
    contract_abi = json.loads(
        """[{"inputs":[{"internalType":"address","name":"_owner","type":"address"},{"internalType":"address","name":"_feeReceiver","type":"address"},{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"tokenAddress","type":"address"},{"indexed":true,"internalType":"address","name":"creator","type":"address"},{"indexed":false,"internalType":"string","name":"tokenType","type":"string"}],"name":"TokenCreated","type":"event"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"uint256","name":"buyFee_","type":"uint256"},{"internalType":"uint256","name":"sellFee_","type":"uint256"},{"internalType":"address","name":"marketingWallet_","type":"address"}],"name":"createBasicToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"address","name":"teamAddr_","type":"address"},{"internalType":"uint16","name":"reflFee_","type":"uint16"},{"internalType":"uint16","name":"liqFee_","type":"uint16"},{"internalType":"uint16","name":"teamFee_","type":"uint16"}],"name":"createLiquidityToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[],"name":"feeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"getTokens","outputs":[{"internalType":"address[]","name":"","type":"address[]"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"serviceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"_feeReceiver","type":"address"}],"name":"setFeeReceiver","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"name":"setServiceFee","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"","type":"uint256"}],"name":"tokens","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"}]"""
    )
    contract_address = to_checksum_address(settings.BASIC_ETH_CONTRACT)
    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    wallet_address = w3.eth.account.from_key(private_key).address
    router = to_checksum_address(router)
    marketing_wallet = to_checksum_address(marketing_wallet)
    total_supply = Web3.to_wei(total_supply, "ether")
    transaction = contract.functions.createBasicToken(
        name, symbol, total_supply, router, buy_fee, sell_fee, marketing_wallet
    ).build_transaction(
        {
            "from": wallet_address,
            "value": 10,
            "gas": 5373820,
            "gasPrice": w3.to_wei("20", "gwei"),
            "nonce": w3.eth.get_transaction_count(wallet_address),
        }
    )
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


@handle_value_error
def create_liquidity_token(
    private_key,
    name,
    symbol,
    total_supply,
    router,
    team_addr,
    refl_fee,
    liq_fee,
    team_fee,
):
    """
    name="LiquidityToken"
    symbol="LTK"
    total_supply=Web3.to_wei(1000000, "ether"),
    router="0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506"
    team_addr="0xD268E84663888D753d55EEFF91D182E547798608"
    refl_fee=5
    liq_fee=5
    team_fee=5
    """
    wallet_address = w3.eth.account.from_key(private_key).address
    contract_abi = json.loads(
        """[{"inputs":[{"internalType":"address","name":"_owner","type":"address"},{"internalType":"address","name":"_feeReceiver","type":"address"},{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"stateMutability":"nonpayable","type":"constructor"},{"inputs":[{"internalType":"address","name":"owner","type":"address"}],"name":"OwnableInvalidOwner","type":"error"},{"inputs":[{"internalType":"address","name":"account","type":"address"}],"name":"OwnableUnauthorizedAccount","type":"error"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"previousOwner","type":"address"},{"indexed":true,"internalType":"address","name":"newOwner","type":"address"}],"name":"OwnershipTransferred","type":"event"},{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"tokenAddress","type":"address"},{"indexed":true,"internalType":"address","name":"creator","type":"address"},{"indexed":false,"internalType":"string","name":"tokenType","type":"string"}],"name":"TokenCreated","type":"event"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"uint256","name":"buyFee_","type":"uint256"},{"internalType":"uint256","name":"sellFee_","type":"uint256"},{"internalType":"address","name":"marketingWallet_","type":"address"}],"name":"createBasicToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[{"internalType":"string","name":"name_","type":"string"},{"internalType":"string","name":"symbol_","type":"string"},{"internalType":"uint256","name":"totalSupply_","type":"uint256"},{"internalType":"address","name":"router_","type":"address"},{"internalType":"address","name":"teamAddr_","type":"address"},{"internalType":"uint16","name":"reflFee_","type":"uint16"},{"internalType":"uint16","name":"liqFee_","type":"uint16"},{"internalType":"uint16","name":"teamFee_","type":"uint16"}],"name":"createLiquidityToken","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"payable","type":"function"},{"inputs":[],"name":"feeReceiver","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"getTokens","outputs":[{"internalType":"address[]","name":"","type":"address[]"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"owner","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"renounceOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[],"name":"serviceFee","outputs":[{"internalType":"uint256","name":"","type":"uint256"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"_feeReceiver","type":"address"}],"name":"setFeeReceiver","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"_serviceFee","type":"uint256"}],"name":"setServiceFee","outputs":[],"stateMutability":"nonpayable","type":"function"},{"inputs":[{"internalType":"uint256","name":"","type":"uint256"}],"name":"tokens","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[{"internalType":"address","name":"newOwner","type":"address"}],"name":"transferOwnership","outputs":[],"stateMutability":"nonpayable","type":"function"}]"""
    )
    contract_address = to_checksum_address(settings.LIQUIDITY_ETH_CONTRACT)
    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    team_addr = to_checksum_address(team_addr)
    total_supply = Web3.to_wei(total_supply, "ether")
    transaction = contract.functions.createLiquidityToken(
        name, symbol, total_supply, router, team_addr, refl_fee, liq_fee, team_fee
    ).build_transaction(
        {
            "from": wallet_address,
            "value": 10,
            "gas": 6037382,
            "gasPrice": w3.to_wei("20", "gwei"),
            "nonce": w3.eth.get_transaction_count(wallet_address),
        }
    )
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


def create_solana_token(data):
    url = f"{settings.SOLANA_TOKEN_ENDPOINT}/create-token"
    response = requests.post(url, json=data)
    data = response.json()
    if response.status_code == 200:
        return data["ipfsHash"]
    message = data.get("error", "Error in creating token.")
    raise CustomException(message=message)
