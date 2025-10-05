from rest_framework import serializers

from .enums import TOKEN_TYPE_CHOICES
from .models import UserWallet, DefaultWallet


ERROR_MESSAGE = "Telegram user id is required."


class CreateWalletSerializer(serializers.Serializer):
    """
    Serializer for creating a new wallet.
    """

    telegram_user_id = serializers.CharField(error_messages={"required": ERROR_MESSAGE})
    wallet_name = serializers.CharField(
        error_messages={"required": "Wallet name is required."}
    )


class ImportWalletSerializer(serializers.Serializer):
    """
    Serializer for importing a wallet.
    """

    telegram_user_id = serializers.CharField(error_messages={"required": ERROR_MESSAGE})
    private_key = serializers.CharField(
        error_messages={"required": "Private key is required."}
    )
    wallet_name = serializers.CharField(required=False)


class UserWalletSeriallizer(serializers.ModelSerializer):
    """
    Serializer for the UserWallet model.
    """

    balance = serializers.ReadOnlyField(source="get_balance")
    is_default = serializers.SerializerMethodField()

    class Meta:
        model = UserWallet
        fields = [
            "uuid",
            "wallet_name",
            "wallet_address",
            "balance",
            "is_default",
            "wallet_type",
        ]

    def get_is_default(self, obj):
        """
        Returns True if the wallet is the default wallet for the user, else False.
        """
        try:
            default_wallet = DefaultWallet.objects.get(telegram_user=obj.telegram_user)
            return obj == default_wallet.user_wallet
        except DefaultWallet.DoesNotExist:
            return False


class DefaultWalletSerializer(serializers.ModelSerializer):
    """
    Serializer for the DefaultWallet model.
    """

    telegram_user_id = serializers.CharField(error_messages={"required": ERROR_MESSAGE})

    class Meta:
        model = DefaultWallet
        exclude = ["telegram_user"]
        extra_kwargs = {
            "user_wallet": {
                "error_messages": {"required": "Kindly provide wallet uuid."}
            },
        }


class TransferTokenSerializer(serializers.Serializer):
    """
    Serializer for transferring tokens.
    """

    telegram_user_id = serializers.CharField(error_messages={"required": ERROR_MESSAGE})
    amount = serializers.FloatField(
        error_messages={"required": "Kindly provide amount to transfer."}
    )
    receiver_address = serializers.CharField(
        error_messages={
            "required": "Kindly provide receiver address for token transfer."
        }
    )
    wallet_address = serializers.CharField(
        required=False,
        error_messages={
            "required": "Kindly provide wallet address for token transfer."
        },
    )


class StandardTokenSerializer(serializers.Serializer):
    telegram_user_id = serializers.CharField(max_length=50)
    name = serializers.CharField(max_length=255)
    symbol = serializers.CharField(max_length=10)
    decimals = serializers.IntegerField(min_value=0, max_value=18)
    total_supply = serializers.IntegerField(min_value=0)


class BasicTokenSerializer(serializers.Serializer):
    telegram_user_id = serializers.CharField(max_length=50)
    name = serializers.CharField(max_length=255)
    symbol = serializers.CharField(max_length=10)
    total_supply = serializers.IntegerField(min_value=0)
    router = serializers.CharField(max_length=255)
    buy_tax = serializers.IntegerField(min_value=0)
    sell_tax = serializers.IntegerField(min_value=0)
    marketing_wallet = serializers.CharField(max_length=255)


class LiquidityTokenSerializer(serializers.Serializer):
    telegram_user_id = serializers.CharField(max_length=50)
    name = serializers.CharField(max_length=255)
    symbol = serializers.CharField(max_length=10)
    total_supply = serializers.IntegerField(min_value=0)
    router = serializers.CharField(max_length=255)
    marketing_wallet = serializers.CharField(max_length=255)
    refl_fee = serializers.IntegerField(min_value=0, required=False)
    liq_fee = serializers.IntegerField(min_value=0, required=False)
    team_fee = serializers.IntegerField(min_value=0, required=False)


class SolanaTokenSerializer(serializers.Serializer):
    telegram_user_id = serializers.CharField(max_length=50)
    name = serializers.CharField(max_length=100)
    symbol = serializers.CharField(max_length=10)
    decimals = serializers.IntegerField()
    total_supply = serializers.IntegerField()
    description = serializers.CharField(
        max_length=255, required=False, allow_blank=True, allow_null=True
    )
    image = serializers.URLField()
    website = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    telegram = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    twitter = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    discord = serializers.URLField(required=False, allow_blank=True, allow_null=True)

    def validate_decimals(self, value):
        if value < 0 or value > 18:
            raise serializers.ValidationError("Decimals must be between 0 and 18.")
        return value

    def validate_totalSupply(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Total supply must be a positive integer."
            )
        return value
