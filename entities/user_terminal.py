class UserTerminal:
    def __init__(self, ue_id, lat, lon, alt, skyfield_obj):
        self.id = ue_id
        self.lat = lat
        self.lon = lon
        self.alt = alt
        self.skyfield_obj = skyfield_obj
        
        # Connection State
        self.connected_sat_id = None
        self.current_snr = -100.0
        
        # Handover State
        self.target_sat_id = None
        self.ttt_counter = 0 # Seconds condition has been met

    def update_connectivity(self, visible_candidates, config_ho):
        """
        Implements A3 Event Logic for Handover.
        visible_candidates: List of dicts {'id': sat_id, 'snr': snr_db, 'el': elevation}
        config_ho: Dictionary with handover parameters (hysteresis, ttt, etc.)
        
        Returns: ID of the satellite to connect to (or None).
        """
        # 1. Filter candidates by service elevation (hard constraint)
        min_el = config_ho['min_elevation_serve']
        valid_candidates = [c for c in visible_candidates if c['el'] >= min_el]
        
        # 2. Check if current link is broken (Radio Link Failure)
        current_link_ok = False
        if self.connected_sat_id is not None:
            # Find current sat in valid candidates
            curr = next((c for c in valid_candidates if c['id'] == self.connected_sat_id), None)
            if curr:
                self.current_snr = curr['snr']
                current_link_ok = True
            else:
                # Link lost (satellite set, or dropped below mask)
                self.connected_sat_id = None
                self.current_snr = -100.0
                self.ttt_counter = 0
        
        # 3. Find Best Candidate
        if not valid_candidates:
            self.connected_sat_id = None
            return None
            
        best_cand = max(valid_candidates, key=lambda x: x['snr'])
        
        # 4. Decision Logic
        if self.connected_sat_id is None:
            # Initial Access (no hysteresis needed)
            self.connected_sat_id = best_cand['id']
            self.current_snr = best_cand['snr']
            self.ttt_counter = 0
            return self.connected_sat_id
            
        elif best_cand['id'] != self.connected_sat_id:
            # Evaluation of A3 Event: Mn > Ms + Hyst
            hyst = config_ho['hysteresis_db']
            
            if best_cand['snr'] > (self.current_snr + hyst):
                # Condition met
                if self.target_sat_id == best_cand['id']:
                    self.ttt_counter += 1
                else:
                    self.target_sat_id = best_cand['id']
                    self.ttt_counter = 1 # Start timer
                
                # Check TTT
                if self.ttt_counter >= config_ho['time_to_trigger_s']:
                    # EXECUTE HANDOVER
                    self.connected_sat_id = best_cand['id']
                    self.current_snr = best_cand['snr']
                    self.ttt_counter = 0
                    self.target_sat_id = None
                    # print(f"DEBUG: UE {self.id} HO to Sat {self.connected_sat_id}")
            else:
                # Condition not met, reset timer
                self.ttt_counter = 0
                self.target_sat_id = None
        
        else:
            # Best is current, reset timer
            self.ttt_counter = 0
            self.target_sat_id = None
            
        return self.connected_sat_id

    def update_position(self, time_obj):
        # If user is mobile (e.g. car/plane), update lat/lon here
        pass
