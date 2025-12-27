from datetime import timedelta
import numpy as np
from core.geometry import OrbitalPropagator
from core.channel_model import ChannelModel
from entities.satellite import Satellite
from entities.user_terminal import UserTerminal
from utils.tle_manager import generate_walker_delta_tles
from utils.results_manager import ResultsManager
from analysis.analytics import AnalyticsEngine

class SimulationEngine:
    def __init__(self, config, config_path=None):
        self.config = config
        self.current_time = None
        self.end_time = None
        self.step_delta = None
        
        # Init Results Manager
        scenario_name = self.config['constellation']['name']
        self.results_manager = ResultsManager(config_path, scenario_name)
        
        # Init components
        self.init_constellation()
        self.init_ground_segment()
        self.channel_model = ChannelModel(self.config['radio'])
        
    def init_constellation(self):
        c_conf = self.config['constellation']
        tles = generate_walker_delta_tles(
            c_conf['name'], c_conf['altitude_km'], c_conf['inclination_deg'], 
            c_conf['planes'], c_conf['sats_per_plane'], c_conf['f_param']
        )
        self.propagator = OrbitalPropagator(tles)
        
        self.satellites = []
        for i, sat_obj in enumerate(self.propagator.satellites):
            # Pass full config to Satellite for BeamManager
            self.satellites.append(Satellite(i, sat_obj, self.config, sat_obj.name))
            
    def init_ground_segment(self):
        self.users = []
        gs_conf = self.config['ground_segment']
        
        # Scenario 1: Random Deployment around a center
        if 'user_deployment' in gs_conf:
            deploy = gs_conf['user_deployment']
            c_lat = deploy['center_lat']
            c_lon = deploy['center_lon']
            radius = deploy['radius_km']
            n_users = deploy['num_users']
            
            earth_radius = 6371.0 # km
            
            for i in range(n_users):
                # Uniform distribution in a circle
                u = np.random.random()
                v = np.random.random()
                w = radius / earth_radius * np.sqrt(u)
                t = 2 * np.pi * v
                
                # Small angle approximation for Lat/Lon offsets
                delta_lat = np.degrees(w * np.cos(t))
                delta_lon = np.degrees(w * np.sin(t) / np.cos(np.radians(c_lat)))
                
                lat = c_lat + delta_lat
                lon = c_lon + delta_lon
                
                sf_obj = self.propagator.get_ground_position(lat, lon, 0)
                # Note: User IDs start from 1
                self.users.append(UserTerminal(i + 1, lat, lon, 0, sf_obj))
            
            print(f"Generated {n_users} random users around ({c_lat}, {c_lon}) with radius {radius}km")

        # Scenario 2: Static list (Legacy support)
        elif 'users' in gs_conf:
            for u_conf in gs_conf['users']:
                sf_obj = self.propagator.get_ground_position(u_conf['lat'], u_conf['lon'], u_conf['alt'])
                self.users.append(UserTerminal(u_conf['id'], u_conf['lat'], u_conf['lon'], u_conf['alt'], sf_obj))

    def run(self):
        # Time setup
        from datetime import datetime, timezone
        fmt = "%Y-%m-%d %H:%M:%S"
        self.current_time = datetime.strptime(self.config['simulation']['start_time'], fmt)
        self.current_time = self.current_time.replace(tzinfo=timezone.utc)
        
        duration = self.config['simulation']['duration_seconds']
        self.step_delta = timedelta(milliseconds=self.config['simulation']['time_step_ms'])
        
        # Main Loop
        steps = int(duration * 1000 / self.config['simulation']['time_step_ms'])
        self.results_manager.log_text(f"Starting simulation for {steps} steps...")
        
        try:
            for step in range(steps):
                sf_time = self.propagator.get_time_from_datetime(self.current_time)
                
                # 1. Move & Link Budget (With Beamforming)
                self.update_mobility(sf_time)
                
                # 2. Advance Time
                self.current_time += self.step_delta
        finally:
            self.results_manager.log_text("Simulation Loop Ended.")
            
            # Post-Processing
            analytics = AnalyticsEngine(self.results_manager.get_results_dir())
            analytics.generate_report()
            
    def update_mobility(self, sf_time):
        min_el = self.config['radio']['min_elevation_deg']
        
        # Mapping: satellite_id -> list of users who want to connect
        sat_request_map = {sat.id: [] for sat in self.satellites}
        
        # Phase 1: Satellites see users (Geometry & Beam Steering)
        for sat in self.satellites:
            visible_users_info = []
            sat_at_t = sat.orbital_object.at(sf_time)
            
            for user in self.users:
                el_topo, _, _ = self.propagator.compute_access(user.skyfield_obj, sat_at_t)
                if el_topo > min_el:
                    sat_el, sat_az = self.propagator.compute_sat_view(sat_at_t, user.skyfield_obj)
                    visible_users_info.append({'id': user.id, 'sat_az': sat_az, 'sat_el': sat_el})
            
            sat.update_beams(visible_users_info)

        # Phase 2: Users evaluate candidates and update connectivity (Handover Logic)
        ho_config = self.config.get('handover', {
            'hysteresis_db': 0, 
            'time_to_trigger_s': 0, 
            'min_elevation_serve': 0
        }) # Fallback if config missing

        for user in self.users:
            candidate_sats = []
            for sat in self.satellites:
                sat_at_t = sat.orbital_object.at(sf_time)
                el_topo, _, dist = self.propagator.compute_access(user.skyfield_obj, sat_at_t)
                
                # Check visibility mask (physical visibility)
                if el_topo > min_el:
                    sat_el, sat_az = self.propagator.compute_sat_view(sat_at_t, user.skyfield_obj)
                    tx_gain = sat.get_antenna_gain(sat_az, sat_el)
                    snr, _ = self.channel_model.calculate_snr(dist, el_topo, tx_gain_dbi=tx_gain)
                    
                    if snr > -20: # Decode threshold
                        candidate_sats.append({'id': sat.id, 'snr': snr, 'el': el_topo})

            # User decides connection based on HO logic
            prev_sat = user.connected_sat_id
            selected_sat_id = user.update_connectivity(candidate_sats, ho_config)
            
            # Log Handover Event
            if selected_sat_id != prev_sat and selected_sat_id is not None and prev_sat is not None:
                self.results_manager.log_event(sf_time.utc_iso(), user.id, "HANDOVER", f"From Sat {prev_sat} to {selected_sat_id}")
            elif selected_sat_id is not None and prev_sat is None:
                self.results_manager.log_event(sf_time.utc_iso(), user.id, "CONNECTION_START", f"Connected to Sat {selected_sat_id}")
            
            if selected_sat_id is not None:
                # Add request to the map
                sat_request_map[selected_sat_id].append({'id': user.id, 'snr': user.current_snr})

        # Phase 3: Satellites perform scheduling and we log results
        for sat in self.satellites:
            requesting_users = sat_request_map[sat.id]
            if requesting_users:
                # This is the Step 4 core: satellite divides its bandwidth
                allocation_results = sat.perform_scheduling(requesting_users)
                
                # Retrieve geo data for logging (re-computing for simplicity, optimization possible)
                sat_at_t = sat.orbital_object.at(sf_time)
                
                for res in allocation_results:
                    user = next(u for u in self.users if u.id == res['id'])
                    # Get Geometry for logging
                    el_topo, az_topo, _ = self.propagator.compute_access(user.skyfield_obj, sat_at_t)
                    user_snr = next(u['snr'] for u in requesting_users if u['id'] == res['id'])
                    
                    # LOG METRIC TO CSV
                    # Extract 3GPP specific metrics if available (default 0)
                    rbs = res.get('rbs', 0)
                    cqi = res.get('cqi', 0)
                    
                    self.results_manager.log_metric(
                        sf_time.utc_iso(), user, sat.id, el_topo, az_topo, 
                        user_snr, res['throughput_mbps'], res['bw_allocated'],
                        rbs, cqi
                    )
                    
                    