import numpy as np

class ResourceScheduler:
    """
    Gestisce l'allocazione di banda e tempo tra gli utenti di un satellite.
    Ispirato alla logica di Sama Simulator.
    """
    def __init__(self, strategy="ROUND_ROBIN"):
        self.strategy = strategy

    def allocate_resources(self, visible_users, total_bandwidth_mhz):
        """
        Input:
        - visible_users: Lista di dict {'id': uid, 'snr': snr_db, ...}
        - total_bandwidth_mhz: Banda totale disponibile sul satellite.
        
        Output:
        - results: Lista di dict con 'bw_allocated' e 'throughput_mbps'.
        """
        if not visible_users:
            return []

        n_users = len(visible_users)
        allocated_data = []

        if self.strategy == "ROUND_ROBIN":
            # Divisione equa della banda
            bw_per_user = total_bandwidth_mhz / n_users
            
            for user in visible_users:
                # Formula di Shannon: C = B * log2(1 + SNR_linear)
                snr_linear = 10**(user['snr'] / 10.0)
                throughput = bw_per_user * np.log2(1 + snr_linear)
                
                allocated_data.append({
                    'id': user['id'],
                    'bw_allocated': bw_per_user,
                    'throughput_mbps': throughput
                })

        elif self.strategy == "PROPORTIONAL_FAIR":
            # In uno scheduler PF reale si considera lo storico.
            # Qui semplifichiamo: diamo più priorità a chi ha SNR migliore 
            # ma garantendo una fetta minima a tutti.
            
            # 1. Calcola pesi basati su SNR lineare
            snr_linears = np.array([10**(u['snr'] / 10.0) for u in visible_users])
            total_snr = np.sum(snr_linears)
            
            # Pesi: 50% equo, 50% basato su qualità canale
            weights = (0.5 * (1.0/n_users)) + (0.5 * (snr_linears / total_snr))
            
            for i, user in enumerate(visible_users):
                user_bw = total_bandwidth_mhz * weights[i]
                snr_linear = snr_linears[i]
                throughput = user_bw * np.log2(1 + snr_linear)
                
                allocated_data.append({
                    'id': user['id'],
                    'bw_allocated': user_bw,
                    'throughput_mbps': throughput
                })

        return allocated_data
