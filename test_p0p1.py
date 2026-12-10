"""P0/P1 + On Scene integration tests. Fixtures, mocked feeds, no network."""
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
DB="/tmp/test_va_p0p1_%d.db"%os.getpid()
for s in ("","-wal","-shm"):
 if os.path.exists(DB+s): os.remove(DB+s)
import app as appmod, indepth as idmod
appmod.DB_PATH=DB; appmod.app.config["TESTING"]=True
appmod.seedmod.load_seed=lambda db=None,seed_path=None:(0,0)
os.environ["ADMIN_PASSWORD"]="owner-test-password"
client=appmod.app.test_client(); PASSED=0
def check(name,ok):
 global PASSED; assert ok,name; PASSED+=1; print("ok -",name)
def add(**f):
 b={"name":"Test","category":"food","description":"Test.","phone":"336-555-0100","website":"","address":"","city":"Eden","county":"Rockingham","state":"NC","zip":"27288","hours":"","verified_on":"2026-12-10","last_checked":"2026-12-10","status":"verified","source":"test source","is_national":0,"hide_address":0,"audience":"everyone","help_types":"","languages":"","cost":"","service_zips":""}
 b.update(f)
 for n in idmod.INDEPTH_FIELDS: b[n]=idmod.normalize_field(n,b.get(n,""))
 with appmod.app.app_context():
  db=appmod.get_db(); cols=list(b)
  cur=db.execute("INSERT INTO resources (%s) VALUES (%s)"%(", ".join(cols),", ".join("?"*len(cols))),[b[c] for c in cols]);db.commit();return cur.lastrowid
SECRET="999 Secret Shelter Road"
winter=add(name="Eden Winter Shelter",category="shelter",description="Winter shelter cold weather.",help_types="winter_cold_weather_shelter,emergency_shelter",hours="Daily 6:00pm-7:00am",phone="336-555-0101",season_status="2026-27 confirmed",season_dates="Dec 1, 2026 - Mar 31, 2027",temp_threshold="Opens below 32F",check_in_time="6 PM",what_to_bring="Photo ID if you have it",check_method="website",source="shelter site",barriers={"no_id_needed":"yes"})
meal=add(name="Eden Hot Meal",help_types="hot_meal",phone="336-555-0102",hours="Daily 5:00pm-7:00pm",what_to_bring="Nothing")
pantry=add(name="Eden Pantry",help_types="food_pantry_groceries",phone="336-555-0103")
ce=add(name="Rockingham Coordinated Entry",category="shelter",description="Coordinated entry for homeless shelter. Call first.",help_types="emergency_shelter,homelessness",phone="336-555-0104")
dv=add(name="Rockingham DV Hotline",category="domestic_violence",description="Domestic violence hotline and shelter.",help_types="domestic_violence",address=SECRET,phone="336-555-0105",answers_24_7="yes",hours="24-hour hotline")
crisis=add(name="Rockingham Crisis Line",category="mental_health",help_types="crisis_suicide_help,mental_health",phone="336-555-0106",answers_24_7="yes",hours="24/7")
bhuc=add(name="Eden Behavioral Health Urgent Care",category="mental_health",description="Behavioral health urgent care. Walk-in. Law enforcement drop-off accepted.",help_types="mental_health,crisis_suicide_help",phone="336-555-0107",hours="24/7",answers_24_7="yes",drop_off="yes")
danville=add(name="Danville Test Shelter",category="shelter",description="Emergency shelter.",help_types="emergency_shelter",city="Danville",county="Danville",state="VA",zip="24541",phone="434-555-0108")
add(name="Danville Hidden DV",category="domestic_violence",description="Domestic violence shelter.",help_types="domestic_violence",city="Danville",county="Danville",state="VA",zip="24541",address=SECRET,phone="434-555-0109")
add(name="Rockingham DSS Benefits",category="other",help_types="food_benefits,public_benefits",phone="336-555-0110")
add(name="Current Parent Office",category="other",description="Current parent programs.",phone="336-555-0111")
add(name="=SUM(A1:A2) Closet",category="clothing",help_types="clothing",website="javascript:alert(1)",phone="336-555-0112",source="",last_checked="")
add(name="Eden Cooling Center",category="other",description="Cooling center.",help_types="cooling_center",phone="336-555-0113")
add(name="National Test Line",category="mental_health",city="",county="",state="US",zip="",is_national=1,phone="988",help_types="crisis_suicide_help")
add(name="Caswell Shelter No Door",category="shelter",help_types="emergency_shelter",county="Caswell",city="Yanceyville",zip="27379",phone="336-555-0114")
for i in range(30): add(name="Page Closet %02d"%i,category="clothing",help_types="clothing",county="Pagecounty",city="Page",zip="27000",phone="336-555-02%02d"%i)
class Feed:
 down=False
 def nws_alerts(self,area):
  if self.down:return {"status":"unavailable","area":area,"official_url":"https://www.weather.gov/","alerts":[],"message":"Weather alerts could not be loaded. Use the official link.","updated_label":""}
  return {"status":"ok","area":area,"official_url":"https://www.weather.gov/","updated_label":"Fetched now. NWS refreshes about every 5 minutes.","message":"","alerts":[{"event":"Cold Weather Advisory","headline":"Cold tonight","areas":"Rockingham","severity":"Moderate","expires":"tomorrow","instruction":"Dress warmly."}] if area=="NC" else []}
 def nws_tonight_low(self,lat,lon):
  if self.down:return {"status":"unavailable","official_url":"https://www.weather.gov/","message":"Forecast could not be loaded.","tonight":None,"updated_label":""}
  return {"status":"ok","official_url":"https://www.weather.gov/","place":"Eden","updated_label":"Fetched now.","message":"","tonight":{"name":"Tonight","low_f":28,"short_forecast":"Clear and cold","detailed_forecast":"Clear."}}
 def fema_disaster_shelters(self,state=None,disaster_mode=False):
  assert disaster_mode
  return {"status":"ok","message":"Disaster shelters only. Call first.","updated_label":"Fetched now.","shelters":[{"name":"Test Disaster Shelter","address":"1 Public Rd","city":"Eden","state":"NC","zip":"27288","status_as_sent":"Open","organization":"Red Cross"}]}
