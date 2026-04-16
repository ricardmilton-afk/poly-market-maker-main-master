import logging
import math
import os
import random
import yaml
from logging import config
from web3 import Web3

# 1. Manejo de Middlewares de Conexión y Firma
try:
    # Web3 v6/v7+
    from web3.middleware import ExtraDataToPOAMiddleware as geth_poa_middleware
    from web3.middleware import SignAndSendRawMiddlewareBuilder as construct_sign_and_send_raw_middleware
except ImportError:
    # Web3 v5
    from web3.middleware import geth_poa_middleware, construct_sign_and_send_raw_middleware

# 2. Manejo de Middlewares de Caché (Opcionales)
# Si no existen en esta versión de Web3, los definimos como None para que no rompan los imports
try:
    from web3.middleware import (
        SimpleCacheMiddleware as simple_cache_middleware,
        LatestBlockBasedCacheMiddleware as latest_block_based_cache_middleware,
        TimeBasedCacheMiddleware as time_based_cache_middleware
    )
except ImportError:
    simple_cache_middleware = None
    latest_block_based_cache_middleware = None
    time_based_cache_middleware = None

from web3.gas_strategies.time_based import fast_gas_price_strategy


import os
import logging
import logging.config as config
import yaml
from web3 import Web3

try:
    from web3.middleware import ExtraDataToPOAMiddleware as geth_poa_middleware
    from web3.middleware import SignAndSendRawMiddlewareBuilder as construct_sign_and_send_raw_middleware
except ImportError:
    from web3.middleware import geth_poa_middleware, construct_sign_and_send_raw_middleware

try:
    from web3.middleware import (
        SimpleCacheMiddleware as simple_cache_middleware,
        LatestBlockBasedCacheMiddleware as latest_block_based_cache_middleware,
        TimeBasedCacheMiddleware as time_based_cache_middleware
    )
except ImportError:
    simple_cache_middleware = None
    latest_block_based_cache_middleware = None
    time_based_cache_middleware = None

from web3.gas_strategies.time_based import fast_gas_price_strategy

# 2. Función de Logging Corregida
def setup_logging(
    log_path="logging.yaml",
    log_level=logging.INFO,
    env_key="LOGGING_CONFIG_FILE",
):
    # Crear carpeta logs si no existe
    if not os.path.exists("logs"):
        os.makedirs("logs")

    log_value = os.getenv(env_key, None)
    if log_value:
        log_path = log_value

    if os.path.exists(log_path):
        with open(log_path, "rt") as fh:
            config.dictConfig(yaml.safe_load(fh.read()))
        logging.getLogger(__name__).info("Logging configured with config file!")
    else:
        logging.basicConfig(
            format="%(asctime)-15s %(levelname)-4s %(threadName)s %(message)s",
            level=log_level,
        )
        logging.getLogger(__name__).info("Logging configured with default attributes!")

    logging.getLogger("requests").setLevel(logging.INFO)
    logging.getLogger("urllib3").setLevel(logging.INFO)
    logging.getLogger("web3").setLevel(logging.INFO)
    logging.getLogger("py_clob_client").setLevel(logging.INFO)

# 3. Función auxiliar de precio (si la tenías antes)
def randomize_default_price(price):
    import random
    return price + (random.random() - 0.5) * 0.01


def setup_web3(rpc_url, private_key):
    w3 = Web3(Web3.HTTPProvider(rpc_url))

    # Middleware to sign transactions from a private key
    w3.middleware_onion.inject(geth_poa_middleware, layer=0)
    w3.middleware_onion.add(construct_sign_and_send_raw_middleware(private_key))
    w3.eth.default_account = w3.eth.account.from_key(private_key).address

    # Gas Middleware
    w3.eth.set_gas_price_strategy(fast_gas_price_strategy)

    # Caching middleware
    w3.middleware_onion.add(time_based_cache_middleware)
    w3.middleware_onion.add(latest_block_based_cache_middleware)
    w3.middleware_onion.add(simple_cache_middleware)

    return w3


def math_round_down(f: float, sig_digits: int) -> float:
    str_f = str(f).split(".")
    if len(str_f) > 1 and len(str_f[1]) == sig_digits:
        # don't round values which are already the number of sig_digits
        return f
    return math.floor((f * (10**sig_digits))) / (10**sig_digits)


def math_round_up(f: float, sig_digits: int) -> float:
    str_f = str(f).split(".")
    if len(str_f) > 1 and len(str_f[1]) == sig_digits:
        # don't round values which are already the number of sig_digits
        return f
    return math.ceil((f * (10**sig_digits))) / (10**sig_digits)


def add_randomness(price: float, lower: float, upper: float) -> float:
    return math_round_down(price + random.uniform(lower, upper), 2)


def randomize_default_price(price: float) -> float:
    return add_randomness(price, -0.1, 0.1)
