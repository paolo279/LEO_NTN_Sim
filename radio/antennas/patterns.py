import numpy as np

class AntennaPattern:
    """
    Gestisce il calcolo del guadagno dell'antenna in base all'angolo di puntamento.
    """
    @staticmethod
    def parabolic_roll_off(off_axis_angle_deg, max_gain_dbi, beamwidth_deg):
        """
        Modello semplice spesso usato in 3GPP TR 38.811 per approssimare il main lobe.
        G(theta) = G_max - 12 * (theta / theta_3dB)^2
        """
        # Evitiamo guadagni negativi assurdi (clipping a -30dB rispetto al picco)
        min_gain = max_gain_dbi - 30.0 
        
        loss = 12.0 * ((off_axis_angle_deg / beamwidth_deg) ** 2)
        gain = max_gain_dbi - loss
        
        return max(gain, min_gain)

    @staticmethod
    def get_gain(target_az, target_el, pointing_az, pointing_el, max_gain, beamwidth):
        """
        Calcola il guadagno risultante dato un target e un puntamento.
        
        Nota: Per semplicità in questa fase, approssimiamo l'errore angolare totale
        come la distanza euclidea tra gli angoli (valido per piccoli angoli vicino al puntamento).
        Per alta precisione servirebbe trigonometria sferica tra i vettori.
        """
        # Calcolo errore angolare approssimato (off-axis angle)
        # delta_el = target_el - pointing_el
        # delta_az = (target_az - pointing_az) * np.cos(np.radians(target_el)) # Correzione per latitudine/elevazione
        
        # In uno scenario LEO dinamico semplificato:
        # Assumiamo che il 'pointing' sia un vettore ideale.
        # L'off_axis_angle è semplicemente quanto l'utente è distante dal centro del fascio.
        
        # Se usiamo la strategia "PERFECT TRACKING", off_axis è 0.
        # Se usiamo "FIXED", dobbiamo calcolare la distanza angolare reale.
        
        # Per ora implementiamo una distanza angolare semplice:
        angle_err = np.sqrt((target_el - pointing_el)**2 + (target_az - pointing_az)**2)
        
        return AntennaPattern.parabolic_roll_off(angle_err, max_gain, beamwidth)
