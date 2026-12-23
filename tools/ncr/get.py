import duckdb,time,sys
R='s3://overturemaps-us-west-2/release/2026-12-16.0'
W,S,E,N=76.84,28.32,77.60,28.90
c=duckdb.connect(); c.execute("INSTALL httpfs;LOAD httpfs;INSTALL spatial;LOAD spatial;SET s3_region='us-west-2';SET threads=4;SET memory_limit='2GB';SET preserve_insertion_order=false")
B=f"bbox.xmin<{E} AND bbox.xmax>{W} AND bbox.ymin<{N} AND bbox.ymax>{S}"
def get(name,theme,typ,cols):
    t=time.time(); c.execute(f"COPY (SELECT {cols}, geometry FROM read_parquet('{R}/theme={theme}/type={typ}/*',hive_partitioning=0) WHERE {B}) TO '{name}.parquet' (FORMAT parquet, COMPRESSION zstd)"); print(name,c.execute(f"select count(*) from '{name}.parquet'").fetchone(),round(time.time()-t),'s',flush=True)
J={'seg':('transportation','segment','id,connectors,destinations IS NOT NULL as hasdest,subtype,class,subclass,names.primary as name,level_rules,road_surface,road_flags,width_rules,access_restrictions,speed_limits'),
'water':('base','water','id,subtype,class,names.primary as name'),'use':('base','land_use','id,subtype,class,names.primary as name'),'land':('base','land','id,subtype,class,names.primary as name'),'infra':('base','infrastructure','id,subtype,class,names.primary as name,height'),
'bld':('buildings','building','id,subtype,class,names.primary as name,height,num_floors,min_height,roof_shape,roof_height,facade_color,facade_material,level,has_parts,is_underground,sources[1].dataset as src'),'part':('buildings','building_part','id,building_id,height,min_height,num_floors,roof_shape,roof_height,level,facade_color'),
'place':('places','place','id,names.primary as name,taxonomy.primary as cat,confidence')}
for k in sys.argv[1:] or J:
    try: get(k,*J[k])
    except Exception as e: print(k,'ERR',str(e)[:300],flush=True)
