# Radio Module Design Document

Questo modulo implementa lo stack protocollare semplificato (PHY/MAC) ispirato allo standard **3GPP 5G NR** per reti Non-Terrestrial Networks (NTN).

## 1. `gpp_standards.py` (NR_Phy_Wrapper)
Contiene le "Regole del Gioco" definite dal 3GPP.

### Resource Blocks (RB)
La banda non è un continuo, ma è divisa in Resource Blocks.
- **SCS (Sub-Carrier Spacing)**: Configurable (15, 30, 60 kHz).
- **Mapping Banda -> RB**: Segue la tabella **TS 38.104 Table 5.3.2-1**.
  *Es: 20 MHz @ 30 kHz SCS = 51 RBs.*

### Link Adaptation (CQI/MCS)
Mappa l'SNR alla qualità del canale e all'efficienza spettrale.
- **Tabella CQI**: Riferimento **TS 38.214 Table 5.2.2.1-2** (64QAM).
- Range: Da -20 dB (Out of Sync) a +22 dB (CQI 15).

### Calcolo Throughput
Formula standard per il calcolo del data rate:
$$ R_{Mbps} = N_{RB} \cdot 12_{sc} \cdot 14_{sym} \cdot \frac{1000}{T_{slot}} \cdot \eta_{eff} \cdot L_{MIMO} \cdot (1 - OH) $$
- $N_{RB}$: Resource Blocks allocati.
- $T_{slot}$: Durata slot ($1/2^{\mu}$ ms).
- $\eta_{eff}$: Efficienza spettrale (bits/symbol) dal MCS.
- $OH$: Overhead (segnalazione, piloti), stimato al 14%.

---

## 2. `scheduler.py` (ResourceScheduler)
Gestisce la divisione delle risorse (RBs) tra gli utenti richiedenti.

### Algoritmi
1.  **Round Robin (RR)**:
    - Divide gli RB totali equamente tra $N$ utenti.
    - $RB_{user} = \lfloor Total_{RB} / N_{users} \rfloor$.
    - Massimo Fairness, Efficienza sub-ottima.

2.  **Proportional Fair (PF)**:
    - Assegna pesi basati sull'SNR lineare.
    - $Weight_i = 0.5 \cdot \text{Fairness} + 0.5 \cdot \frac{SNR_i}{\sum SNR}$.
    - Gli utenti con canale migliore ottengono più banda, ma nessuno viene affamato.

---

## 3. `antennas/patterns.py` (AntennaPattern)
Modella il guadagno dell'antenna in funzione dell'angolo di puntamento (Off-Axis).

### Modello Parabolico ITU-R
Approssimazione del main lobe usata spesso in studi di coesistenza (es. ITU-R F.1336 o modellazione 3GPP TR 38.811).
$$ G(\theta) = G_{max} - 12 \left( \frac{\theta}{\theta_{3dB}} \right)^2 $$
- $\theta$: Angolo di errore rispetto al centro del fascio.
- $\theta_{3dB}$: Apertura del fascio (Beamwidth).
- Il guadagno viene "clippato" a un valore minimo (es. -30dB dal picco) per simulare i lobi laterali.

---

## 4. `beam_manager.py` (BeamManager)
Il "cervello" che decide dove puntare i fasci del satellite.

### Strategie
- **`NADIR_FIXED`**: Punta sempre verso il centro della Terra. Utile per satelliti legacy o beam wide.
- **`USER_TRACKING`**:
    1.  Riceve la lista degli utenti visibili e le loro coordinate angolari (dal punto di vista del satellite).
    2.  Assegna i fasci disponibili ($N_{beams}$) agli utenti.
    3.  Calcola il guadagno $G(\theta)$ per ogni utente. Se l'utente è "tracciato", $\theta \approx 0$ e il guadagno è massimo.
