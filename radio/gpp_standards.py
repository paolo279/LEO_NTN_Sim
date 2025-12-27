import numpy as np

class NR_Phy_Wrapper:
    """
    Gestisce la logica del livello fisico 5G NR (New Radio) secondo specifiche 3GPP.
    Riferimenti: TS 38.214 (CQI/MCS), TS 38.104 (Bandwidth configuration).
    """
    def __init__(self, config):
        self.numerology = config.get('numerology', 0) # 0=15kHz, 1=30kHz, etc.
        self.mimo_layers = config.get('mimo_layers', 1)
        self.scs_khz = 15 * (2 ** self.numerology)
        
        # CQI Table (Table 5.2.2.1-2 TS 38.214 - 64QAM table)
        # Format: [Min_SNR_dB, Efficiency (bits/symbol)]
        # Note: SNR thresholds are approximate/empirical for BLER < 10%
        self.cqi_table = [
            (-20, 0.0000), # Out of Sync
            (-6.0, 0.1523), # CQI 1 - QPSK
            (-4.0, 0.2344), # CQI 2
            (-2.0, 0.3770), # CQI 3
            (0.0, 0.6016),  # CQI 4
            (2.0, 0.8770),  # CQI 5
            (4.0, 1.1758),  # CQI 6
            (6.0, 1.4766),  # CQI 7 - 16QAM
            (8.0, 1.9141),  # CQI 8
            (10.0, 2.4063), # CQI 9
            (12.0, 2.7305), # CQI 10 - 64QAM
            (14.0, 3.3223), # CQI 11
            (16.0, 3.9023), # CQI 12
            (18.0, 4.5234), # CQI 13
            (20.0, 5.1152), # CQI 14
            (22.0, 5.5547), # CQI 15
        ]

    def get_available_rbs(self, bandwidth_mhz):
        """
        Ritorna il numero massimo di Resource Blocks (NRB) per una data banda e SCS.
        Ref: TS 38.104 Table 5.3.2-1 (FR1).
        """
        # Dictionary Mapping: SCS -> {BW_MHz: RBs}
        # Simplified for common NTN bands (5, 10, 15, 20, 30, 40 MHz)
        
        rb_map = {
            15: { # SCS 15 kHz
                5: 25, 10: 52, 15: 79, 20: 106, 25: 133, 30: 160, 40: 216, 50: 270
            },
            30: { # SCS 30 kHz
                5: 11, 10: 24, 15: 38, 20: 51, 25: 65, 30: 78, 40: 106, 50: 133
            },
            60: { # SCS 60 kHz
                10: 11, 15: 18, 20: 24, 25: 31, 30: 38, 40: 51, 50: 65
            }
        }
        
        scs_map = rb_map.get(self.scs_khz)
        if not scs_map:
            return 0
            
        # Find closest defined bandwidth (floor)
        defined_bws = sorted(scs_map.keys())
        # If simulation asks for 28MHz, we treat it as 25MHz standard config or interpolate?
        # Standard compliant way: take the specific value. 
        # Here we take the closest valid lower bound.
        valid_bw = next((b for b in reversed(defined_bws) if b <= bandwidth_mhz), None)
        
        if valid_bw is None:
            return 0 # Bandwidth too small for this SCS
            
        return scs_map[valid_bw]

    def get_spectral_efficiency(self, snr_db):
        """
        Mappa l'SNR all'efficienza spettrale usando la tabella CQI.
        """
        efficiency = 0.0
        cqi_index = 0
        
        for idx, (thresh, eff) in enumerate(self.cqi_table):
            if snr_db >= thresh:
                efficiency = eff
                cqi_index = idx
            else:
                break
        
        return efficiency, cqi_index

    def calculate_throughput(self, num_rbs, efficiency):
        """
        Calcola il throughput in Mbps.
        Rate = N_RB * 12 * 14 * (1000/T_slot) * Efficiency * Layers * Scaling
        """
        if num_rbs <= 0 or efficiency <= 0:
            return 0.0
            
        # Parametri fissi per slot normale
        sc_per_rb = 12
        sym_per_slot = 14
        
        # Durata slot (ms) = 1 / 2^mu
        slot_duration_ms = 1.0 / (2 ** self.numerology)
        slots_per_sec = 1000.0 / slot_duration_ms
        
        # Overhead (Control channels, Pilots, etc.) - Stima 14% tipica
        overhead = 0.14
        
        # Raw bits per second
        raw_rate_bps = num_rbs * sc_per_rb * sym_per_slot * slots_per_sec * efficiency * self.mimo_layers
        
        # Net rate
        net_rate_mbps = (raw_rate_bps * (1 - overhead)) / 1e6
        
        return net_rate_mbps
