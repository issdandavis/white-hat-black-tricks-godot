import json,time,urllib.request,urllib.parse
Q={
"city_pier":"Port Angeles City Pier",
"coho_terminal":"Black Ball Ferry Line Port Angeles",
"ediz_hook_cg":"Coast Guard Air Station Port Angeles",
"peninsula_college":"Peninsula College, Port Angeles",
"hospital":"Olympic Medical Center, Port Angeles",
"lincoln_park":"Lincoln Park, Port Angeles",
"first_lincoln":"First Street & Lincoln Street, Port Angeles",
"boat_haven":"Port Angeles Boat Haven",
"hurricane_ridge_vc":"Hurricane Ridge Visitor Center",
"onp_visitor_center":"Olympic National Park Visitor Center, Port Angeles",
"feiro":"Feiro Marine Life Center",
"mill":"McKinley Paper Port Angeles",
"airport":"William R. Fairchild International Airport",
"civic_field":"Civic Field, Port Angeles",
"phs":"Port Angeles High School",
}
out={}
for k,q in Q.items():
    u="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":q,"format":"json","limit":1})
    r=urllib.request.Request(u,headers={"User-Agent":"graphy2-research/1.0 (game art reference)"})
    try:
        d=json.load(urllib.request.urlopen(r,timeout=30))
        out[k]=d[0] if d else None
        print(k, (d[0]['lat'],d[0]['lon'],d[0]['display_name'][:80]) if d else None)
    except Exception as e: print(k,"ERR",e); out[k]=None
    time.sleep(1.2)
json.dump(out,open("geocode.json","w"),indent=1)
