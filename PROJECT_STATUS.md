# Leo NTN Simulator - Project Status & Documentation

## Overview
Questo progetto è un simulatore "Discrete Time-Snapshot" per reti satellitari LEO (Low Earth Orbit) Non-Terrestrial Networks (NTN). Combina la meccanica orbitale precisa (via Skyfield/SGP4) con algoritmi di gestione delle risorse radio (ispirati a Sama Simulator).

## Architecture
Il sistema è modulare:
- **`config/`**: Parametri di simulazione (yaml).
- **`core/`**:
    - `engine.py`: Loop principale temporale.
    - `geometry.py`: Calcoli vettoriali e coordinate (Skyfield wrapper).
    - `channel_model.py`: Fisica del canale radio (Path Loss, SNR).
- **`entities/`**: Oggetti della simulazione (Satelliti, Utenti).
- **`utils/`**: Helper (generazione TLE, metriche).

## Changelog

### Step 1: Scaffolding e Mobilità (Completato)
- Struttura cartelle creata.
- Generazione costellazione Walker Delta via TLE.
- Motore orbitale funzionante: calcolo posizione e visibilità geometrica (Elevazione > 10°).

### Step 2: Canale Radio e Link Budget (Completato)
- Implementato Link Budget (FSPL + Rumore Termico).
- Calcolo SNR dinamico nel loop di simulazione.
- Testato con successo su due utenti (Roma/NY).

### Step 3: Antenne e Beamforming (Completato)
- Implementati pattern d'antenna direzionali (parabolici).
- Implementata strategia di puntamento `USER_TRACKING` e `NADIR_FIXED`.
- L'SNR ora dipende correttamente dal puntamento del fascio.

### Step 4: Integrazione Scheduler (Completato)
- Implementato `ResourceScheduler` con supporto per **Round Robin** e **Proportional Fair**.
- Gestione della contesa della banda: la bandwidth totale del satellite viene divisa tra gli utenti collegati.
- Calcolo del **Throughput reale (Mbps)** tramite formula di Shannon.

### Step 5: Handover Strategy & Analytics (Completato)
- **Handover**: Implementata logica **A3-Event** (Conditional Handover) basata su Isteresi (dB) e Time-to-Trigger (s).
- **User Deployment**: Aggiunto supporto per la generazione automatica di utenti in un'area circolare (`user_deployment` in config).
- **Results Management**: Salvataggio automatico di `metrics.csv`, `events.csv`.

### Step 6: 3GPP Physical Layer & Reporting (Completato)
- **Livello Fisico (PHY)**:
    - Implementato `radio/gpp_standards.py` con tabelle CQI/MCS e configurazione Resource Blocks (RB) da specifica TS 38.214/38.104.
    - Supporto per **Numerology** (SCS 15/30/60 kHz) e Banda configurabile (es. 5-50 MHz).
    - Calcolo del Throughput discreto basato su RBs allocati e Efficienza Spettrale (Link Adaptation).
- **Advanced Reporting**:
    - Esteso `metrics.csv` con colonne `Assigned_RBs` e `CQI`.
    - Nuovi grafici automatici: **Modulation Distribution** (istogramma QPSK/16QAM/64QAM) e **CQI Time Evolution**.

## Roadmap & Possibili Estensioni
1. **Doppler Shift**: Calcolo dello shift in frequenza dovuto alla velocità orbitale.


## Configurazione Radio (Riferimento)
Attualmente configurato per uno scenario "Direct-to-Cell" in banda S:

## Configurazione Radio (Riferimento)
Attualmente configurato per uno scenario "Direct-to-Cell" in banda S:
- Frequenza: 2.0 GHz
- Bandwidth: 30 MHz
- Satellite EIRP: 50 dBW (Macro cella)
- User G/T: Basso guadagno (smartphone omnidirezionale).
