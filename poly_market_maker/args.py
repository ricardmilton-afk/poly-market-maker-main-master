import argparse
import os
from dotenv import load_dotenv
from poly_market_maker.strategy import Strategy

def get_args(args) -> dict:
    # 1. Cargar el .env (donde tienes tu PK y RPC fijos)
    load_dotenv()

    parser = argparse.ArgumentParser(prog="poly-market-maker")

    # 2. Configuración de argumentos
    # Quitamos 'required=True' para que no bloquee la ejecución
    
    parser.add_argument("--private-key", type=str, 
                        default=os.getenv("PK"), 
                        help="Private key")

    parser.add_argument("--rpc-url", type=str, 
                        default=os.getenv("RPC_URL"), 
                        help="RPC URL")

    parser.add_argument("--clob-api-url", type=str, 
                        default=os.getenv("CLOB_API_URL", "https://clob.polymarket.com"), 
                        help="CLOB API url")

    parser.add_argument("--sync-interval", type=int, default=30)

    parser.add_argument("--min-size", type=float, default=15)

    parser.add_argument("--min-tick", type=float, default=0.01)

    parser.add_argument("--refresh-frequency", type=int, default=5)

    parser.add_argument("--gas-strategy", type=str, default="web3")

    parser.add_argument("--gas-station-url", type=str, default=None)

    parser.add_argument("--fixed-gas-price", type=int, default=None)

    parser.add_argument("--metrics-server-port", type=int, default=9008)

    parser.add_argument("--condition-id", type=str, 
                        default=os.getenv("CONDITION_ID"), 
                        help="The condition id of the market")

    parser.add_argument("--strategy", type=Strategy, 
                        default=os.getenv("STRATEGY", "bands"), 
                        help="Market making strategy")

    parser.add_argument("--strategy-config", type=str, 
                        default=os.getenv("STRATEGY_CONFIG"), 
                        help="Strategy configuration")

    # 3. Validar que al menos tengamos lo básico para arrancar
    parsed_args = parser.parse_args(args)
    
    if not parsed_args.private_key:
        print("❌ ERROR: No se encontró la Private Key (PK) ni en consola ni en el .env")
        exit(1)
        
    return parsed_args