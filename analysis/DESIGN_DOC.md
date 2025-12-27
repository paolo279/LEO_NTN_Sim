# Analytics Design Document

Questo modulo viene eseguito al termine della simulazione per trasformare i dati grezzi in insight visivi.

## 1. `analytics.py` (AnalyticsEngine)
Legge i file CSV generati e produce grafici usando `matplotlib` / `pandas`.

### Grafici Generati (`plots/`)

#### A. Time Series
- **SNR Evolution**: Andamento della qualità del segnale nel tempo per ogni utente. Permette di vedere i passaggi dei satelliti (forma a campana).
- **Throughput Evolution**: Velocità di trasferimento nel tempo. Mostra l'effetto del Link Adaptation e della congestione (cali improvvisi quando entrano altri utenti).
- **CQI Evolution**: Indice di qualità del canale (a scalini).

#### B. Distribuzioni
- **Modulation Distribution**: Istogramma che mostra la percentuale di tempo spesa in ogni schema di modulazione (es. 80% 64QAM, 20% QPSK). Utile per dimensionare il link budget.

#### C. Gantt della Connettività
- Scatter plot (Tempo vs Satellite ID).
- Visualizza graficamente gli **Handover**: si vede la linea dell'utente "saltare" da un ID all'altro.
- Permette di identificare buchi di copertura (spazi vuoti nel grafico).
