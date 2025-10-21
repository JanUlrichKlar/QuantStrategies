# File: QuantStrategies/test_instrument_workflow.py (Gezielter Kontrakt-Test)
import logging
from pathlib import Path
from market_data_client.client import MarketDataClient
from ib_insync import Option

# --- Konfiguration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logging.getLogger('ib_insync').setLevel(logging.WARNING)


def run_specific_contract_test():
    """
    Testet den Abruf eines einzelnen, spezifischen Optionskontrakts,
    basierend auf den Daten aus dem TWS-Screenshot.
    """
    logging.info("--- Starte gezielten Kontrakt-Test für SIE-Option ---")

    market_data_project_path = Path(__file__).parent.parent / "MarketDataClient"
    client = MarketDataClient(base_path=market_data_project_path)

    try:
        client.connect()

        # --- Erstelle das exakte Kontrakt-Objekt laut Screenshot ---
        option_contract = Option(
            symbol='SIE',
            lastTradeDateOrContractMonth='20251003',  # Format: YYYYMMDD
            strike=225,
            right='C',  # 'C' für Call, 'P' für Put
            exchange='DTB',
            currency='EUR'
        )

        logging.info(f"Versuche, Details für folgenden Kontrakt abzurufen: {option_contract}")

        # --- Fordere die Details für genau diesen Kontrakt an ---
        contract_details = client.ibkr.ib.reqContractDetails(option_contract)

        if not contract_details:
            raise ValueError(
                "Kontrakt konnte nicht gefunden werden. Überprüfen Sie Symbol, Datum und Handelsplatz (DTB).")

        # Erfolgreich gefunden! Zeige die Details an.
        found_contract = contract_details[0].contract
        logging.info("--- ERFOLG! Kontrakt wurde gefunden! ---")
        print(f"Gefundener Kontrakt: {found_contract}")
        print(f"Eindeutige ConId: {found_contract.conId}")
        print(f"Lokales Symbol: {found_contract.localSymbol}")

        # --- Bonus: Hole den aktuellen Preis für diesen einen Kontrakt ---
        logging.info("Rufe jetzt den Live-Preis für diesen Kontrakt ab...")
        tickers = client.ibkr.ib.reqTickers(found_contract)
        client.ibkr.ib.sleep(2)

        if tickers:
            print(f"Live-Preis (Bid/Ask): {tickers[0].bid} / {tickers[0].ask}")

    except Exception as e:
        logging.error(f"Ein Fehler im Workflow ist aufgetreten: {e}", exc_info=True)
    finally:
        if 'client' in locals() and client.ibkr.ib.isConnected():
            client.disconnect()


# --- Hauptausführung ---
if __name__ == "__main__":
    run_specific_contract_test()