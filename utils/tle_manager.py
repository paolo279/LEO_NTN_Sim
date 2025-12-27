import numpy as np

def generate_walker_delta_tles(name, altitude_km, inclination_deg, planes, sats_per_plane, f_param=0):
    """
    Generates TLEs for a Walker Delta constellation (i: t/p/f).
    Returns a list of TLE strings (Line 1, Line 2).
    """
    tles = []
    
    total_sats = planes * sats_per_plane
    mu = 3.986004418e14  # GM Earth (m^3/s^2)
    earth_radius_km = 6378.137
    semimajor_axis = (earth_radius_km + altitude_km) * 1000
    
    # Calculate Mean Motion (revs per day)
    period_seconds = 2 * np.pi * np.sqrt(semimajor_axis**3 / mu)
    mean_motion = 86400 / period_seconds
    
    # Create fake TLEs
    sat_id = 1
    
    for p in range(planes):
        raan = (360.0 / planes) * p
        for s in range(sats_per_plane):
            # Mean Anomaly calculation for Walker Delta
            # Phase difference between adjacent planes is 360 * F / T
            # But simpler formula for phase within plane + inter-plane phasing:
            # MA = (360 * s / sats_per_plane) + (360 * f_param * p / total_sats)
            
            mean_anomaly = (360.0 * s / sats_per_plane) + (360.0 * f_param * p / total_sats)
            mean_anomaly = mean_anomaly % 360.0
            
            # Format TLE
            # Line 1
            # 1 NNNNNC NNNNNAAA  YYDDD.DDDDDDDD  .NNNNNNNN  +NNNNN-N +NNNNN-N N NNNNN
            line1 = f"1 {sat_id:05d}U 25001A   25001.50000000  .00000000  00000-0  00000-0 0  999{sat_id % 10}"
            
            # Line 2
            # 2 NNNNN III.IIII RRR.RRRR EEEEEEE AAA.AAAA MMM.MMMM NN.NNNNNNNNRRRRR
            # Inc, RAAN, Eccentricity (0), ArgPerigee (0), MeanAnomaly, MeanMotion
            line2 = f"2 {sat_id:05d} {inclination_deg:8.4f} {raan:8.4f} 0001000 000.0000 {mean_anomaly:8.4f} {mean_motion:11.8f}    01"
            
            tles.append((line1, line2, f"SAT_{p}_{s}"))
            sat_id += 1
            
    return tles
