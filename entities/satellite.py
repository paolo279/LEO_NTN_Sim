from radio.beam_manager import BeamManager
from radio.antennas.patterns import AntennaPattern
from radio.scheduler import ResourceScheduler

class Satellite:
    def __init__(self, sat_id, orbital_object, config, name="Sat"):
        self.id = sat_id
        self.orbital_object = orbital_object # The Skyfield EarthSatellite object
        self.name = name
        self.config = config
        
        # Radio Components
        self.beam_manager = BeamManager(config['beamforming'], AntennaPattern)
        # Inizializziamo lo scheduler (prendendo la strategia dalla config se esiste, o RR di default)
        sched_strat = config['radio'].get('scheduler_strategy', 'ROUND_ROBIN')
        self.scheduler = ResourceScheduler(strategy=sched_strat)
        
        self.active_links = []

    def update_beams(self, visible_users_info):
        """
        Delegates beam steering logic to the manager.
        """
        self.beam_manager.update(self.id, self.orbital_object, visible_users_info)

    def get_antenna_gain(self, user_az, user_el):
        return self.beam_manager.get_gain_for_user(user_az, user_el, self.config['radio']['sat_antenna_gain_dbi'])

    def perform_scheduling(self, connected_users_list):
        """
        connected_users_list: Lista di dict {'id': uid, 'snr': snr_db}
        Returns: Risultati dell'allocazione risorse.
        """
        total_bw = self.config['radio']['bandwidth_mhz']
        return self.scheduler.allocate_resources(connected_users_list, total_bw)