feed=Feed();appmod._onscene_client=feed
# public
r=client.get("/healthz");check("healthz plain",r.status_code==200 and r.data==b"ok\n")
r=client.get("/proof/NC/Rockingham");b=r.get_data(as_text=True)
check("public proof counts only",r.status_code==200 and "verified listings" in b and "Eden Winter Shelter" not in b and "336-555" not in b and SECRET not in b)
check("proof promises", "No paid placement" in b and "48 hours" in b)
for p in ["/tonight?zip=27288","/more","/border?zip=27288","/modes","/modes/patrol","/patrol-sheet/NC/Rockingham","/season-calendar","/benefits","/changes","/on-scene?zip=27288","/wellness"]:
 r=client.get(p);check("paid gate "+p,r.status_code==302 and b"Eden Winter" not in r.data)
client.post("/signup",data={"name":"Pro","organization":"County","work_email":"pro@test.gov","role":"Deputy","password":"pro-test-password"})
with appmod.app.app_context():
 db=appmod.get_db();db.execute("UPDATE professionals SET approved=1,paid=1");db.commit()
client.post("/login",data={"work_email":"pro@test.gov","password":"pro-test-password"})
r=client.get("/");b=r.get_data(as_text=True)
check("calm four choice nav",all(x in b for x in ("Tonight","Search","Situations","More")) and "On scene" not in b.split("</nav>")[0])
check("big targets mobile","min-height: 44px" in b and "big-choice" in b)
check("authenticated no-store",r.headers.get("Cache-Control")=="private, no-store")
# distance / border / DV
r=client.get("/search?zip=27288&sort=distance");b=r.get_data(as_text=True)
check("Eden surfaces Danville VA","Danville Test Shelter" in b and "about 14 miles" in b)
check("radius never narrows DV","Danville Hidden DV" not in b and SECRET not in b)
check("hidden first distance",b.find("Rockingham DV Hotline")<b.find("Eden Winter Shelter"))
check("DV no distance unit",appmod.distance_text("27288",{"category":"domestic_violence","zip":"27288","is_national":0,"hide_address":0})=="")
r=client.get("/border?zip=27288&help_type=emergency_shelter");check("border mode",b"Danville Test Shelter" in r.data and b"state line is not a filter" in r.data)
r=client.get("/zip/27288?sort=distance");check("zip distance Danville",b"Danville Test Shelter" in r.data and b"Nearest first" in r.data)
# search quality
b=client.get("/search?q=food+stamps").get_data(as_text=True);check("food stamps precise","Rockingham DSS Benefits" in b and "Eden Pantry" not in b)
b=client.get("/search?q=domestic+violence+shelter").get_data(as_text=True);check("DV shelter precise","Rockingham DV Hotline" in b and "Danville Test Shelter" not in b)
b=client.get("/search?q=rent").get_data(as_text=True);check("whole words","Current Parent Office" not in b)
b=client.get("/search?q=shelter+27288").get_data(as_text=True);check("text ZIP","Eden Winter Shelter" in b and "Danville Test Shelter" in b)
b=client.get("/search?q=sheltar").get_data(as_text=True);check("did you mean chips","Did you mean" in b and "Showing:" in b)
b=client.get("/search?q=zzzzqq").get_data(as_text=True);check("useful zero", "Call 211" in b and "Tonight" in b)
b=client.get("/search?county=Pagecounty&help_type=clothing").get_data(as_text=True);check("pagination 25","30 results" in b and len(set(re.findall(r"Page Closet \d+",b)))==25 and "More results" in b)
b=client.get("/search?county=Pagecounty&help_type=clothing&page=2").get_data(as_text=True);check("pagination page2",len(set(re.findall(r"Page Closet \d+",b)))==5)
b=client.get("/search?q=shelter&county=Rockingham").get_data(as_text=True);check("CE banner","Start here for shelter" in b and "Rockingham Coordinated Entry" in b)
b=client.get("/search?q=shelter&county=Caswell").get_data(as_text=True);check("CE missing honest","No verified Coordinated Entry" in b or "does not have a verified" in b)
# tonight
r=client.get("/tonight?zip=27288");b=r.get_data(as_text=True)
check("tonight one tap",all(x in b for x in ("Eden Winter Shelter","Eden Hot Meal","Rockingham Crisis Line","Rockingham Coordinated Entry","Cold Weather Advisory","28")))
check("threshold call confirm","may be met" in b and "call to confirm" in b.lower() and "shelter is open because" not in b.lower())
check("tonight docs expiry","Photo ID if you have it" in b and "Do not use after" in b and "verifiedaid.org" in b)
check("call script","What to say when you call" in b and "No client information is stored" in b)
feed.down=True;b=client.get("/tonight?zip=27288").get_data(as_text=True)
check("feed down graceful","could not be loaded" in b and "Eden Winter Shelter" in b);feed.down=False
# pages
for p,needle in [("/more","What changed this week"),("/modes","Police"),("/modes/patrol?zip=27288","Printable county sheet"),("/modes/school","School"),("/modes/jail-release","Jail"),("/modes/er-discharge","discharge"),("/modes/ems","EMS"),("/season-calendar?state=NC&county=Rockingham","Eden Winter Shelter"),("/benefits?state=NC&topic=snap&county=Rockingham","ePASS"),("/wellness","For you")]:
 r=client.get(p);check("page "+p,r.status_code==200 and needle.lower() in r.get_data(as_text=True).lower())
