from django.urls import path

from .views import (
    CreateWallet,
    ImportWallet,
    UserWalletView,
    WalletView,
    DefaultWalletView,
    TransferToken,
    CreateWalletSolana,
    ImportWalletSolana,
    StandardTokenView,
    BasicTokenView,
    LiquidityTokenView,
    SolanaTokenView,
    RevokeAuthority,
    TransferSolana,
)


urlpatterns = [
    path("create-wallet/", CreateWallet.as_view(), name="create_wallet"),
    path("import-wallet/", ImportWallet.as_view(), name="import_wallet"),
    path("user-wallet/", UserWalletView.as_view(), name="wallets"),
    path("wallet/<uuid:uuid>/", WalletView.as_view(), name="wallet_view"),
    path("default-wallet/", DefaultWalletView.as_view(), name="default_wallet"),
    path("transfer-token/", TransferToken.as_view(), name="transfer_token"),
    path(
        "solana-create-wallet/",
        CreateWalletSolana.as_view(),
        name="solana_create_wallet",
    ),
    path(
        "solana-import-wallet/",
        ImportWalletSolana.as_view(),
        name="solana_import_wallet",
    ),
    path("standard-token/", StandardTokenView.as_view(), name="standard_token"),
    path("basic-token/", BasicTokenView.as_view(), name="basic_token"),
    path("liquidity-token/", LiquidityTokenView.as_view(), name="liquidity_token"),
    path("solana-token/", SolanaTokenView.as_view(), name="solana_token"),
    path("revoke-authority/", RevokeAuthority.as_view(), name="revoke_authority"),
    path("transfer-solana/", TransferSolana.as_view(), name="transfer_solana"),
]
