import psycopg2, requests
from shapely.geometry import Point
import geopandas as gpd
import json

if __name__ == '__main__':
    # Establish a connection to the PostgreSQL database
    connection = psycopg2.connect(
        dbname='garbage',
        user='postgres',
        password='2001',
        host='localhost',  # or your database server address
        port='5432'        # default PostgreSQL port
    )
    
    # Create a cursor object
    cursor = connection.cursor()
    
    # Execute a query
    cursor.execute("SELECT * FROM garbage_cans")
    
    # Fetch all results
    rows = cursor.fetchall()
    
    
    #start_id = 1876
    
    
    for row in rows:
        #try:
            response = requests.get(row[1])
            response_json = response.json()
        
            cursor.execute( "UPDATE garbage_cans SET geom = ST_SetSRID(ST_Point(%s,%s), 26915), g_level = %s WHERE id = %s",
                              (response_json['long'], response_json['lat'], 3, row[0]) )

    
    cursor.execute("DROP TABLE IF EXISTS route_result,projected_points,splitted_roads,vertices,ways,roads1")
    cursor.execute("CREATE TABLE roads1 AS ( SELECT * FROM roads1_bkup )")
    cursor.execute( """
                    CREATE TABLE projected_points AS (
                	SELECT ST_LineInterpolatePoint(r.geom1,g.fraction) AS ip_geom, r.geom1 AS e_geom, 
                	g.edge_id, g.geom AS g_geom, g.side AS side, r.oneway
                	FROM roads1 AS r, 
                	(
                		SELECT r.*, g.id AS g_id FROM garbage_cans as g, (
                			SELECT  * FROM pgr_findCloseEdges(
                	  			$$SELECT id, geom1 AS geom FROM roads1$$,
                	  			(SELECT array_agg(geom) FROM garbage_cans WHERE g_level>1),
                	  			300)
                		) AS r WHERE g.geom = r.geom
                	) AS g 
                	WHERE r.id = g.edge_id
                    );
                    
                    -- inserted new 'bi' edges ans set them as forward
                    INSERT INTO roads1 (id,geom1,oneway)
                    SELECT (SELECT MAX(id) FROM roads1) + ROW_NUMBER() OVER () AS id, 
                    r.geom1, 'F' AS oneway
                    FROM roads1 AS r, projected_points AS p
                    WHERE p.edge_id = r.id AND r.oneway = 'B';
                    
                    -- reassigned old 'bi' edges as backward
                    UPDATE roads1 AS r
                    SET oneway = 'T'
                    WHERE id IN (SELECT edge_id FROM projected_points)
                    AND r.oneway = 'B';
                    
                    
                    -- splitted roads
                    CREATE TABLE splitted_roads AS (
                    	SELECT (ST_Dump( ST_Split( ST_Snap(r.geom1,p.ip_geom,0.0001), p.ip_geom) )).geom,
                    		r.id as edge_id, r.oneway
                    	FROM roads1 AS r, projected_points AS p
                    	WHERE (( r.geom1 = p.e_geom AND r.oneway = 'F' AND p.side = 'r' AND p.oneway = 'B' )
                    		OR ( r.geom1 = p.e_geom AND r.oneway = 'T' AND p.side = 'l' AND p.oneway = 'B' )
                    		OR ( r.geom1 = p.e_geom AND p.oneway IN ('T','F')  )
                    	)
                    );
                    
                    -- deleted edged
                    DELETE FROM roads1 WHERE
                    id IN ( SELECT edge_id FROM splitted_roads ) ;
                    
                    -- add splitted edges
                    INSERT INTO roads1 (id, geom1, oneway )
                    SELECT (SELECT MAX(id) FROM roads1) + ROW_NUMBER() OVER (), 
                    geom, oneway FROM splitted_roads;
                    
                    CREATE TABLE vertices AS (
                    	SELECT ROW_NUMBER() OVER () AS id, geom FROM (
                    		SELECT DISTINCT geom FROM (
                    			SELECT ST_StartPoint(geom1) AS geom
                    			FROM roads1
                    			UNION ALL
                    			SELECT ST_EndPoint(geom1) AS geom
                    			FROM roads1
                    		)
                    	)
                    );
                    
                    UPDATE roads1 AS r
                    SET source = v.id
                    FROM vertices AS v
                    WHERE ST_StartPoint(r.geom1) = v.geom;
                    
                    UPDATE roads1 AS r
                    SET target = v.id
                    FROM vertices AS v
                    WHERE ST_EndPoint(r.geom1) = v.geom;
                    
                    UPDATE roads1 AS r
                    SET shape_leng = ST_Length(geom1);
                    
                    
                    CREATE TABLE ways AS (
                    	SELECT id, source, target, 
                    	CASE WHEN (oneway in ('B','F') ) THEN shape_leng
                    			ELSE -1 END AS cost,
                    	CASE WHEN (oneway in ('B','T') ) THEN shape_leng
                    			ELSE -1 END AS reverse_cost
                    	FROM roads1
                    );

        """)
    #query = """
    cursor.execute("SELECT id FROM VERTICES where ST_ASText(geom) = 'POINT(468061.68939999957 4989700.7819)'")
    row = cursor.fetchall()
    start_id = row[0][0]
    
    cursor.execute("""
        CREATE TABLE route_result AS (
        --SELECT * FROM (
        SELECT dj.edge, r.geom1 FROM (
        SELECT
            result.*
        FROM
        (
        
        SELECT node AS current_value,
        LEAD(node) OVER ( ORDER BY seq ) AS next_value
        FROM
        ( SELECT * FROM pgr_TSP(
          $$SELECT * FROM pgr_dijkstraCostMatrix(
            'SELECT id, source, target, cost, reverse_cost FROM ways',
            (SELECT array_agg(id) AS id FROM (
        			(SELECT v.id FROM projected_points as p,vertices as v
        				where p.ip_geom = v.geom)
        			UNION SELECT %s::bigint AS id
        	)  ),
            directed => true) $$
          ,start_id => %s
          )
        )
        
        )as pairs
        INNER JOIN LATERAL(
        
        SELECT * FROM pgr_dijkstra(
          '
          SELECT id,
            source,
            target,
            cost,
            reverse_cost
          FROM ways
          ',
        pairs.current_value,
        pairs.next_value,
        directed := true)
        )
        AS result ON true
        WHERE pairs.next_value IS NOT NULL
        
        ) AS dj, roads1 AS r
        WHERE dj.edge = r.id
        
        )
    """,(start_id,start_id))
    
    
    cursor.close()
    connection.commit()
    connection.close()

    print( start_id )