b=client.get("/patrol-sheet/NC/Rockingham?large=1").get_data(as_text=True)
check("patrol sheet", "Do not use after" in b and "verifiedaid.org" in b and "font-size: 1.35rem" in b and SECRET not in b)
b=client.get("/on-scene?zip=27288").get_data(as_text=True)
check("on scene","Behavioral Health Urgent Care" in b and "Cold Weather Advisory" in b and "Test Disaster Shelter" not in b)
check("never list absent",not any(x in b.lower() for x in ("scanner feed","mugshot","unit locations","er wait","tow vendors")))
b=client.get("/on-scene?zip=27288&disaster=1").get_data(as_text=True)
check("FEMA disaster only no capacity","Test Disaster Shelter" in b and "capacity" not in b.lower())
# source/safe/Spanish
b=client.get("/search?county=Rockingham&help_type=clothing").get_data(as_text=True)
check("missing source named safe href","source not recorded" in b.lower() and "javascript:alert" not in b)
client.get("/language/es");b=client.get("/tonight").get_data(as_text=True);check("Spanish chrome","Plan para esta noche" in b or "Esta noche" in b)
client.get("/language/en")
# admin phone/changes/CSV
client.post("/admin/login",data={"password":"owner-test-password"})
b=client.get("/admin/phone-checks?state=NC&county=Rockingham").get_data(as_text=True)
check("phone queue","Eden Winter Shelter" in b and "makes no calls" in b)
r=client.post("/admin/resource/%d/phone-checked"%winter,data={"checked_on":"2999-01-01"});check("future phone rejected",r.status_code==302)
client.post("/admin/resource/%d/phone-checked"%winter,data={"checked_on":"2026-12-10"})
with appmod.app.app_context():
 db=appmod.get_db();row=db.execute("SELECT check_method,last_checked FROM resources WHERE id=?",(winter,)).fetchone()
 log=db.execute("SELECT COUNT(*) n FROM admin_actions WHERE action='listing phone-checked'").fetchone()["n"]
check("phone checked audit",row["check_method"]=="phone" and row["last_checked"]=="2026-12-10" and log==1)
client.post("/admin/changes/refresh")
with appmod.app.app_context():
 db=appmod.get_db();db.execute("UPDATE resources SET phone='336-555-0999' WHERE id=?",(meal,));db.commit()
client.post("/admin/changes/refresh")
b=client.get("/changes?state=NC&county=Rockingham").get_data(as_text=True)
check("what changed week","What changed this week" in b and "Eden Hot Meal" in b and SECRET not in b)
b=client.get("/admin/export/NC/Rockingham.csv").get_data(as_text=True)
check("CSV formula and DV","'=SUM" in b and SECRET not in b)
# checker no stamp
import check_resources as chk
with appmod.app.app_context():
 db=appmod.get_db();db.execute("UPDATE resources SET last_checked='2020-01-01' WHERE id=?",(pantry,));db.commit()
chk.run_check(DB,fetch=lambda u:None,check_date="2026-12-10")
with appmod.app.app_context():
 db=appmod.get_db();v=db.execute("SELECT last_checked FROM resources WHERE id=?",(pantry,)).fetchone()["last_checked"]
check("no website not stamped",v=="2020-01-01")
print("\n%d checks passed."%PASSED)
