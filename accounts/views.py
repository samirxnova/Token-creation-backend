import json
import logging
import requests
from decimal import Decimal
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TelegramUser, UserWallet, DefaultWallet
from .serializers import (
    CreateWalletSerializer,
    UserWalletSeriallizer,
    ImportWalletSerializer,
    DefaultWalletSerializer,
    TransferTokenSerializer,
    StandardTokenSerializer,
    BasicTokenSerializer,
    LiquidityTokenSerializer,
    SolanaTokenSerializer,
)
from base.constants import (
    TELEGRAM_USER_MESSAGE,
    DEFAULT_WALLET_MESSAGE,
    INVALID_USER,
    ETH_DEFAULT_WALLET,
)
from base.views import HandleException
from utils.encryption import encrypt_text, decrypt_text
from utils.solana import (
    create_solana_wallet,
    import_solana_wallet,
    revoke_authority,
    transfer_sol,
)
from utils.w3 import create_wallet, import_wallet, transfer_token
from utils.token import (
    create_standard_token,
    create_liquidity_token,
    create_basic_token,
    create_solana_token,
)


# Configure logging
logger = logging.getLogger(__name__)
logger_info = logging.getLogger("info")
logger_error = logging.getLogger("error")


# Create your views here.


class CreateWallet(HandleException, APIView):
    """
    API view to create a new wallet for a Telegram user.

    Methods:
        post: Handles the creation of a new wallet.
    """

    def post(self, request):
        logger_info.info("Request recieved for create wallet API.")
        """
        Creates a new wallet for a Telegram user.
        """
        data = request.data
        serializer = CreateWalletSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        wallet_name = serializer.validated_data["wallet_name"]
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        logger_info.info(
            f"Received data for creating wallet: {wallet_name}, {telegram_user_id}"
        )
        telegram_user = TelegramUser.objects.filter(
            telegram_user_id=telegram_user_id
        ).first()
        if not telegram_user:
            logger_info.info(
                f"Creating new user with telegram user id {telegram_user_id}"
            )
            telegram_user = TelegramUser(telegram_user_id=telegram_user_id)
            telegram_user.save()
        wallet = create_wallet()
        UserWallet.objects.create(
            telegram_user=telegram_user,
            wallet_name=wallet_name,
            wallet_address=wallet["wallet_address"],
            private_key=encrypt_text(wallet["private_key"]),
            wallet_type="ethereum",
        )
        logger_info.info(
            f"Wallet created for user {telegram_user_id}: {wallet['wallet_address']}"
        )
        return Response(
            {
                "status": True,
                "message": "Wallet created successfully.",
                "data": wallet,
            },
            status=status.HTTP_201_CREATED,
        )


