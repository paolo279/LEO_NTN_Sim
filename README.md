# Leo NTN Simulator

Un simulatore avanzato "Discrete Time-Snapshot" per reti satellitari LEO (Low Earth Orbit) NTN (Non-Terrestrial Networks).
Il progetto unisce una modellazione orbitale accurata (basata su SGP4/Skyfield) con algoritmi di gestione delle risorse radio (RRM) ispirati agli standard 3GPP 5G.

## Caratteristiche Principali

*   **Mobilità Orbitale**: Generazione di costellazioni Walker Delta e propagazione delle orbite nel tempo.
*   **Link Budget Fisico**: Calcolo dinamico di FSPL (Free Space Path Loss), Rumore Termico e SNR basato su distanze e angoli reali.
*   **Beamforming Dinamico**:
    *   Strategia `USER_TRACKING`: I satelliti orientano i fasci (beam steering) verso gli utenti.
    *   Strategia `NADIR_FIXED`: Fasci fissi rispetto al corpo del satellite.
    *   Modello d'antenna parabolico ITU-R.
*   **Gestione Risorse (Scheduler)**:
    *   Allocazione della banda satellitare (es. 30 MHz) tra gli utenti attivi.
    *   Algoritmi: `ROUND_ROBIN` (equo) o `PROPORTIONAL_FAIR` (bilanciato).
    *   Calcolo del Throughput (Mbps) tramite formula di Shannon.
*   **Handover**:
    *   Logica "Event A3" (Conditional Handover).
    *   Parametri configurabili: Isteresi, Time-to-Trigger (TTT) e Elevazione Minima.
*   **Logging & Analytics**:
    *   Salvataggio automatico dei risultati in `results/<Scenario>_<Timestamp>`.
    *   Generazione automatica di grafici (SNR vs Time, Throughput, Connettività) a fine simulazione.

## Installazione

Assicurati di avere Python 3.8+. Installa le dipendenze:

```bash
pip install -r requirements.txt
```

## Utilizzo

### Esecuzione Standard
Esegue lo scenario di default definito in `config/config.yaml`.

```bash
python main.py
```

### Esecuzione Scenari di Test
Puoi caricare file di configurazione specifici per testare diverse condizioni (es. densità costellazione, congestione).

```bash
# Test Copertura Alta (66 Satelliti)
python main.py --config tests/scenarios/baseline_66sats.yaml

# Test Copertura Bassa (18 Satelliti)
python main.py --config tests/scenarios/sparse_18sats.yaml

# Test Congestione (50 Utenti su Roma)
python main.py --config tests/scenarios/multi_user_city.yaml
```

## Configurazione (`config.yaml`)

Il file YAML controlla ogni aspetto della simulazione:

### 1. Simulation & Constellation
```yaml
simulation:
  duration_seconds: 1800  # Durata simulazione
  time_step_ms: 1000      # Risoluzione temporale

constellation:
  name: "Walker_Delta"
  altitude_km: 1200
  inclination_deg: 86.4
  planes: 6
  sats_per_plane: 11
```

### 2. Ground Segment (Utenti)
Nuova logica di dispiegamento casuale:
```yaml
ground_segment:
  user_deployment:
    center_lat: 41.9028   # Centro area (es. Roma)
    center_lon: 12.4964
    radius_km: 50.0       # Raggio dispiegamento
    num_users: 10         # Numero utenti generati
```

### 3. Radio & Beamforming
```yaml
radio:
  carrier_freq_ghz: 2.0
  bandwidth_mhz: 30.0
  sat_tx_power_dbw: 20.0
  scheduler_strategy: "ROUND_ROBIN"
  
  # NEW: Livello Fisico Avanzato (Opzionale)
  phy_layer:
    model: "3GPP"      # "SHANNON" (ideale) o "3GPP" (standard 5G NR)
    numerology: 1      # 0=15kHz, 1=30kHz (SCS)
    mimo_layers: 2     # Layer MIMO (es. 2x2)

beamforming:
  strategy: "USER_TRACKING"
  max_beams_per_sat: 4
```

### 4. Handover
```yaml
handover:
  strategy: "CONDITIONAL_A3"
  hysteresis_db: 3.0      # Il nuovo sat deve essere 3dB meglio
  time_to_trigger_s: 5    # Per almeno 5 secondi
```

## Output

I risultati vengono salvati in `results/`:
*   `metrics.csv`: Dati grezzi passo-passo (SNR, Rate, Posizione).
*   `events.csv`: Log degli handover.
*   `plots/`: Grafici PNG generati automaticamente.
