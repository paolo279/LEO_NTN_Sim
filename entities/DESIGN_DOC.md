# Entities Design Document

Questo modulo definisce gli agenti attivi nella simulazione.

## 1. `satellite.py` (Satellite)
Rappresenta un nodo spaziale.
Non è solo un punto geometrico, ma un nodo di rete attivo.

### Componenti
- **`OrbitalObject`**: Riferimento a Skyfield per la posizione.
- **`BeamManager`**: Gestisce il puntamento delle antenne.
- **`ResourceScheduler`**: Gestisce l'allocazione della banda.

### Ciclo di Vita (per Step)
1.  Riceve la lista degli utenti visibili (`update_beams`).
2.  Orienta i fasci.
3.  Riceve le richieste di connessione.
4.  Esegue lo scheduling (`perform_scheduling`) e ritorna i risultati (Throughput).

---

## 2. `user_terminal.py` (UserTerminal)
Rappresenta un UE (User Equipment) a terra. Implementa la logica di **Cell Selection** e **Handover**.

### Macchina a Stati (Handover)
Implementa la logica **Event A3** (Neighbor becomes offset better than serving).

#### Stati
- **Idle/Disconnected**: Nessun satellite valido.
- **Connected**: Connesso a `serving_sat`.
- **Handover Triggered**: Timer TTT avviato verso `target_sat`.

#### Algoritmo `update_connectivity`
1.  **Filtering**: Scarta satelliti sotto la maschera di elevazione minima (`min_elevation_serve`).
2.  **Monitoring**: Misura SNR del servente e dei candidati.
3.  **A3 Condition**:
    $$ SNR_{candidate} > SNR_{serving} + Hysteresis_{dB} $$
4.  **Time-to-Trigger (TTT)**: Se la condizione persiste per $T$ secondi, esegue l'handover.
5.  **Radio Link Failure**: Se il satellite servente tramonta (o scende sotto maschera), disconnessione immediata.
