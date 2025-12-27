from radio.gpp_standards import NR_Phy_Wrapper
import numpy as np

class ResourceScheduler:
    """
    Gestisce l'allocazione di banda e tempo tra gli utenti di un satellite.
    Supporta Shannon (ideale) e 3GPP NR (discreto).
    """
    def __init__(self, config):
        # Config structure: {'scheduler_strategy': 'RR', 'phy_layer': {...}}
        self.strategy = config.get('scheduler_strategy', 'ROUND_ROBIN')
        self.phy_config = config.get('phy_layer', {'model': 'SHANNON'})
        
        if self.phy_config.get('model') == '3GPP':
            self.phy_helper = NR_Phy_Wrapper(self.phy_config)
        else:
            self.phy_helper = None

    def allocate_resources(self, visible_users, total_bandwidth_mhz):
        if not visible_users:
            return []

        n_users = len(visible_users)
        allocated_data = []
        
        # ---------------------------------------------------------
        # MODE 1: 3GPP 5G NR (Discrete RBs)
        # ---------------------------------------------------------
        if self.phy_helper:
            # 1. Converti banda totale in Resource Blocks
            total_rbs = self.phy_helper.get_available_rbs(total_bandwidth_mhz)
            
            # 2. Allocazione RBs
            if self.strategy == "ROUND_ROBIN":
                rbs_per_user = total_rbs // n_users # Integer division
                rbs_list = [rbs_per_user] * n_users
                # Distribute remainder RBs
                remainder = total_rbs % n_users
                for i in range(remainder):
                    rbs_list[i] += 1
            
            elif self.strategy == "PROPORTIONAL_FAIR":
                # Simplified PF based on SNR
                snr_linears = np.array([10**(u['snr'] / 10.0) for u in visible_users])
                total_snr = np.sum(snr_linears)
                weights = (0.5 * (1.0/n_users)) + (0.5 * (snr_linears / total_snr))
                
                # Integer distribution of RBs based on weights
                rbs_float = total_rbs * weights
                rbs_list = np.floor(rbs_float).astype(int)
                # Distribute remainder greedily
                remaining_rbs = total_rbs - np.sum(rbs_list)
                while remaining_rbs > 0:
                    idx = np.argmax(rbs_float - rbs_list) # Who lost the most in floor()
                    rbs_list[idx] += 1
                    rbs_float[idx] = -1 # Don't pick again
                    remaining_rbs -= 1
            
            # 3. Calcolo Throughput
            for i, user in enumerate(visible_users):
                eff, cqi = self.phy_helper.get_spectral_efficiency(user['snr'])
                assigned_rbs = rbs_list[i]
                
                # Calculate rate
                rate = self.phy_helper.calculate_throughput(assigned_rbs, eff)
                
                # Calculate equivalent used BW (approx) for logging
                used_bw = (assigned_rbs * 12 * self.phy_helper.scs_khz) / 1000.0
                
                allocated_data.append({
                    'id': user['id'],
                    'bw_allocated': used_bw,
                    'throughput_mbps': rate,
                    'cqi': cqi,
                    'rbs': assigned_rbs
                })

        # ---------------------------------------------------------
        # MODE 2: Shannon (Ideal Continuous)
        # ---------------------------------------------------------
        else:
            if self.strategy == "ROUND_ROBIN":
                bw_per_user = total_bandwidth_mhz / n_users
                
                for user in visible_users:
                    snr_linear = 10**(user['snr'] / 10.0)
                    throughput = bw_per_user * np.log2(1 + snr_linear)
                    
                    allocated_data.append({
                        'id': user['id'],
                        'bw_allocated': bw_per_user,
                        'throughput_mbps': throughput
                    })
            
            # (PF logic for Shannon omitted for brevity, fallback to RR or implement similar weight logic)
            elif self.strategy == "PROPORTIONAL_FAIR":
                 # Fallback to simple logic just to keep it running
                 bw_per_user = total_bandwidth_mhz / n_users
                 for user in visible_users:
                    snr_linear = 10**(user['snr'] / 10.0)
                    throughput = bw_per_user * np.log2(1 + snr_linear)
                    allocated_data.append({'id': user['id'], 'bw_allocated': bw_per_user, 'throughput_mbps': throughput})

        return allocated_data
