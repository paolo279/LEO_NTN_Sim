from skyfield.api import EarthSatellite, load, wgs84
import numpy as np

class OrbitalPropagator:
    def __init__(self, tles):
        """
        tles: List of tuples (line1, line2, name)
        """
        self.ts = load.timescale()
        self.satellites = []
        for line1, line2, name in tles:
            sat = EarthSatellite(line1, line2, name, self.ts)
            self.satellites.append(sat)
            
    def get_sat_position(self, sat_index, time_obj):
        """
        Returns (x, y, z) in km (ECEF usually, but Skyfield defaults to GCRS/ICRS, 
        we need to be careful with coordinate frames for ground comms.
        Ideally we want relative position or ECEF for geometry).
        Let's stick to Skyfield's Geocentric objects for now.
        """
        sat = self.satellites[sat_index]
        geocentric = sat.at(time_obj)
        # position = geocentric.position.km
        return geocentric

    def get_ground_position(self, lat, lon, alt):
        return wgs84.latlon(lat, lon, alt)

    def compute_access(self, ground_obj, sat_at_time):
        """
        ground_obj: GeographicPosition object
        sat_at_time: Geocentric object (sat.at(t))
        Returns (elevation, azimuth, distance)
        """
        # We need the ground position at the specific time to do vector subtraction
        ground_at_time = ground_obj.at(sat_at_time.t)
        difference = sat_at_time - ground_at_time
        topocentric = difference.altaz()
        alt, az, distance = topocentric
        return alt.degrees, az.degrees, distance.km

    def compute_sat_view(self, sat_at_time, ground_obj):
        """
        Returns (elevation, azimuth) FROM the satellite TO the ground user.
        Calculates the angle between the Nadir vector (Sat -> Earth Center) 
        and the Vector to User (Sat -> User).
        
        Returns:
        - el: 90 - OffNadirAngle (so 90 is Nadir, 0 is Horizon)
        - az: 0 (Placeholder, azimuth is complex in sat body frame without attitude)
        """
        # Positions in GCRS km
        p_sat = sat_at_time.position.km
        
        # Ground position at time t
        ground_at_time = ground_obj.at(sat_at_time.t)
        p_ground = ground_at_time.position.km
        
        # Vector Sat -> Ground
        v_link = p_ground - p_sat
        dist_link = np.linalg.norm(v_link)
        
        # Vector Sat -> Earth Center (Nadir direction)
        # Earth center is (0,0,0) in GCRS approx
        v_nadir = -p_sat 
        dist_nadir = np.linalg.norm(v_nadir)
        
        # Cos(theta) = (v_link . v_nadir) / (|v_link| * |v_nadir|)
        dot_prod = np.dot(v_link, v_nadir)
        cos_theta = dot_prod / (dist_link * dist_nadir)
        
        # Clamp for numerical errors
        cos_theta = max(min(cos_theta, 1.0), -1.0)
        
        off_nadir_rad = np.arccos(cos_theta)
        off_nadir_deg = np.degrees(off_nadir_rad)
        
        # Convert to Elevation-like angle (90 = Nadir)
        el_sat_frame = 90.0 - off_nadir_deg
        
        # Azimuth is hard without defining Satellite Body X/Y axes. 
        # For our BeamManager, we mainly care about "how far from Nadir" or 
        # relative angle between users.
        # We will return Az=0 for now, assuming symmetric beams around Nadir axis 
        # or simplified tracking.
        return el_sat_frame, 0.0

    def get_time_from_datetime(self, dt):
        return self.ts.from_datetime(dt)