class ImportWallet(HandleException, APIView):
    """
    API view to import an existing wallet for a Telegram user.

    Methods:
        post: Handles the import of an existing wallet (from other sources i.e. Metamask etc.).
    """

    def post(self, request):
        logger_info.info("Request recieved for import wallet API.")
        """
        Imports an existing wallet for a Telegram user.
        """
        data = request.data
        serializer = ImportWalletSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        private_key = serializer.validated_data["private_key"]
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        wallet_name = serializer.validated_data.get("wallet_name", None)
        logger_info.info(f"Importing wallet for user {telegram_user_id}")
        telegram_user = TelegramUser.objects.filter(
            telegram_user_id=telegram_user_id
        ).first()
        if not telegram_user:
            logger_info.info(
                f"Creating new user with telegram user id {telegram_user_id}"
            )
            telegram_user = TelegramUser(telegram_user_id=telegram_user_id)
            telegram_user.save()
        wallet = import_wallet(private_key)
        if not wallet_name:
            logger_info.info(f"Creating wallet name for user {telegram_user_id}")
            count = telegram_user.user_wallet.all().count()
            wallet_name = f"Account {count + 1}"

        if UserWallet.objects.filter(wallet_address=wallet).exists():
            logger_info.info(f"Wallet already imported for user {telegram_user_id}")
            return Response(
                {
                    "status": False,
                    "message": "This wallet has already been imported.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        UserWallet.objects.create(
            telegram_user=telegram_user,
            wallet_name=wallet_name,
            wallet_address=wallet,
            private_key=encrypt_text(private_key),
            wallet_type="ethereum",
        )
        logger_info.info(f"Wallet imported for user {telegram_user_id}: {wallet}")
        return Response(
            {
                "status": True,
                "message": "Wallet imported successfully.",
                "data": {"wallet_address": wallet},
            },
            status=status.HTTP_201_CREATED,
        )


class UserWalletView(HandleException, generics.ListAPIView):
    """
    API view to list all wallets for a Telegram user.
    """

    serializer_class = UserWalletSeriallizer

    def get_queryset(self):
        logger_info.info("Request recieved for user wallet API.")
        """
        Retrieves the queryset of wallets for a Telegram user.

        Returns:
            QuerySet: The queryset of UserWallet objects.
        """
        telegram_user_id = self.request.query_params.get("telegram_user_id")
        logger_info.info(f"Retrieving wallets for user {telegram_user_id}")
        if telegram_user_id:
            queryset = UserWallet.objects.filter(
                telegram_user__telegram_user_id=telegram_user_id
            )
            logger_info.info(f"Wallets retrieved for user {telegram_user_id}")
            return queryset
        logger_info.info(f"No wallets found for user {telegram_user_id}")
        return None

    def get(self, request, *args, **kwargs):
        """
        Handles GET requests to list all wallets for a Telegram user.
        """
        logger_info.info("Retrieving wallets.")
        data = super().get(request, *args, **kwargs)
        logger_info.info("Wallets retrieved successfully.")
        return Response(
            {"status": True, "data": data.data},
            status=status.HTTP_200_OK,
        )


class WalletView(HandleException, APIView):
    """
    API view to retrieve, update, or delete a specific wallet.

    Methods:
        get_object: Retrieves a specific wallet by UUID.
        get: Retrieves wallet details.
        patch: Updates the wallet name.
        delete: Deletes the wallet.
    """

    def get_object(self, uuid):
        """
        Retrieves a specific wallet by UUID.

        Args:
            uuid (str): The UUID of the wallet.

        Returns:
            UserWallet: The UserWallet object.
        """
        logger_info.info(f"Request recieved for wallet API with UUID {uuid}")
        logger_info.info(f"Retrieving wallet with UUID {uuid}")
        return get_object_or_404(UserWallet, uuid=uuid)

    def get(self, request, uuid):
        """
        Retrieves wallet details.

        Args:
            uuid (str): The UUID of the wallet.

        Returns:
            Response: A response with the wallet details.
        """
        logger_info.info(f"Retrieving wallet with UUID {uuid}")
        wallet = self.get_object(uuid)
        serializer = UserWalletSeriallizer(wallet)
        logger_info.info(f"Wallet retrieved with UUID {uuid}")
        return Response(
            {"status": True, "data": serializer.data}, status=status.HTTP_200_OK
        )

    def patch(self, request, uuid):
        """
        Updates the wallet name.

        Args:
            uuid (str): The UUID of the wallet.
        """
        logger_info.info(f"Request recieved for updating wallet name with UUID {uuid}")
        data = request.data
        wallet_name = data.get("wallet_name", None)
        logger_info.info(f"Updating wallet name for UUID {uuid}")
        if not wallet_name:
            logger_info.info("Wallet name is required.")
            return Response(
                {"status": False, "message": "Wallet name is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        wallet = self.get_object(uuid)
        wallet.wallet_name = wallet_name
        wallet.save()
        logger_info.info(f"Wallet name updated for UUID {uuid} to {wallet_name}")
        return Response(
            {"status": True, "message": "Wallet renamed successfully."},
            status=status.HTTP_200_OK,
        )

    def delete(self, request, uuid):
        """
        Deletes the wallet.

        Args:
            uuid (str): The UUID of the wallet.
        """
        logger_info.info(f"Request recieved for deleting wallet with UUID {uuid}")
        obj = self.get_object(uuid)
        obj.soft_delete()
        default_wallet = DefaultWallet.objects.filter(user_wallet=obj).first()
        if default_wallet:
            default_wallet.delete()
        logger_info.info(f"Wallet deleted with UUID {uuid}")
        return Response(
            {"status": True, "message": "Wallet deleted successfully."},
            status=status.HTTP_200_OK,
        )


class DefaultWalletView(HandleException, APIView):
    """
    API view to manage a user's default wallet.

    Methods:
        get: Retrieves the default wallet details.
        post: Sets the default wallet.
    """

    def get(self, request):
        """
        Retrieves the default wallet details.
        """
        logger_info.info("Request recieved for default wallet API.")
        telegram_user_id = request.query_params.get("telegram_user_id")
        logger_info.info(f"Retrieving default wallet for user {telegram_user_id}")
        if not telegram_user_id:
            logger_error.error("Telegram user id is not provided.")
            return Response(
                {"status": False, "message": TELEGRAM_USER_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )
        default_wallet = DefaultWallet.objects.filter(
            telegram_user__telegram_user_id=telegram_user_id
        ).first()
        if not default_wallet:
            logger_error.error(DEFAULT_WALLET_MESSAGE)
            return Response(
                {
                    "status": False,
                    "message": "The default wallet has not been configured.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = UserWalletSeriallizer(default_wallet.user_wallet)
        logger_info.info(f"Default wallet retrieved for user {telegram_user_id}")
        return Response(
            {"status": True, "data": serializer.data},
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        """
        Sets the default wallet.
        """
        logger_info.info("Request recieved for setting default wallet API.")
        data = request.data
        serializer = DefaultWalletSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        wallet = serializer.validated_data["user_wallet"]
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        telegram_user = TelegramUser.objects.get(telegram_user_id=telegram_user_id)
        logger_info.info(f"Setting default wallet for user {telegram_user_id}")
        user_wallet = UserWallet.objects.filter(
            uuid=wallet.uuid, telegram_user=telegram_user
        ).first()
        if not user_wallet:
            logger_info.info("Wallet does not belong to user.")
            return Response(
                {"status": False, "message": "This wallet does not belongs to you."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        default_wallet = DefaultWallet.objects.filter(
            telegram_user=telegram_user
        ).first()
        if default_wallet:
            default_wallet.user_wallet = wallet
            default_wallet.save()
        else:
            serializer.validated_data.pop("telegram_user_id", None)
            serializer.validated_data["telegram_user"] = telegram_user
            serializer.save()
        logger_info.info(f"Default wallet set for user {telegram_user_id}")
        return Response(
            {"status": True, "message": "Default wallet set successfully."},
            status=status.HTTP_200_OK,
        )


class TransferToken(HandleException, APIView):
    """
    API view to handle token transfers.

    Methods:
        post: Handles the token transfer process.
    """

    def post(self, request):
        """
        Handles the token transfer process.
        """
        logger_info.info("Request recieved for token transfer API.")
        data = request.data
        serializer = TransferTokenSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        wallet_address = serializer.validated_data.get("wallet_address", None)
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        logger_info.info(f"Transferring token for user {telegram_user_id}")
        telegram_user = TelegramUser.objects.filter(
            telegram_user_id=telegram_user_id
        ).first()
        if not telegram_user:
            logger_info.info("User not exist.")
            return Response(
                {"status": False, "message": "User does not exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if wallet_address:
            wallet = UserWallet.objects.filter(
                telegram_user__telegram_user_id=telegram_user_id,
                wallet_address=wallet_address,
            ).first()
            if not wallet:
                logger_info.info("Not provided correct wallet address.")
                return Response(
                    {
                        "status": False,
                        "message": "Kindly provide your correct wallet address.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            wallet_address = wallet.wallet_address
            private_key = wallet.private_key
        else:
            default_wallet = DefaultWallet.objects.filter(
                telegram_user=telegram_user
            ).first()
            if default_wallet:
                wallet_address = default_wallet.user_wallet.wallet_address
                private_key = default_wallet.user_wallet.private_key
            else:
                user_wallets = UserWallet.objects.filter(
                    telegram_user__telegram_user_id=telegram_user_id
                )
                if not user_wallets:
                    logger_info.info("User has not created any wallet.")
                    return Response(
                        {
                            "status": False,
                            "message": "You have still not created any wallet.",
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if user_wallets.count() > 1:
                    logger_info.info(
                        "Kindly provide wallet address for token transfer."
                    )
                    return Response(
                        {
                            "status": False,
                            "message": "Kindly provide wallet address for token transfer.",
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                wallet = user_wallets.first()
                wallet_address = wallet.wallet_address
                private_key = wallet.private_key

        amount = Decimal(str(serializer.validated_data["amount"]))
        receiver_address = serializer.validated_data["receiver_address"]
        logger_info.info(
            f"Transferring {amount} tokens from {wallet_address} to {receiver_address}"
        )
        tx_hash = transfer_token(
            private_key=decrypt_text(private_key),
            wallet_address=wallet_address,
            receiver_address=receiver_address,
            amount=amount,
        )
        logger_info.info(
            f"Token transffered successfully to {receiver_address} wallet address."
        )
        return Response(
            {
                "status": True,
                "message": f"Token transffered successfully to {receiver_address} wallet address.",
                "data": {
                    "tx_hash": tx_hash,
                    "tx_url": settings.ETH_TX_HASH_URL + tx_hash,
                },
            },
            status=status.HTTP_200_OK,
        )


class CreateWalletSolana(HandleException, APIView):
    """
    API view to create a new wallet for Solana blockchain.

    Methods:
        post: Handles the creation of a new wallet.
    """

    def post(self, request):
        logger_info.info("Request recieved for create wallet API.")
        """
        Creates a new wallet for a Telegram user.
        """
        data = request.data
        serializer = CreateWalletSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        wallet_name = serializer.validated_data["wallet_name"]
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        logger_info.info(
            f"Received data for creating wallet: {wallet_name}, {telegram_user_id}"
        )
        telegram_user = TelegramUser.objects.filter(
            telegram_user_id=telegram_user_id
        ).first()
        if not telegram_user:
            logger_info.info(
                f"Creating new user with telegram user id {telegram_user_id}"
            )
            telegram_user = TelegramUser(telegram_user_id=telegram_user_id)
            telegram_user.save()
        wallet = create_solana_wallet()
        UserWallet.objects.create(
            telegram_user=telegram_user,
            wallet_name=wallet_name,
            wallet_address=wallet["wallet_address"],
            private_key=encrypt_text(wallet["private_key"]),
            wallet_type="solana",
        )
        logger_info.info(
            f"Wallet created for user {telegram_user_id}: {wallet['wallet_address']}"
        )
        return Response(
            {
                "status": True,
                "message": "Wallet created successfully.",
                "data": wallet,
            },
            status=status.HTTP_201_CREATED,
        )


class ImportWalletSolana(HandleException, APIView):
    """
    API view to import an existing wallet for a Telegram user.

    Methods:
        post: Handles the import of an existing wallet (from other sources i.e. Metamask etc.).
    """

    def post(self, request):
        logger_info.info("Request recieved for import wallet API.")
        """
        Imports an existing wallet for a Telegram user.
        """
        data = request.data
        serializer = ImportWalletSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        private_key = serializer.validated_data["private_key"]
        telegram_user_id = serializer.validated_data["telegram_user_id"]
        wallet_name = serializer.validated_data.get("wallet_name", None)
        logger_info.info(f"Importing wallet for user {telegram_user_id}")
        telegram_user = TelegramUser.objects.filter(
            telegram_user_id=telegram_user_id
        ).first()
        if not telegram_user:
            logger_info.info(
                f"Creating new user with telegram user id {telegram_user_id}"
            )
            telegram_user = TelegramUser(telegram_user_id=telegram_user_id)
            telegram_user.save()
        wallet = import_solana_wallet(private_key)
        if not wallet_name:
            logger_info.info(f"Creating wallet name for user {telegram_user_id}")
            count = telegram_user.user_wallet.all().count()
            wallet_name = f"Account {count + 1}"

        if UserWallet.objects.filter(wallet_address=wallet).exists():
            logger_info.info(f"Wallet already imported for user {telegram_user_id}")
            return Response(
                {
                    "status": False,
                    "message": "This wallet has already been imported.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        UserWallet.objects.create(
            telegram_user=telegram_user,
            wallet_name=wallet_name,
            wallet_address=wallet,
            private_key=encrypt_text(private_key),
            wallet_type="solana",
        )
        logger_info.info(f"Wallet imported for user {telegram_user_id}: {wallet}")
        return Response(
            {
                "status": True,
                "message": "Wallet imported successfully.",
                "data": {"wallet_address": wallet},
            },
            status=status.HTTP_201_CREATED,
        )


class StandardTokenView(HandleException, APIView):
    """
    API view to create standard token
    """

    def post(self, request):
        serializer = StandardTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user_id = data.get("telegram_user_id")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )
        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )
        type_ = wallet.wallet_type
        if type_ != "ethereum":
            return Response(
                {"status": False, "message": ETH_DEFAULT_WALLET},
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        name = data.get("name")
        symbol = data.get("symbol")
        decimals = data.get("decimals")
        total_supply = data.get("total_supply")
        tx_hash = create_standard_token(
            private_key, name, symbol, decimals, total_supply
        )
        tx_url = settings.BSC_TX_HASH_URL + tx_hash
        return Response(
            {
                "status": True,
                "message": "Your token created succussfully as per provided details",
                "data": {"tx_hash": tx_hash, "tx_url": tx_url},
            },
            status=status.HTTP_201_CREATED,
        )


class BasicTokenView(HandleException, APIView):
    """
    API view to create basic token
    """

    def post(self, request):
        serializer = BasicTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user_id = data.get("telegram_user_id")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )
        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )
        type_ = wallet.wallet_type
        if type_ != "ethereum":
            return Response(
                {"status": False, "message": ETH_DEFAULT_WALLET},
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        name = data.get("name")
        symbol = data.get("symbol")
        total_supply = data.get("total_supply")
        router = data.get("router")
        router_dict = {
            "uniswap": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
            "sushiswap": "0xd9e1ce17f2641f24ae83637ab66a2cca9c378b9f",
        }
        router = router_dict.get(router)
        buy_fee = data.get("buy_tax")
        sell_fee = data.get("sell_tax")
        marketing_wallet = data.get("marketing_wallet")
        tx_hash = create_basic_token(
            private_key,
            name,
            symbol,
            total_supply,
            router,
            buy_fee,
            sell_fee,
            marketing_wallet,
        )
        tx_url = settings.BSC_TX_HASH_URL + tx_hash
        return Response(
            {
                "status": True,
                "message": "Your basic token created successfully as per provided details",
                "data": {"tx_hash": tx_hash, "tx_url": tx_url},
            },
            status=status.HTTP_201_CREATED,
        )


class LiquidityTokenView(HandleException, APIView):
    """
    API view to create liquidity token
    """

    def post(self, request):
        serializer = LiquidityTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user_id = data.get("telegram_user_id")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )
        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )
        type_ = wallet.wallet_type
        if type_ != "ethereum":
            return Response(
                {"status": False, "message": ETH_DEFAULT_WALLET},
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        name = data.get("name")
        symbol = data.get("symbol")
        total_supply = data.get("total_supply")
        router = data.get("router")
        router_dict = {
            "uniswap": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
            "sushiswap": "0xd9e1ce17f2641f24ae83637ab66a2cca9c378b9f",
        }
        router = router_dict.get(router)
        team_addr = data.get("marketing_wallet")
        refl_fee = data.get("refl_fee", 5)
        liq_fee = data.get("liq_fee", 5)
        team_fee = data.get("team_fee", 5)
        tx_hash = create_liquidity_token(
            private_key,
            name,
            symbol,
            total_supply,
            router,
            team_addr,
            refl_fee,
            liq_fee,
            team_fee,
        )
        tx_url = settings.BSC_TX_HASH_URL + tx_hash
        return Response(
            {
                "status": True,
                "message": "Your liquidity token created successfully as per provided details",
                "data": {"tx_hash": tx_hash, "tx_url": tx_url},
            },
            status=status.HTTP_201_CREATED,
        )


class SolanaTokenView(HandleException, APIView):
    """
    API view to create a token on the Solana blockchain.
    """

    def post(self, request):
        """
        Handles the creation of a token on the Solana blockchain.

        Validates the input data using the `SolanaTokenSerializer`, which includes the token's details
        such as name, symbol, decimals, total supply, description, image, and social media links (website,
        telegram, twitter, discord). The method checks if the user associated with the provided
        `telegram_user_id` exists and has a default Solana wallet.

        If the user does not exist or the wallet is not set to Solana, an appropriate error message is
        returned. If validation passes, the user's private key is decrypted, and the token details are
        used to create a new token on the Solana blockchain.

        Returns:
            - 400 BAD REQUEST: If the user does not exist, if no default wallet is set, or if the wallet
              is not a Solana wallet.
            - 201 CREATED: If the token is successfully created, with the transaction hash and URL
              included in the response.
        """
        serializer = SolanaTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user_id = data.get("telegram_user_id")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )

        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if wallet.wallet_type != "solana":
            return Response(
                {
                    "status": False,
                    "message": "Kindly set solana wallet as default one.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        data = {
            "tokenDetails": {
                "name": data["name"],
                "symbol": data["symbol"],
                "decimals": data["decimals"],
                "totalSupply": data["total_supply"],
                "description": data.get("description", ""),
                "image": data["image"],
                "extensions": {
                    "website": data.get("website", ""),
                    "telegram": data.get("telegram", ""),
                    "twitter": data.get("twitter", ""),
                    "discord": data.get("discord", ""),
                },
            },
            "userPrivateKey": private_key,
        }
        tx_hash = create_solana_token(data)
        solscan_url = settings.SOLSCAN_URL + tx_hash
        solanafm_url = settings.SOLANAFM_URL + tx_hash
        return Response(
            {
                "status": True,
                "message": "Your token has been successfully created.",
                "data": {
                    "tx_hash": tx_hash,
                    "solscan_url": solscan_url,
                    "solanafm_url": solanafm_url,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class RevokeAuthority(HandleException, APIView):

    def post(self, request):
        data = request.data
        telegram_user_id = data.get("telegram_user_id")
        authority_type = data.get("authority_type")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )

        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if wallet.wallet_type != "solana":
            return Response(
                {
                    "status": False,
                    "message": "Kindly set solana wallet as default one.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        wallet_address = wallet.wallet_address
        try:
            revoke_authority(wallet_address, private_key, authority_type)
        except Exception:
            pass
        return Response(
            {
                "status": True,
                "message": "Freeze authority revoked successfully.",
            },
            status=status.HTTP_200_OK,
        )


class TransferSolana(HandleException, APIView):
    """
    API view to transfer SOL from one wallet to another.
    """

    def post(self, request):
        serializer = TransferTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        telegram_user_id = data.get("telegram_user_id")
        receiver_address = data.get("receiver_address")
        amount = data.get("amount")
        user = TelegramUser.objects.filter(telegram_user_id=telegram_user_id).first()
        if not user:
            return Response(
                {"status": False, "message": INVALID_USER},
                status=status.HTTP_400_BAD_REQUEST,
            )

        wallet = user.get_default_wallet()
        if not wallet:
            return Response(
                {"status": False, "message": DEFAULT_WALLET_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if wallet.wallet_type != "solana":
            return Response(
                {
                    "status": False,
                    "message": "Kindly set solana wallet as default one.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        private_key = decrypt_text(wallet.private_key)
        wallet_address = wallet.wallet_address
        tx_sign = transfer_sol(private_key, wallet_address, receiver_address, amount)
        return Response(
            {
                "status": True,
                "message": f"Token transffered successfully to {receiver_address} wallet address.",
                "data": {"tx_sign": tx_sign, "tx_url": settings.SOLSCAN_URL + tx_sign},
            },
            status=status.HTTP_200_OK,
        )
