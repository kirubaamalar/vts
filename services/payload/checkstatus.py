from geopy.distance import geodesic
import psycopg2
# Define geofence center (initial point)
#geofence_center = (11.433388, 77.100542)  # Initial geofence

DATABASE_URL = "postgresql://postgres:tasmac@3.111.75.24:5432/tasmac"

def fetch_location(query):
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()

        # Execute a query
        cursor.execute(query)
        db_version = cursor.fetchone()
        return(db_version)

        # Close connection
        cursor.close()
        conn.close()
    except Exception as e:
        print(e)


geofence_center=fetch_location("""
    SELECT latitude,longitude
    FROM tracking_data
    WHERE created_on >= CURRENT_TIMESTAMP - INTERVAL '15 minutes';
""")
print(geofence_center)
current_loc=fetch_location("""
        SELECT latitude,longitude
    FROM tracking_data
    WHERE created_on >= CURRENT_TIMESTAMP - INTERVAL '1 minute'
    AND created_on <= CURRENT_TIMESTAMP + INTERVAL '1 minute';
""")
print(current_loc)

vehicle_location = (current_loc[0], current_loc[1])

distance = geodesic(geofence_center, vehicle_location).meters  # Calculate distance in meters
print(distance)
if distance > 30:
    geofence_center = vehicle_location
    print(f"Vehicle moved! New Geofence Center: {geofence_center}, Distance: {distance:.2f} meters")
else:
    print("done")
