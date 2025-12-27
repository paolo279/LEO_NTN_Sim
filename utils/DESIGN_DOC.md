# Utilities Design Document

Strumenti di supporto per la gestione dei dati, la configurazione e l'inizializzazione.

## 1. `results_manager.py` (ResultsManager)
Gestisce l'output strutturato della simulazione.

### Struttura Output
Crea una cartella `results/<ScenarioName>_<Timestamp>/` contenente:
- **`config_snapshot.yaml`**: Copia esatta della configurazione usata (per riproducibilità).
- **`simulation_log.txt`**: Log testuale leggibile dall'uomo.
- **`metrics.csv`**: Database time-series principale.
- **`events.csv`**: Log degli eventi discreti (Handover, Connessioni).

### Formato `metrics.csv`
| Colonna | Descrizione |
| :--- | :--- |
| `Time` | Timestamp ISO 8601 |
| `User_ID` | ID Utente |
| `Sat_ID` | ID Satellite connesso |
| `Sat_El/Az` | Coordinate topocentriche |
| `SNR_dB` | Rapporto segnale rumore |
| `Throughput` | Velocità netta (Mbps) |
| `Assigned_RBs` | Numero di blocchi risorsa allocati (3GPP) |
| `CQI` | Indice di qualità del canale (0-15) |

---

## 2. `tle_manager.py`
Generatore procedurale di costellazioni satellitari.

### Algoritmo Walker Delta
Genera TLE (Two-Line Elements) validi per SGP4 partendo da parametri geometrici.
- **Parametri**: Inclinazione, Altitudine, Piani, Satelliti per Piano, Fasatura ($F$).
- **Calcolo**: Distribuisce i satelliti calcolando l'Anomalia Media e il RAAN (Right Ascension of Ascending Node) per garantire una copertura uniforme.
