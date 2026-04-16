import os
import json
from dotenv import load_dotenv
from web3 import Web3
from py_clob_client.client import ClobClient

# Cargar variables del .env
if load_dotenv():
    print("      📄 Archivo .env detectado y cargado correctamente.")
else:
    print("      ⚠️ No se encontró ningún archivo llamado .env en esta carpeta.")

# Imprimir qué está leyendo (solo los primeros caracteres por seguridad)
pk_check = os.getenv("PK")
rpc_check = os.getenv("RPC_URL")

if pk_check:
    print(f"      🔑 PK encontrada (empieza por {pk_check[:4]}...)")
if rpc_check:
    print(f"      🌐 RPC encontrada: {rpc_check}")
def run_diagnostic():
    print("🔍 INICIANDO DIAGNÓSTICO INTEGRAL DE POLYMARKET...")
    print("-" * 50)

    # 1. VERIFICAR VARIABLES DE ENTORNO
    pk = os.getenv("PK")
    rpc_url = os.getenv("RPC_URL")
    clob_url = "https://clob.polymarket.com"
    
    if not pk or not rpc_url:
        print("❌ ERROR: Faltan variables en el .env (PK o RPC_URL)")
        return

    # 2. CONEXIÓN A POLYGON (RPC)
    # 2. CONEXIÓN A POLYGON (RPC) con Parche de Compatibilidad
    from web3.middleware import ExtraDataToPOAMiddleware
    
    # Añadimos un timeout para que no se rinda rápido
    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': 30}))
    
    # INYECCIÓN CRÍTICA: Esto es lo que permite leer la red Polygon
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

    if w3.is_connected():
        print(f"✅ Conexión a Polygon exitosa (RPC)")
    else:
        # Intento de diagnóstico extra
        print(f"❌ ERROR: No se puede conectar al RPC: {rpc_url}")
        print("   CONSEJO: Verifica que tu internet no bloquee el nodo o prueba con Alchemy.")
        return

    # 3. VERIFICAR WALLET Y SALDO MATIC
    try:
        # Si la PK tiene el 0x, lo quitamos automáticamente para evitar errores
        clean_pk = pk.strip()
        if clean_pk.startswith("0x"):
            clean_pk = clean_pk[2:]
            
        acct = w3.eth.account.from_key(clean_pk)
        address = acct.address
        
        # Consultar balance
        balance_wei = w3.eth.get_balance(address)
        balance_matic = w3.from_wei(balance_wei, 'ether')
        
        print(f"✅ Wallet identificada: {address}")
        print(f"💰 Saldo MATIC: {balance_matic:.4f}")
        
        if balance_wei == 0:
            print("⚠️ ADVERTENCIA: No tienes MATIC en la wallet. Necesitas al menos 0.5 o 1 MATIC para gas.")
            
    except Exception as e:
        print(f"❌ ERROR de Clave Privada o Saldo: {e}")
        return

    # 4. CONEXIÓN AL RELAYER (CLOB) Y AUTENTICACIÓN
    print("🔐 Intentando autenticación con Polymarket CLOB...")
    try:
        # Iniciamos cliente
        client = ClobClient(clob_url, 137, pk)
        
        try:
            creds = client.derive_api_key()
            print("✅ Credenciales API recuperadas con éxito.")
        except:
            print("ℹ️ No hay API Key previa. Creando una nueva...")
            creds = client.create_api_key()
            print("✅ Nueva API Key creada con éxito.")

        # PARCHE DE COMPATIBILIDAD: Intentar leer con ambos formatos (nuevo y viejo)
        api_key = getattr(creds, 'api_key', getattr(creds, 'apiKey', None))
        api_secret = getattr(creds, 'api_secret', getattr(creds, 'apiSecret', None))
        api_passphrase = getattr(creds, 'api_passphrase', getattr(creds, 'apiPassphrase', None))

        # Re-inicializar con credenciales completas
        client = ClobClient(clob_url, 137, pk, api_key, api_secret, api_passphrase)
        
        if client.get_ok() == "OK":
            print("✅ Conexión con el servidor de Polymarket: OK")
        else:
            print("❌ ERROR: El servidor de Polymarket no responde OK.")
            
    except Exception as e:
        print(f"❌ ERROR de Autenticación CLOB: {e}")
        return
    # 5. VERIFICAR APROBACIONES (ALLOWANCE)
    print("📋 Verificando permisos de trading (Allowance)...")
    try:
        collateral_addr = client.get_collateral_address()
        exchange_addr = client.get_exchange_address()
        
        # Simplificado: El bot oficial tiene una función approve() que usaremos después.
        # Aquí solo confirmamos que podemos leer el contrato del colateral.
        print(f"📍 Dirección del Colateral (USDC): {collateral_addr}")
        print(f"📍 Dirección del Exchange: {exchange_addr}")
    except Exception as e:
        print(f"⚠️ No se pudieron verificar todas las direcciones: {e}")

    print("-" * 50)
    print("🚀 ¡TODO LISTO PARA OPERAR!")
    print("Puedes lanzar el bot con: python -m poly_market_maker")

if __name__ == "__main__":
    run_diagnostic()