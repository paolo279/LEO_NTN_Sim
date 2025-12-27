# Core Module Design Document

Questo modulo gestisce il ciclo di vita della simulazione, la fisica orbitale e il calcolo del link budget di base.

## 1. `engine.py` (SimulationEngine)
È il "Main Loop" dell'applicazione. Implementa un approccio **Discrete Time-Snapshot**.

### Logica del Loop (`run` method)
1.  **Time Step**: Avanza il tempo di `time_step_ms` (es. 1000ms).
2.  **Propagazione**: Aggiorna la posizione di satelliti e utenti usando `OrbitalPropagator`.
3.  **Update Mobility (Fase 1 - Geometrica)**:
    *   Ogni satellite scansiona gli utenti visibili (Elevazione > Maschera).
    *   Calcola l'angolo di puntamento (Steering Angle) necessario.
    *   Attiva i fasci tramite `Satellite.update_beams()`.
4.  **Update Mobility (Fase 2 - Radio & Handover)**:
    *   Gli utenti misurano l'SNR dai satelliti visibili.
    *   Eseguono la logica di **Handover (Event A3)** per scegliere il satellite migliore.
5.  **Update Mobility (Fase 3 - Scheduling)**:
    *   Gli utenti inviano richieste di connessione al satellite scelto.
    *   Il satellite esegue lo `Scheduler` per allocare le risorse.
    *   I risultati (Throughput, RB) vengono loggati.

---

## 2. `geometry.py` (OrbitalPropagator)
Wrapper attorno alla libreria **Skyfield** (SGP4 propagation).

### Calcolo Visibilità e Angoli
Usa vettori nello spazio inerziale (GCRS) per calcolare la posizione relativa.

#### Calcolo Off-Nadir (Satellite View)
Per determinare se un utente è centrato nel fascio, calcoliamo l'angolo rispetto al Nadir del satellite.
Dati:
- $\vec{P}_{sat}$: Vettore posizione satellite (dal centro Terra).
- $\vec{P}_{user}$: Vettore posizione utente.
- $\vec{V}_{link} = \vec{P}_{user} - \vec{P}_{sat}$: Vettore dal satellite all'utente.
- $\vec{V}_{nadir} = - \vec{P}_{sat}$: Vettore che punta al centro della Terra.

L'angolo $\theta$ (Off-Nadir) è calcolato col prodotto scalare:
$$ \cos(\theta) = \frac{\vec{V}_{link} \cdot \vec{V}_{nadir}}{|\vec{V}_{link}| |\vec{V}_{nadir}|} $$

---

## 3. `channel_model.py` (ChannelModel)
Gestisce la fisica del segnale RF.

### Free Space Path Loss (FSPL)
Modello di attenuazione nel vuoto.
$$ FSPL_{dB} = 20 \log_{10}(d_{m}) + 20 \log_{10}(f_{Hz}) + 20 \log_{10}\left(\frac{4\pi}{c}\right) $$
Dove $d$ è la Slant Range (distanza utente-satellite).

### Rumore Termico
Potenza del rumore in banda $B$.
$$ N_{dBW} = 10 \log_{10}(k \cdot T \cdot B_{Hz}) + NF_{dB} $$
- $k$: Costante di Boltzmann ($1.38 \times 10^{-23}$)
- $T$: Temperatura di rumore (es. 290 K)
- $NF$: Noise Figure del ricevitore.

### Link Budget (SNR)
$$ SNR_{dB} = P_{TX} + G_{TX}(\theta) + G_{RX} - FSPL - N $$
*Nota*: $G_{TX}(\theta)$ è dinamico e dipende dal puntamento del fascio (vedi `radio/`).