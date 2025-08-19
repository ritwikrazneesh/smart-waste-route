from flask import Flask, jsonify, render_template
import psycopg2
import folium
import os
from pyproj import Transformer
import subprocess

app = Flask(__name__)

# Generate the Folium map and save it as an HTML file
def generate_map( start_id ):
    conn = psycopg2.connect(
            dbname='garbage',
            user='postgres',
            password='2001',
            host='localhost',
            port='5432'
        )
    cur = conn.cursor()

    # Fetch garbage cans data
    cur.execute("SELECT id, g_level, ST_X(ST_Transform(geom,4326)), ST_Y(ST_Transform(geom,4326)) FROM garbage_cans")
    garbage_cans = [(row[0], (row[2], row[3]), row[1]) for row in cur.fetchall()]  
    # (id, (lon, lat), level)

    # Fetch routes data
    cur.execute("SELECT edge, ST_AsGeoJSON(ST_Transform(geom1,4326)) FROM route_result")
    routes = cur.fetchall()

    cur.execute("SELECT ST_X(ST_Transform(geom,4326)),ST_Y(ST_Transform(geom,4326)) FROM vertices WHERE id = %s ",(start_id,))
    start = cur.fetchall()
    
    cur.close()
    conn.close()

    t = Transformer.from_crs(26915, 4326)
    map_ = folium.Map( location= t.transform( 472739 , 4994241 ),zoom_start=12,control_scale=True)
    
    # # Add garbage can points to the map
    for row in garbage_cans:
        icon = folium.features.CustomIcon(
            "garbage_icon.png",
            icon_size=(38, 38),
            popup_anchor=(-3, -30)
        )
        
        folium.Marker(
            location=[row[1][1], row[1][0]],  # Assuming location is [longitude, latitude]
            icon = icon,
            popup=f"ID: {row[0]}, Garbage Level: {row[2]}"
        ).add_to(map_)

    icon2 = folium.features.CustomIcon(
            "start_icon.png",
            icon_size=(48, 48),
            popup_anchor=(-3, -30)
    )
    
    folium.Marker(
            location=[start[0][1], start[0][0]],  # Assuming location is [longitude, latitude]
            icon = icon2, popup="Start Point",
        ).add_to(map_)
    
    # # Add routes (assuming the route geometry is in GeoJSON format)
    for row in routes:
        folium.GeoJson(row[1]).add_to(map_)

    # Save map to an HTML file
    map_file = "templates/garbage_routes_map.html"
    map_.save(map_file)


    return map_file




@app.route('/run_script', methods=['POST'])
def run_script():
    try:
        # Call the function to generate the map
        result = subprocess.run(['python3', 'main.py'], capture_output=True, text=True)
        if result.returncode == 0:
            start_id = result.stdout.strip()
            map_file = generate_map( start_id )
            return jsonify(success=True, map_file=map_file)
        else:
            return jsonify(success=False, error=result.stderr)
        
    except Exception as e:
        return jsonify(success=False, error=str(e))



@app.route('/run_script2', methods=['POST'])
def run_script2():
    try:
        # Call the function to generate the map
        result = subprocess.run(['python3', 'main2.py'], capture_output=True, text=True)
        if result.returncode == 0:
            start_id = result.stdout.strip()
            map_file = generate_map( start_id )
            return jsonify(success=True, map_file=map_file)
        else:
            return jsonify(success=False, error=result.stderr)
        
    except Exception as e:
        return jsonify(success=False, error=str(e))

@app.route('/map')
def display_map():
    return render_template('garbage_routes_map.html')



@app.route('/')
def index():
    # Serve the main HTML page
    return render_template('index1.html')

if __name__ == '__main__':
    app.run(debug=True)
