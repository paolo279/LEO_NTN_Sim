import numpy as np

class BeamManager:
    def __init__(self, config, antenna_pattern_cls):
        self.strategy = config['strategy']
        self.max_beams = config['max_beams_per_sat']
        self.beamwidth = config['beam_width_deg']
        self.max_steering = config['max_steering_deg']
        self.antenna = antenna_pattern_cls
        
        # State: List of active beams [{'az': 0, 'el': 90, 'target_user_id': 1}]
        self.active_beams = []

    def update(self, sat_id, sat_obj, visible_users_info):
        """
        Decide where to point beams based on strategy.
        visible_users_info: List of dicts {'id': uid, 'az': az_relative_to_sat, 'el': el_relative_to_sat}
        """
        self.active_beams = []
        
        if self.strategy == "NADIR_FIXED":
            # Points always to Nadir (El=90 relative to local horizon, but in satellite body frame usually different)
            # Simplification: We assume satellite body Z points to earth center.
            # So "Nadir" means pointing at the sub-satellite point.
            # In our topocentric 'access' calculation, the satellite 'sees' the user at some angle.
            # This is tricky without a full body-frame simulation.
            
            # WORKAROUND for "High Level" simulation:
            # We assume a fixed beam pattern projected on the ground.
            # Users fall into it or not.
            # For now, let's say we have 1 big beam pointing straight down.
            # Any user visible is served if within beamwidth of Nadir.
            self.active_beams.append({'az': 0, 'el': 90, 'type': 'FIXED'})

        elif self.strategy == "USER_TRACKING":
            # Greedily assign beams to visible users
            # Sort users by some metric (e.g. signal strength, or just ID)
            # In real life: Complex resource allocation problem.
            
            users_to_serve = visible_users_info[:self.max_beams]
            
            for u in users_to_serve:
                # We steer the beam EXACTLY at the user
                # Off-axis angle will be ~0
                self.active_beams.append({
                    'az': u['sat_az'], # Azimuth of user FROM satellite
                    'el': u['sat_el'], # Elevation of user FROM satellite
                    'target_user_id': u['id'],
                    'type': 'TRACKING'
                })

    def get_gain_for_user(self, user_az_from_sat, user_el_from_sat, max_gain):
        """
        Calculates the best gain this user receives from any of the active beams.
        """
        best_gain = -1000.0
        
        for beam in self.active_beams:
            # Calculate off-axis angle
            # Note: This is an approximation. Spherical distance is better.
            off_axis = np.sqrt((user_el_from_sat - beam['el'])**2 + (user_az_from_sat - beam['az'])**2)
            
            # If tracking, we assume perfect tracking for the targeted user, 
            # but we must check if *this* user is the target or an interferer/neighbor
            if beam['type'] == 'TRACKING':
                if 'target_user_id' in beam:
                    # If this beam is tracking THIS user, off-axis is 0 (perfect alignment)
                    # We need to know who 'this user' is. 
                    # Actually, the caller just passes angles.
                    # So we rely on the angle difference. 
                    pass
            
            gain = self.antenna.parabolic_roll_off(off_axis, max_gain, self.beamwidth)
            if gain > best_gain:
                best_gain = gain
                
        # If no beams are active, return side-lobe floor or nothing?
        if not self.active_beams:
            return -1000.0 # No service
            
        return best_gain
