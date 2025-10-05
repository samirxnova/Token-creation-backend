from django.db import models
import json

from .enums import WALLET_TYPE_CHOICES
from base.models import BaseModel
from utils.solana import check_solana_balance
from utils.w3 import check_balance


class TelegramUser(BaseModel):
    telegram_user_id = models.CharField(max_length=255, unique=True)
    phone_no = models.CharField(max_length=15, null=True, blank=True)
    otp = models.CharField(max_length=6, null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.telegram_user_id

    def get_default_wallet(self):
        """
        Retrieves the default wallet of the user.

        Returns:
            DefaultWallet: Default wallet of the user.
        """
        default_wallet = self.default_wallet
        if default_wallet:
            return default_wallet.user_wallet
        return None


class UserWallet(BaseModel):
    telegram_user = models.ForeignKey(
        TelegramUser, on_delete=models.CASCADE, related_name="user_wallet"
    )
    wallet_name = models.CharField(max_length=255)
    wallet_phrase_key = models.JSONField(blank=True, null=True, default=list)
    wallet_address = models.CharField(max_length=50)
    private_key = models.CharField(max_length=250)
    wallet_type = models.CharField(max_length=50, choices=WALLET_TYPE_CHOICES)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.wallet_name

    def get_balance(self):
        """
        Retrieves the balance of the wallet.

        Returns:
            float: Balance of the wallet.
        """
        if self.wallet_type == "ethereum":
            return check_balance(self.wallet_address)
        elif self.wallet_type == "solana":
            return check_solana_balance(self.wallet_address)
        return 0


class DefaultWallet(BaseModel):
    telegram_user = models.OneToOneField(
        TelegramUser, on_delete=models.CASCADE, related_name="default_wallet"
    )
    user_wallet = models.OneToOneField(UserWallet, on_delete=models.CASCADE)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.telegram_user.telegram_user_id
