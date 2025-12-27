import numpy as np

class ChannelModel:
    """
    Gestisce il calcolo della potenza del segnale e del rumore per i link satellitari.
    """
    def __init__(self, radio_config):
        self.config = radio_config
        self.c = 299792458.0  # Velocità della luce (m/s)
        self.k = 1.380649e-23 # Costante di Boltzmann (J/K)

    def calculate_fspl(self, distance_km, freq_ghz):
        """
        Calcola il Free Space Path Loss (FSPL).
        Formula: L = 20*log10(d) + 20*log10(f) + 20*log10(4*pi/c)
        """
        dist_m = distance_km * 1000.0
        freq_hz = freq_ghz * 1e9
        
        # FSPL in dB
        path_loss = 20 * np.log10(dist_m) + 20 * np.log10(freq_hz) + 20 * np.log10(4 * np.pi / self.c)
        return path_loss

    def calculate_noise_power_dbw(self):
        """
        Calcola la potenza del rumore termico (N).
        Formula: N = 10*log10(k * T * B) + NoiseFigure
        """
        temp_k = self.config['noise_temp_k']
        bw_hz = self.config['bandwidth_mhz'] * 1e6
        nf = self.config['noise_figure_db']
        
        # Potenza del rumore in Watt: P = k * T * B
        noise_watt = self.k * temp_k * bw_hz
        noise_dbw = 10 * np.log10(noise_watt) + nf
        return noise_dbw

    def calculate_snr(self, distance_km, elevation_deg, tx_gain_dbi=None):
        """
        Esegue il Link Budget completo per ottenere l'SNR.
        SNR = P_tx + G_tx + G_rx - PathLoss - NoisePower
        """
        # 1. Ottieni parametri dalla configurazione
        ptx = self.config['sat_tx_power_dbw']
        
        # Use dynamic gain if provided (from BeamManager), else static config
        if tx_gain_dbi is not None:
            gtx = tx_gain_dbi
        else:
            gtx = self.config['sat_antenna_gain_dbi']
            
        grx = self.config['ue_antenna_gain_dbi']
        freq = self.config['carrier_freq_ghz']
        
        # 2. Calcola attenuazione
        path_loss = self.calculate_fspl(distance_km, freq)
        
        # 3. Calcola rumore
        noise_dbw = self.calculate_noise_power_dbw()
        
        # 4. Calcola SNR finale
        # SNR = Potenza_Ricevuta(dBW) - Potenza_Rumore(dBW)
        rx_power = ptx + gtx + grx - path_loss
        snr = rx_power - noise_dbw
        
        return snr, rx_power
