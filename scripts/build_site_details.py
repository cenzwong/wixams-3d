#!/usr/bin/env python3
"""
Deterministic publisher for Wixams site-plan garden & landscape details.
Reads data-src/digitised/site_details_digitised.json and writes compact
public/data/site-details.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from digitise_site_details import poly_centroid
import road_clipping as rc
from collections import defaultdict

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data-src" / "digitised" / "site_details_digitised.json"
DST = REPO / "public" / "data" / "site-details.json"


def trace_larch_drive(data):
    """Trace the three blue houses on the 1B Larch Drive frontage."""
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    homes = {int(p["plotNumber"]): p for p in plots if p["id"] in
             ("V2-BARRATT-378", "V2-BARRATT-379", "V2-BARRATT-380")}

    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1090+x/2,470+y/2)]

    # Coordinates on the 200% crop of the original sheet.
    tails = {
        378: [(274,324),(275,366),(202,342),(177,290)],
        379: [(373,347),(369,393),(280,368),(274,324)],
        380: [(472,375),(454,422),(369,393),(373,347)],
    }
    bays = {
        378: [(280,145),(310,157),(340,170),(322,217),(292,205),(262,192)],
        379: [(340,170),(371,183),(401,196),(383,243),(353,230),(322,217)],
        380: [(465,220),(493,231),(522,243),(505,287),(477,276),(449,265)],
    }
    for n,p in homes.items():
        pts = p["footprint"][:2] + [pt(*q) for q in tails[n]]
        cleaned = []
        for q in pts:
            if not cleaned or sum((a-b)**2 for a,b in zip(q,cleaned[-1])) >= 0.25:
                cleaned.append(q)
        if sum((a-b)**2 for a,b in zip(cleaned[0],cleaned[-1])) < 0.25:
            cleaned.pop()
        pts = cleaned
        area = abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(n),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d,e,f=bays[n]
        for i,ring in enumerate(((a,b,e,f),(b,c,d,e))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in ring]))


def trace_larch_side_bays(data):
    """Numbered tandem bays behind the 307 and 308 houses."""
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    for number, corners in {
        307: [(1539.5,365.8),(1558.8,373.2),(1539,429),(1518.6,422.2)],
        308: [(1560,375),(1573.4,379.6),(1556.2,434.6),(1540,429)],
        309: [(1625,361),(1639.25,365.25),(1619.25,418.75),(1605.25,415.25)],
    }.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-31B-"+str(number) or
               p["id"]=="V2-BARRATT-"+str(number))
        a,b,c,d=[tuple(round(v,2) for v in apply_tf(tf,*q)) for q in corners]
        m=tuple((u+v)/2 for u,v in zip(a,d))
        n=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_blue(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,970+x/3,580+y/3)]
    tails={405:[(205,100),(135,80)],403:[(355,190),(205,100)]}
    for number,tail in tails.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="N",
            geometryNote="Indicative enclosure from Barratt 1B Hazel Road."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    # Parking labels on the 400% crop, with one polygon per labelled bay.
    bays = {
        405: [[(0,207),(64,170),(85,207),(20,245)],
              [(20,245),(85,207),(106,245),(42,283)]],
        403: [[(42,283),(106,245),(128,283),(64,321)],
              [(64,321),(128,283),(150,321),(86,359)]],
    }
    for number, rings in bays.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        for i,ring in enumerate(rings):
            coords=[tuple(round(v,2) for v in apply_tf(tf,970+x/4,610+y/4)) for x,y in ring]
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=coords))


def trace_r8_132(data):
    from georef_utils import apply_tf
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-132")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1650+x/5,245+y/5)]
    pts=p["footprint"][:2]+[pt(350,285),pt(245,390)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-R8-132",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=0,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt R8/R9 sales sheet."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=[pt(*q) for q in [(410,280),(450,240),(600,390),(560,430)]]
    m=tuple((u+v)/2 for u,v in zip(a,d))
    n=tuple((u+v)/2 for u,v in zip(b,c))
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_r8_130(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-R8-130")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1580+x/5,260+y/5)]
    pts=p["footprint"][:2]+[pt(300,330),pt(240,390)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-R8-130",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=1,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt R8/R9 sales sheet."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=[pt(*q) for q in [(330,385),(375,420),(270,560),(225,525)]]
    m=tuple((u+v)/2 for u,v in zip(a,d))
    n=tuple((u+v)/2 for u,v in zip(b,c))
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_r8_next(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1600+x/6,200+y/6)]
    traces = {
        127: ([(620,365),(555,425)], [(270,242),(310,204),(485,376),(445,418)]),
        128: ([(505,580),(425,650)], [(230,280),(270,242),(445,418),(405,460)]),
        129: ([(425,650),(355,725)], [(12,510),(76,475),(218,651),(154,686)]),
    }
    for number,(tail,bay) in traces.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-R8-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-R8-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt R8/R9 sales sheet."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(*q) for q in bay]
        m=tuple((u+v)/2 for u,v in zip(a,d))
        n=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))







def trace_r8_138_bay(data):
    from georef_utils import apply_tf
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    p=next(p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
           if p["id"]=="V2-BARRATT-138")
    data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=1,
        sitePlanId=p["sitePlanId"],pts=[[round(v,2) for v in apply_tf(tf,*q)]
        for q in [(1550,386),(1557,379),(1568,390),(1561,397)]]))

def trace_r8_south_frontage(data):
    from georef_utils import apply_tf
    from digitise_site_details import compass_dir
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    # Replace the inferred 217 lawn with the three source-traced gardens.
    data["gardens"]=[g for g in data["gardens"] if g["id"]!="GDN-1220"]
    gardens={
        217: [(310,483),(328,483),(328,529),(314,529),(310,525)],
        218: [(328,483),(345,483),(345,529),(328,529)],
        219: [(345,483),(363,483),(363,529),(345,529)],
        222: [(372,465),(394,447),(397,465),(417,479),(404,484),(372,484)],
        223: [(372,506),(410,505),(418,522),(418,534),(394,532),(372,530)],
        224: [(394,532),(418,534),(429,569),(395,568)],
        225: [(395,568),(429,569),(433,585),(428,598),(395,596)],
        236: [(515,298),(555,294),(562,318),(522,324)],
        237: [(522,324),(562,318),(568,345),(529,352)],
        238: [(529,359),(568,351),(574,375),(535,383)],
        239: [(535,383),(574,375),(581,397),(543,405)],
        240: [(543,405),(581,397),(587,418),(548,423)],
        241: [(548,423),(587,418),(592,441),(554,443)],
        242: [(555,450),(596,445),(597,466),(560,469)],
        243: [(560,469),(597,466),(598,496),(566,491)],
        244: [(613,419),(650,419),(650,454),(613,454)],
        245: [(697,499),(733,499),(733,524),(698,520)],
        246: [(697,471),(733,473),(733,498),(697,498)],
        247: [(692,425),(734,425),(735,448),(696,454)],
        265: [(820,443),(850,443),(850,478),(822,478)],
        266: [(850,443),(900,443),(900,478),(888,478),(861,477),(850,478)],
        267: [(900,443),(938,443),(938,482),(915,482),(900,478)],
        268: [(938,443),(952,443),(952,484),(933,483),(938,482)],
        269: [(952,443),(984,443),(984,485),(969,485),(949,484),(952,484)],
        270: [(987,443),(1036,443),(1036,488),(1023,488),(996,488),(987,485)],
        271: [(1036,443),(1075,443),(1075,491),(1049,491),(1036,488)],
        272: [(1000,405),(1039,405),(1039,440),(1000,440)],
        273: [(1000,371),(1042,371),(1041,402),(1000,405)],
        287: [(1232,67),(1280,64),(1281,107),(1249,109)],
        288: [(1281,64),(1316,62),(1317,104),(1285,106),(1281,107)],
        289: [(1317,62),(1352,60),(1353,101),(1321,103),(1319,104)],
        290: [(1353,60),(1380,59),(1381,98),(1360,99),(1355,101)],
        291: [(1380,59),(1400,58),(1401,97),(1381,98)],
        292: [(1492,52),(1535,49),(1536,73),(1494,73)],
        293: [(1494,73),(1536,73),(1537,99),(1495,95)],
        294: [(1495,101),(1540,100),(1540,124),(1497,124)],
        295: [(1497,124),(1540,124),(1542,148),(1499,145)],
        234: [(326,346),(350,346),(350,361),(358,362),(358,385),(329,386),(326,381)],
        235: [(325,294),(354,294),(354,331),(325,331)],
        333: [(1321,394),(1329,390),(1350,396),(1345,411),(1334,420),(1321,420)],
        338: [(1481,162),(1520,154),(1510,174),(1490,184),(1480,175)],
        # Reuse the source-roof endpoints at the rear wall and common 328/329
        # lawn divider; the previous vertices crossed both roof outlines.
        328: [(1227,266),(1240,270),(1260,265),(1263,288),(1233,296)],
        329: [(1267,258),(1286,255),(1289,282),(1263,288),(1260,265)],
        335: [(1332,254),(1355,252),(1356,290),(1332,291)],
        336: [(1355,252),(1376,251),(1378,288),(1356,290)],
        135: [(1619,480),(1628,478),(1633,485),(1627,489),(1619,487)],
        136: [(1567,438),(1582,427),(1600,444),(1585,451),(1568,448)],
        137: [(1534,420),(1551,416),(1560,428),(1551,435),(1535,433)],
        139: [(1546,458),(1565,461),(1562,477),(1542,474)],
        140: [(1542,474),(1562,477),(1559,485),(1545,497),(1534,492)],
        141: [(1516,528),(1535,525),(1541,550),(1507,540)],
        142: [(1507,540),(1531,548),(1525,571),(1499,554)],
        143: [(1472,576),(1488,582),(1490,596),(1459,589)],
        144: [(1459,589),(1472,598),(1460,615),(1446,601)],
        145: [(1402,633),(1419,620),(1427,641),(1414,655),(1393,650)],
        146: [(1389,688),(1410,684),(1412,730),(1387,732)],
        147: [(1415,689),(1442,693),(1449,724),(1417,731)],
        148: [(1442,663),(1478,665),(1482,671),(1457,690),(1444,686)],
        149: [(1480,648),(1496,636),(1512,647),(1492,673),(1482,671)],
        150: [(1500,611),(1520,597),(1540,611),(1515,633)],
        151: [(1538,603),(1548,590),(1563,582),(1550,608)],
        152: [(1550,551),(1564,535),(1587,546),(1573,582),(1550,571)],
        153: [(1573,510),(1585,501),(1593,511),(1595,536),(1578,539)],
        154: [(1304,706),(1343,706),(1343,730),(1319,730),(1319,745),(1304,745)],
        156: [(1251,676),(1290,676),(1290,708),(1251,708)],
        157: [(1210,662),(1249,665),(1249,705),(1210,704)],
        158: [(1168,659),(1207,662),(1207,704),(1168,703)],
        159: [(1126,657),(1165,660),(1165,703),(1126,701)],
        160: [(1084,655),(1123,658),(1123,701),(1084,700)],
        161: [(1043,662),(1080,664),(1080,700),(1043,700)],
        162: [(1008,642),(1024,642),(1041,663),(1032,674),(1000,650)],
        163: [(990,658),(999,651),(1032,675),(1032,699),(990,699)],
        164: [(960,703),(988,703),(988,733),(960,735)],
        165: [(1000,704),(1041,705),(1041,737),(1000,738)],
        166: [(1056,705),(1096,706),(1096,739),(1055,740)],
        167: [(1109,706),(1135,708),(1135,742),(1109,742)],
        168: [(1160,708),(1185,710),(1185,742),(1160,742)],
        169: [(1199,710),(1236,713),(1236,745),(1199,744)],
        170: [(1252,714),(1289,717),(1289,751),(1252,751)],
        185: [(820,602),(853,602),(853,624),(820,624)],
        186: [(820,625),(852,625),(852,653),(820,653)],
        188: [(820,654),(852,654),(852,680),(820,680)],
        189: [(865,690),(892,690),(892,727),(865,730)],
        190: [(810,689),(848,690),(848,734),(810,732)],
        191: [(759,687),(796,688),(796,727),(757,725)],
        192: [(705,686),(744,687),(744,723),(705,721)],
        193: [(659,699),(690,706),(690,717),(655,708)],
        204: [(471,640),(470,634),(489,632),(495,644)],
        205: [(380,595),(418,598),(421,619),(410,623),(386,616),(382,632),(376,630)],
        206: [(308,565),(350,566),(346,593),(323,599),(297,603),(301,589)],
        207: [(251,552),(289,556),(285,599),(244,591)],
        208: [(208,543),(240,547),(237,579),(207,575)],
        209: [(149,519),(190,526),(185,561),(145,557)],
        210: [(83,506),(132,513),(122,551),(100,538),(82,535)],
        214: [(205,483),(230,483),(229,524),(204,524)],
        215: [(250,483),(270,484),(270,522),(250,522)],
        216: [(270,484),(290,484),(290,522),(270,522)],
        195: [(550,656),(584,653),(581,673),(558,675),(549,669)],
        196: [(533,601),(559,599),(566,625),(538,625)],
        197: [(570,588),(588,583),(600,590),(602,624),(568,630)],
        198: [(608,605),(643,614),(640,644),(608,640)],
        199: [(648,617),(680,628),(676,653),(644,645)],
        200: [(681,628),(712,638),(707,662),(677,653)],
        201: [(715,645),(750,651),(746,680),(710,673)],
        202: [(764,648),(803,649),(803,685),(764,686)],
        319: [(1187,425),(1187,446),(1230,446),(1231,425)],
        320: [(1188,406),(1187,425),(1231,425),(1232,405)],
        321: [(1189,382),(1188,400),(1232,402),(1232,382)],
        322: [(1190,365),(1189,382),(1232,382),(1232,365)],
        330: [(1232,421),(1253,422),(1253,458),(1232,457)],
        331: [(1253,422),(1275,423),(1278,459),(1253,458)],
        332: [(1279,425),(1306,426),(1310,460),(1278,459)],
    }
    for n,ring in gardens.items():
        p=next(p for p in plots if p["id"] in (f"V2-BARRATT-{n}",f"V2-BARRATT-R8-{n}"))
        pts=[pt(q) for q in ring]
        if n == 196:
            # The source lawn starts at the rear wall. Use the registered
            # wall endpoints to avoid a thin overlap with the roof.
            pts=[p["footprint"][-1],p["footprint"][-2],pt((566,625)),pt((538,625))]
        if n in (319, 320, 321, 322):
            # Use the registered rear wall as the shared garden edge.
            f=p["footprint"]
            pts=[f[1],f[2],pts[2],pts[3]]
        if n in (330, 331, 332):
            f=p["footprint"]
            pts=[f[3],f[2],pts[2],pts[3]]
        if n == 154:
            f=p["footprint"]
            pts=[f[3],f[2],f[1],f[0],pt((1304,706)),pt((1343,706))]
        elif n == 237:
            f=p["footprint"]
            pts=[f[2],f[1],pt((562,318)),pt((568,345))]
        elif n == 245:
            f=p["footprint"]
            pts=[f[0],f[3],pt((698,520)),pt((697,499))]
        elif n == 265:
            f=p["footprint"]
            pts=[f[0],f[1],pt((850,478)),pt((850,443)),pt((820,443))]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        a=p["orientationDeg"]+180
        aspect,direction=compass_dir(math.sin(math.radians(a)),-math.cos(math.radians(a)))
        data["gardens"].append(dict(id=f"GDN-R8-{n}",plotId=p["id"],pts=pts,areaM2=round(area,1),
            sitePlanId=p["sitePlanId"],tone=n%3,aspectDeg=aspect,aspectDir=direction,
            geometryNote="Indicative lawn from the R8/R9 sheet. Legal boundaries unverified."))
        for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
            if (n in (319, 320, 321, 322, 330, 331, 332) and i == 0) or (n == 154 and i < 3):
                continue
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))


def trace_r8_numbered_bays(data):
    """Numbered parking courts on the R8 sheet, in source-image pixels."""
    from georef_utils import apply_tf
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    bays={
        292: [[(1426,61),(1448,59),(1449,69),(1427,71)],
              [(1427,71),(1449,69),(1450,79),(1428,81)]],
        293: [[(1428,81),(1450,79),(1451,89),(1429,91)],
              [(1429,91),(1451,89),(1452,99),(1430,101)]],
        294: [[(1434,106),(1457,104),(1458,115),(1435,117)],
              [(1435,117),(1458,115),(1459,126),(1436,128)]],
        295: [[(1446,148),(1468,147),(1469,160),(1447,161)],
              [(1468,147),(1490,146),(1491,159),(1469,160)]],
    }
    # Bellflower Road, two rows per court. Trace each printed pair
    # across the diagonal frontage, preserving the shared divider.
    for n,a,b,c,d in [
        (136,(1601,450),(1632,419),(1641,428),(1610,459)),
        (135,(1610,459),(1641,428),(1649,436),(1618,468)),
        (138,(1545,390),(1572,362),(1581,371),(1553,398)),
        (137,(1553,398),(1581,371),(1590,379),(1562,407)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        if n == 135:
            # The two printed bays end beside the L-shaped roof. Inset the
            # roof-facing edge by a source pixel to retain the dark outline.
            bottom=(1633,450.5)
            bays[n]=[[a,top,bottom,d],[top,b,(1648,434),bottom]]
        else:
            bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # The 146 parking marks overlap OSM garage 1502853447. Leave
    # them unassigned until the garage and sales-sheet identities agree.
    # Sunflower Road 147 has a diagonal pair.
    a,b,c,d=(1458,738),(1473,727),(1490,744),(1475,760)
    top=((a[0]+b[0])/2,(a[1]+b[1])/2)
    bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
    bays[147]=[[a,top,bottom,d],[top,b,c,bottom]]
    # R8 adjacent courts with two separately printed plot labels.
    for n,a,b,c,d in [
        (148,(1496,721),(1515,707),(1528,721),(1509,737)),
        (149,(1530,690),(1545,675),(1558,689),(1543,704)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # R8 courts at the bend, each with two printed spaces.
    for n,a,b,c,d in [
        (150,(1554,659),(1572,645),(1588,660),(1569,675)),
        (151,(1589,620),(1600,606),(1616,619),(1604,635)),
        (152,(1608,594),(1619,584),(1634,596),(1622,611)),
        (153,(1600,494),(1632,508),(1641,519),(1609,505)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # Sunflower Road courts, including tandem spaces beside plot 154.
    for n,x0,y0,x1,y1 in [
        (154,1290,737,1303,779),(162,1027,594,1040,635),
        (156,1267,609,1290,629),(157,1209,604,1233,625),
        (158,1167,602,1190,622),(159,1126,599,1150,620),
        (160,1085,596,1110,617),(161,1044,594,1075,613),
    ]:
        if n in (154,162):
            mid=(y0+y1)/2
            bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                     [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
        elif n == 155:
            mid=(y0+y1)/2
            bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                     [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
        else:
            mid=(x0+x1)/2
            bays[n]=[[(x0,y0),(mid,y0),(mid,y1),(x0,y1)],
                     [(mid,y0),(x1,y0),(x1,y1),(mid,y1)]]
    # Orchid Way and the southern frontage. Each strip has two
    # tandem marks, including the paired 167/168 court.
    for n,x0,y0,x1,y1 in [
        (163,963,671,987,696),(164,984,730,997,773),
        (165,1039,735,1050,779),(166,1093,737,1107,780),
        (167,1137,737,1147,779),(168,1147,737,1158,779),
        (169,1187,737,1197,780),(170,1238,745,1249,782),
    ]:
        mid=(y0+y1)/2
        bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                 [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
    # The lower 163 mark intersects the registered OSM structure.
    bays[163]=bays[163][:1]
    # R8 western courts. Follow the printed dividers, including tandem strips.
    for n,x0,y0,x1,y1,axis in [
        (185,805,578,830,600,"x"),
        (186,861,624,898,636,"x"),
        (188,858,676,898,690,"x"),
        (189,849,722,863,757,"y"),
        (190,798,720,807,758,"y"),
        (191,745,715,755,756,"y"),
        (192,692,710,705,753,"y"),
    ]:
        if axis == "x":
            mid=(x0+x1)/2
            bays[n]=[[(x0,y0),(mid,y0),(mid,y1),(x0,y1)],
                     [(mid,y0),(x1,y0),(x1,y1),(mid,y1)]]
        else:
            mid=(y0+y1)/2
            bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                     [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
    a,b,c,d=(641,698),(655,701),(644,742),(630,739)
    m=(635.5,718.5)
    q=(649.5,721.5)
    bays[193]=[[a,b,q,m],[m,q,c,d]]
    # Two diagonal courts along the Bellflower Road bend.
    for n,a,b,c,d in [
        (142,(1463,534),(1497,556),(1490,565),(1456,543)),
        (143,(1456,543),(1490,565),(1483,574),(1449,552)),
        (144,(1420,575),(1446,602),(1438,610),(1412,583)),
        (145,(1412,583),(1438,610),(1430,619),(1404,592)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # Bellflower Road: the court above 139 and the two rows below
    # 140 carry separate printed plot numbers on the R8 sales sheet.
    for n,a,b,c,d in [
        (139,(1505,431),(1550,445),(1546,456),(1501,445)),
        (140,(1498,481),(1534,492),(1530,501),(1494,490)),
        (141,(1494,490),(1530,501),(1526,510),(1490,499)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # Two separately numbered spaces per home along the northern court.
    for n,x0,y0,x1,y1 in [
        (287,1258,149,1282,176),(288,1293,148,1317,175),
        (289,1335,147,1358,173),(290,1359,146,1380,172),
        (291,1381,145,1401,170),
    ]:
        mid=(x0+x1)/2
        bays[n]=[[(x0,y0),(mid,y0),(mid,y1),(x0,y1)],
                 [(mid,y0),(x1,y0),(x1,y1),(mid,y1)]]
    # The southern court has tandem spaces beside each roof.
    for n,x0,y0,x1,y1 in [
        (265,850,479,860,519),(266,889,479,900,520),
        (267,901,483,913,523),(268,984,489,995,527),
        (269,970,486,983,527),(270,1025,489,1037,530),
        (271,1038,490,1048,529),
    ]:
        mid=(y0+y1)/2
        bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                 [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
    for n,x0,y0,x1,y1 in [(272,1040,441,1078,452),(273,1041,403,1080,413)]:
        mid=(x0+x1)/2
        bays[n]=[[(x0,y0),(mid,y0),(mid,y1),(x0,y1)],
                 [(mid,y0),(x1,y0),(x1,y1),(mid,y1)]]
    # Two marked spaces run along the west-facing edge of each R8 roof.
    # Use the source edge direction to preserve the bend of Magnolia Way.
    for n,a,b in [
        (236,(478,308),(485,333)),(237,(486,336),(492,362)),
        (238,(496,367),(500,392)),(239,(500,392),(503,409)),
        (240,(508,413),(512,433)),(241,(512,433),(517,453)),
        (242,(520,458),(525,478)),
    ]:
        # Leave a small gap to the roof and use the same divider for both bays.
        a=(a[0]-2,a[1]+1)
        b=(b[0]-2,b[1]-1)
        m=((a[0]+b[0])/2,(a[1]+b[1])/2)
        def west(q):
            return (q[0]-17,q[1]+4)
        bays[n]=[[west(a),a,m,west(m)],[west(m),m,b,west(b)]]
    bays[196]=[[(536,629),(559,626),(561,637),(537,641)],
               [(537,641),(561,637),(563,650),(539,654)]]
    bays[195]=[[(586,670),(600,669),(601,691),(588,692)],
               [(588,692),(601,691),(604,713),(590,714)]]
    # Northern side of the western court, following the printed bays.
    for n,a,b,c,d in [
        (198,(616,550),(640,556),(637,573),(612,568)),
        (199,(650,556),(675,562),(671,579),(648,574)),
        (200,(691,568),(715,574),(711,593),(687,587)),
        (201,(725,576),(751,582),(747,600),(721,595)),
        (202,(761,584),(790,586),(790,602),(761,600)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # Parking beside the western access on Magnolia Way.
    bays[206]=[[(354,590),(365,589),(367,607),(355,608)],
               [(365,589),(377,588),(379,606),(367,607)]]
    # The two 207 labels sit between the orange and purple roofs.
    # Follow the angled strip and leave the roof outlines clear.
    bays[207]=[[(285,594),(298,598),(293,615),(281,611)],
               [(281,611),(293,615),(289,636),(278,632)]]
    # Plot 204 is the eastern tandem strip beside the peach roof.
    # The four 205 labels in the adjoining court need a separate review.
    bays[204]=[[(445,637),(457,640),(453,659),(441,656)],
               [(441,656),(453,659),(449,678),(437,675)]]
    # Four 205 labels occupy the two western columns of the court.
    # Keep the 204 strip separate and inset the roof-facing corners.
    bays[205]=[[(425,635),(436,638),(432,654),(421,651)],
               [(421,651),(432,654),(428,672),(418,669)],
               [(436,638),(444,640),(440,657),(432,654)],
               [(432,654),(440,657),(436,675),(428,672)]]
    # The 243 tandem strip is east of the lawn, beside the peach roof.
    bays[243]=[[(602,454),(612,454),(611,474),(601,474)],
               [(601,474),(611,474),(610,494),(600,494)]]
    # The paired 311/312 court has two rows with a shared divider.
    for n,a,b,c,d in [
        (311,(1377,450),(1405,474),(1398,481),(1370,457)),
        (312,(1370,457),(1398,481),(1391,488),(1363,464)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    bays[313]=[[(1338,489),(1345,482),(1358,497),(1351,504)],
               [(1351,504),(1358,497),(1372,513),(1365,520)]]
    for n,left,right,top,bottom in [
        (314,1290,1300,507,549),
        (315,1250,1259,503,544),
        (316,1239,1248,502,543),
        (317,1199,1210,499,541),
        (318,1149,1159,498,538),
    ]:
        mid=(top+bottom)/2
        bays[n]=[[(left,top),(right,top),(right,mid),(left,mid)],
                 [(left,mid),(right,mid),(right,bottom),(left,bottom)]]
    for n,a,b,c,d in [
        (304,(1527,220),(1555,241),(1550,247),(1522,226)),
        (306,(1477,263),(1508,283),(1502,290),(1471,270)),
        (307,(1470,272),(1501,292),(1495,297),(1464,277)),
        (308,(1426,317),(1460,330),(1454,335),(1421,326)),
        (309,(1410,370),(1449,384),(1446,390),(1407,376)),
        (310,(1397,413),(1432,423),(1428,433),(1392,421)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    # The grey court has two columns, each with two separately numbered bays.
    for n,a,b,c,d in [
        (327,(1201,226),(1213,224),(1222,266),(1210,269)),
        (328,(1214,224),(1224,222),(1234,262),(1223,265)),
    ]:
        m=((a[0]+d[0])/2,(a[1]+d[1])/2)
        k=((b[0]+c[0])/2,(b[1]+c[1])/2)
        # 327's lower bay overlaps OSM building 1502853474. Keep it
        # withheld until the detached garage position is reconciled.
        bays[n]=[[a,b,k,m]] if n == 327 else [[a,b,k,m],[m,k,c,d]]
    # Western end of the R8 frontage.
    bays[210]=[[(121,540),(133,543),(128,559),(116,556)],
               [(133,543),(145,546),(140,562),(128,559)]]
    bays[209]=[[(182,565),(190,569),(184,587),(176,583)],
               [(176,583),(184,587),(178,607),(170,603)]]
    bays[208]=[[(235,586),(243,590),(237,608),(229,604)],
               [(229,604),(237,608),(230,627),(222,623)]]
    # Angled courts at the Magnolia Way turn.
    for n,a,b,c,d in [
        (222,(407,485),(453,476),(454,486),(409,496)),
        (223,(421,524),(463,513),(465,523),(423,533)),
        (224,(423,533),(465,523),(468,535),(426,547)),
        (225,(438,586),(478,577),(481,587),(440,597)),
    ]:
        top=((a[0]+b[0])/2,(a[1]+b[1])/2)
        bottom=((d[0]+c[0])/2,(d[1]+c[1])/2)
        bays[n]=[[a,top,bottom,d],[top,b,c,bottom]]
    bays[214]=[[(235,445),(248,445),(248,464),(235,464)],
               [(235,464),(248,464),(248,483),(235,483)]]
    # Shared parking court behind the 215–219 terrace. The printed
    # numbers identify each row, including the non-sequential 218/217/219.
    for n,x0,y0,x1,y1 in [
        (215,240,526,284,539),(216,240,539,284,552),
        (218,320,530,365,542),(217,320,542,365,554),(219,320,554,365,566),
    ]:
        mid=(x0+x1)/2
        bays[n]=[[(x0,y0),(mid,y0),(mid,y1),(x0,y1)],
                 [(mid,y0),(x1,y0),(x1,y1),(mid,y1)]]
    # The three tandem courts and the adjacent side-by-side pair.
    for n,x0,y0,x1,y1 in [(244,651,455,664,493),(245,665,455,678,494),(246,681,455,695,495)]:
        mid=(y0+y1)/2
        bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                 [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
    bays[247]=[[(735,450),(755,450),(755,468),(735,468)],
               [(755,450),(775,450),(775,468),(755,468)]]
    # The two bays below 234 and the angled pair north of 333.
    # Plot 235 occupies the two separately labelled northern bays.
    # Reuse the divider and southern edge of the adjacent 234 row.
    bays[235]=[[(355,333),(378,333),(378,346),(359,346)],
               [(378,333),(396,333),(397,346),(378,346)]]
    # The 319–322 strip has two numbered spaces per plot. The V
    # spaces between 319 and 320 are visitor spaces and stay unassigned.
    for n,x0,y0,x1,y1 in [
        (322,1128,348,1146,368),(321,1128,369,1146,389),
        (320,1120,400,1140,420),
    ]:
        mid=(y0+y1)/2
        bays[n]=[[(x0,y0),(x1,y0),(x1,mid),(x0,mid)],
                 [(x0,mid),(x1,mid),(x1,y1),(x0,y1)]]
    # The 319 marks overlap an unassigned OSM building in this registration.
    # Retain them for review until that building is identified.
    bays[234]=[[(359,346),(378,346),(378,359),(359,359)],
               [(378,346),(397,346),(397,359),(378,359)]]
    # The north court has two 336 labels along the western column.
    # The neighbouring eastern column belongs to 337.
    bays[336]=[[(1376,201),(1387,201),(1388,225),(1377,225)],
               [(1377,225),(1388,225),(1389,249),(1378,249)]]
    # The lower space beside the 334 roof is printed 336 on the sheet.
    # Keep it with 336's two northern spaces; the 334 lawn has no marked bay here.
    bays[336].append([(1325,323),(1344,323),(1344,334),(1325,334)])
    # One 335 label on the court west of the yellow roof.
    bays[335]=[[(1324,294),(1345,294),(1345,307),(1324,307)]]
    # The eastern column is labelled 337 beside the angled roof.
    bays[337]=[[(1387,201),(1398,201),(1399,225),(1388,225)],
               [(1388,225),(1399,225),(1400,249),(1389,249)]]
    bays[330]=[[(1238,355),(1247,355),(1247,373),(1238,373)],
               [(1247,355),(1256,355),(1256,373),(1247,373)]]
    bays[331]=[[(1256,355),(1265,355),(1265,373),(1256,373)],
               [(1265,355),(1274,355),(1274,373),(1265,373)]]
    bays[332]=[[(1309,381),(1320,381),(1320,403),(1309,403)],
               [(1309,403),(1320,403),(1320,425),(1309,425)]]
    bays[333]=[[(1330,339),(1346,343),(1343,353),(1327,349)],
               [(1346,343),(1362,348),(1359,358),(1343,353)]]
    bays[338]=[[(1451,195),(1463,204),(1456,214),(1444,205)],
               [(1444,205),(1456,214),(1449,223),(1437,214)]]
    for n,rings in bays.items():
        p=next(p for p in plots if p["parcel"]=="r8-r9" and p["id"] in (f"V2-BARRATT-R8-{n}",f"V2-BARRATT-{n}"))
        for i,ring in enumerate(rings):
            pts=[[round(v,2) for v in apply_tf(tf,*q)] for q in ring]
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=pts))


def trace_r8_bend_gardens(data):
    """Rear lawns on the straight part of the R8 bend."""
    from georef_utils import apply_tf
    from digitise_site_details import compass_dir
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    for n,wall,tail in [
        (315,[(1262,504),(1289,505)],[(1288,462),(1262,462)]),
        (316,[(1211,501),(1238,502)],[(1238,458),(1211,458)]),
        (317,[(1161,500),(1198,501)],[(1198,460),(1161,460)]),
    ]:
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(n))
        old=[g for g in data["gardens"] if g.get("plotId")==p["id"]]
        vertices={tuple(q) for g in old for q in g["pts"]}
        data["gardens"]=[g for g in data["gardens"] if g not in old]
        data["fences"]=[f for f in data["fences"] if not
                        (tuple(f["p0"]) in vertices and tuple(f["p1"]) in vertices)]
        pts=[pt(q) for q in wall+tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        bearing=(p["orientationDeg"]+180)%360
        _,direction=compass_dir(math.sin(math.radians(bearing)),-math.cos(math.radians(bearing)))
        data["gardens"].append(dict(id=f"GDN-R8-{n}",plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,
            aspectDeg=bearing,aspectDir=direction,
            geometryNote="Indicative rear lawn from the R8/R9 sheet. Boundaries unverified."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))


def trace_r8_134(data):
    from georef_utils import apply_tf
    from digitise_site_details import compass_dir
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]
    p=next(p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
           if p["id"]=="V2-BARRATT-134")
    pts=[pt(*q) for q in [(1810,233),(1848,223),(1849,236),(1851,250),(1832,257),(1816,247)]]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    a=p["orientationDeg"]+180
    aspect,direction=compass_dir(math.sin(math.radians(a)),-math.cos(math.radians(a)))
    data["gardens"].append(dict(id="GDN-R8-134",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=0,aspectDeg=aspect,aspectDir=direction,
        geometryNote="Indicative lawn from the R8/R9 sheet. Legal boundaries unverified."))
    for a,b in zip(pts,pts[1:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=1,
        sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in [(1806,270),(1813,263),(1824,274),(1817,281)]]))

def trace_r8_133(data):
    """Trace the lawn and clearly numbered bay beside the Lamberton."""
    from georef_utils import apply_tf
    from digitise_site_details import compass_dir
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]
    p=next(p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
           if p["id"]=="V2-BARRATT-133")
    pts=[pt(*q) for q in [(1754,280),(1768,267),(1780,282),(1773,306),(1756,294)]]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    aspect,direction=compass_dir(math.sin(math.radians(p["orientationDeg"]+180)),
                                -math.cos(math.radians(p["orientationDeg"]+180)))
    data["gardens"].append(dict(id="GDN-R8-133",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=2,aspectDeg=aspect,aspectDir=direction,
        geometryNote="Indicative lawn from the R8/R9 sheet. Legal boundaries unverified."))
    for a,b in zip(pts,pts[1:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=1,
        sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in [(1760,308),(1766,302),(1772,309),(1766,315)]]))

def trace_r8_131(data):
    """Bellflower Road lawn and the two labelled 131 parking bays."""
    from georef_utils import apply_tf
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-R8-131")
    pts=[pt(*q) for q in [(1660,358),(1675,350),(1691,365),(1692,371),
                          (1684,377),(1676,384),(1663,375)]]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    aspect=(p["orientationDeg"]+180)%360
    from digitise_site_details import compass_dir
    _,direction=compass_dir(math.sin(math.radians(aspect)), -math.cos(math.radians(aspect)))
    data["gardens"].append(dict(id="GDN-R8-131",plotId=p["id"],pts=pts,
        areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=1,
        aspectDeg=aspect,aspectDir=direction,
        geometryNote="Indicative lawn on the R8/R9 sales sheet. Legal boundaries unverified."))
    for a,b in zip(pts,pts[1:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    # Split the labelled parking court along the painted bay divider.
    for i,ring in enumerate([
        [(1712,357),(1718,351),(1728,361),(1722,367)],
        [(1705,364),(1711,358),(1721,368),(1715,374)]
    ]):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in ring]))

def trace_r8_east(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1550+x/4,140+y/4)]
    traces = {
        "V2-BARRATT-R8-126": ([(680,470),(625,510)], [(615,230),(650,218),(706,376),(670,392)]),
        "V2-BARRATT-124": ([(920,395),(860,440)], [(856,160),(894,146),(941,289),(903,303)]),
        "V2-BARRATT-R8-125": ([(860,440),(795,470)], [(660,218),(692,209),(750,374),(718,387)]),
    }
    for key,(tail,bay) in traces.items():
        p=next(p for p in plots if p["id"]==key)
        pts=p["footprint"][:2]+[pt(*q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-R8-"+str(p["plotNumber"]),plotId=key,pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=int(p["plotNumber"])%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt R8/R9 sales sheet."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(*q) for q in bay]
        m=tuple((u+v)/2 for u,v in zip(a,d))
        n=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=key,bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_404(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p = next(p for p in plots if p["id"] == "V2-BARRATT-404")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1030+x/4,410+y/4)]
    pts=p["footprint"][:2]+[pt(580,350),pt(480,420)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-404",plotId=p["id"],pts=pts,
        areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=1,
        aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="N",
        geometryNote="Indicative enclosure from Barratt 1B Hazel Road."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=[pt(*q) for q in [(225,125),(275,95),(378,261),(328,291)]]
    m=tuple((u+v)/2 for u,v in zip(a,d))
    n=tuple((u+v)/2 for u,v in zip(b,c))
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_1b_end(data):
    from georef_utils import apply_tf
    from digitise_site_details import compass_dir
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    tails={
        406: [(969,596),(974,593),(994,621),(979,633),(961,640),(945,638),(931,626)],
        407: [(1013,568),(1026,594),(1001,622),(974,593),(969,596)],
        408: [(1087,559),(1053,581),(1033,550)],
        409: [(1145,533),(1109,557),(1088,521)],
    }
    for n,tail in tails.items():
        p=next(p for p in plots if p["id"]==f"V2-BARRATT-{n}")
        pts=p["footprint"][:2]+[pt(q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        aspect,direction=compass_dir(math.sin(math.radians(p["orientationDeg"]+180)),
                                     -math.cos(math.radians(p["orientationDeg"]+180)))
        data["gardens"].append(dict(id=f"GDN-1B-{n}",plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,
            aspectDeg=aspect,aspectDir=direction,
            geometryNote="Indicative rear lawn from Barratt 1B Hazel Road."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    p=next(p for p in plots if p["id"]=="V2-BARRATT-406")
    for i,ring in enumerate([
        [(950,654),(965,643),(976,652),(961,664)],
        [(982,633),(999,620),(1009,630),(995,641)],
    ]):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=[pt(q) for q in ring]))
    for n,corners in [
        (407,[(930,536),(940,527),(975,578),(964,588)]),
        (408,[(978,510),(991,501),(1020,546),(1007,556)]),
        (409,[(1037,468),(1050,460),(1078,513),(1065,521)]),
    ]:
        p=next(p for p in plots if p["id"]==f"V2-BARRATT-{n}")
        a,b,c,d=[pt(q) for q in corners]
        m=tuple((u+v)/2 for u,v in zip(a,d))
        k=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,k,m),(m,k,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_402(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p = next(p for p in plots if p["id"] == "V2-BARRATT-402")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,970+x/3,610+y/3)]
    pts = p["footprint"][:2] + [pt(470,205),pt(365,100)]
    area = abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-402",plotId=p["id"],pts=pts,
        areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=0,
        aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="N",
        geometryNote="Indicative enclosure from Barratt 1B Hazel Road."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d = pt(115,340),pt(187,283),pt(237,365),pt(165,422)
    m = tuple((u+v)/2 for u,v in zip(a,d))
    n = tuple((u+v)/2 for u,v in zip(b,c))
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_shared(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1120+x/3,665+y/3)]
    tails={400:[(315,170),(220,100)],399:[(400,110),(315,170)],398:[(540,155),(400,110)]}
    for number,tail in tails.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="N",
            geometryNote="Indicative enclosure from Barratt 1B Hazel Road."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    # The blue roof has two plots, each with two adjacent bays.
    for number,corners in {
        399: [(188,91),(285,128),(249,233),(152,195)],
        398: [(290,131),(405,171),(369,280),(252,235)],
    }.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        a,b,c,d=[[round(v,2) for v in apply_tf(tf,1160+x/4,780+y/4)] for x,y in corners]
        m=tuple((u+v)/2 for u,v in zip(a,b))
        n=tuple((u+v)/2 for u,v in zip(d,c))
        for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))
    p=next(p for p in plots if p["id"]=="V2-BARRATT-400")
    a,b,c,d=pt(65,430),pt(170,470),pt(200,390),pt(95,350)
    m=tuple((u+v)/2 for u,v in zip(a,b))
    n=tuple((u+v)/2 for u,v in zip(d,c))
    for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_hazel_south(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,970+x/3,580+y/3)]
    tails={401:[(650,270),(500,290)]}
    bays={401:[(350,540),(397,555),(360,660),(313,645)]}
    for number in tails:
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tails[number]]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="N",
            geometryNote="Indicative enclosure from Barratt 1B Hazel Road."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(*q) for q in bays[number]]
        m=tuple((u+v)/2 for u,v in zip(a,b))
        n=tuple((u+v)/2 for u,v in zip(d,c))
        for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_377(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-377")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1110+x/3.5,510+y/3.5)]
    pts=p["footprint"][:2]+[pt(100,470),pt(-40,340),pt(-40,170)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-377",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=0,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=pt(291,91),pt(365,12),pt(420,49),pt(351,141)
    m=tuple((u+v)/2 for u,v in zip(a,d))
    n=tuple((u+v)/2 for u,v in zip(b,c))
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_289(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-31B-289")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1710+x/4,350+y/4)]
    pts=p["footprint"][:2]+[pt(0,20),pt(-80,155),pt(0,240)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-289",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=1,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=pt(75,275),pt(303,360),pt(278,409),pt(49,327)
    m=tuple((u+v)/2 for u,v in zip(a,b))
    n=tuple((u+v)/2 for u,v in zip(d,c))
    for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_292(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1590+x/3.5,475+y/3.5)]
    tails={291:[(120,275),(190,92)],292:[(50,380),(120,275)],293:[(-10,500),(50,380)]}
    bays={291:[(375,83),(565,153),(550,198),(360,130)],
          292:[(265,330),(465,410),(440,470),(240,395)],
          293:[(240,395),(440,470),(420,520),(215,450)]}
    for number in tails:
        p=next(p for p in plots if p["id"]=="V2-BARRATT-31B-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tails[number]]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(*q) for q in bays[number]]
        m=tuple((u+v)/2 for u,v in zip(a,b))
        n=tuple((u+v)/2 for u,v in zip(d,c))
        for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_290(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-31B-290")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1570+x/3,340+y/3)]
    pts=p["footprint"][:2]+[pt(330,460),pt(245,401),pt(340,300)]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-290",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=0,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=pt(450,281),pt(620,334),pt(610,380),pt(440,327)
    m=tuple((u+v)/2 for u,v in zip(a,b))
    n=tuple((u+v)/2 for u,v in zip(d,c))
    for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_pairs(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    tails = {297: [(1526.25, 471.25), (1496.25, 465.0), (1480.0, 477.5)], 296: [(1555.0, 485.0), (1526.25, 471.25)], 295: [(1587.5, 500.0), (1560.0, 489.5), (1555.0, 502.5)], 294: [(1615.0, 517.5), (1587.5, 500.0)]}
    for number,tail in tails.items():
        id="V2-BARRATT-"+("31B-" if number in (294,295) else "")+str(number)
        p=next(p for p in plots if p["id"]==id)
        pts=p["footprint"][:2]+[pt(q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    # The source labels two adjacent spaces for each house.
    for number,corners in {
        297: [(20,24),(140,66),(101,179),(-20,137)],
        296: [(147,68),(260,108),(220,221),(106,180)],
        295: [(291,126),(400,164),(359,280),(250,240)],
        294: [(403,166),(510,204),(469,317),(362,279)],
    }.items():
        id="V2-BARRATT-"+("31B-" if number in (294,295) else "")+str(number)
        p=next(p for p in plots if p["id"]==id)
        a,b,c,d=[pt((1460+x/4,540+y/4)) for x,y in corners]
        m=[(u+v)/2 for u,v in zip(a,b)]
        n=[(u+v)/2 for u,v in zip(d,c)]
        for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
            data["driveways"].append(dict(kind="block_paving",plotId=id,bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_south_pair(data):
    """Trace the south-facing pink houses and their side-by-side bays."""
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1320+x/3,365+y/3)]
    tails={299:[(426,182),(305,153)],298:[(480,337.5),(426,182)]}
    bays={298:[(315.0, 502.5), (371.25, 520.5), (431.25, 541.5), (399.0, 618.75), (352.5, 603.0), (307.5, 585.0)],299:[(153,445),(194,461),(234,477),(202,549),(161,533),(120,517)],
          298:[(314,516),(355,533),(396,549),(364,619),(323,603),(282,586)]}
    for number,tail in tails.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(*q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d,e,f=bays[number]
        for i,ring in enumerate(((a,b,e,f),(b,c,d,e))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in ring]))


def trace_larch_south_row(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    tails = {300: [(1386.667, 391.333), (1340.0, 382.667), (1320.0, 416.667)]}
    for number,tail in tails.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(q) for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    # Two adjacent spaces beside the entrance to 300.
    p=next(p for p in plots if p["id"]=="V2-BARRATT-300")
    a,b,c,d=[pt((1240+x/5,460+y/5)) for x,y in [(242,214),(379,266),(431,160),(300,110)]]
    m=tuple((u+v)/2 for u,v in zip(a,b))
    n=tuple((u+v)/2 for u,v in zip(d,c))
    for i,ring in enumerate(((a,m,n,d),(m,b,c,n))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_turn(data):
    """Trace the shared roof and rear parking at the Larch turn."""
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(q):
        return [round(v,2) for v in apply_tf(tf,*q)]
    tails = {301: [(1277.714, 440.571), (1265.714, 461.429), (1235.714, 457.143), (1220.0, 440.0)], 302: [(1280.0, 410.0), (1282.286, 439.143), (1277.714, 440.571), (1257.143, 420.857)]}
    bays = {301: [(1256.0, 493.2), (1270.0, 493.2), (1303.0, 438.2), (1289.0, 438.2)], 302: [(1237.143, 345.429), (1250.0, 336.0), (1278.571, 381.143), (1265.714, 390.286)]}
    for number in tails:
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(number))
        pts=p["footprint"][:2]+[pt(q) for q in tails[number]]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(q) for q in bays[number]]
        m=tuple((u+v)/2 for u,v in zip(a,d))
        n=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_west(data):
    """Trace Larch Drive 303 and the shared roof at 304–305."""
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]
    tails={
        303: [(1334,350),(1322,378),(1295,390),(1289,377)],
        304: [(1392,335),(1360,357),(1343.5,339.75)],
        305: [(1401.5,323.5),(1392,335)],
    }
    bays={
        303: [(1253,325),(1265,318),(1298,369),(1284,379)],
        304: [(1311.5,292.5),(1323.25,285.5),(1354,331),(1343.5,339.75)],
        305: [(1412.5,291),(1425,295),(1414,328),(1401.5,323.5)],
    }
    for number in tails:
        id={303:"V2-BARRATT-303",304:"V2-BARRATT-31B-304",305:"V2-BARRATT-305"}[number]
        p=next(p for p in plots if p["id"]==id)
        pts=p["footprint"][:2]+[pt(*q) for q in tails[number]]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=id,pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=[pt(*q) for q in bays[number]]
        m=[(u+v)/2 for u,v in zip(a,d)]
        n=[(u+v)/2 for u,v in zip(b,c)]
        for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=id,bay=i+1,
                sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_rear_gardens(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    for number,tail in {
        307: [(1518.6,422.2),(1491,414),(1477,398),(1487,377)],
        308: [(1592,438),(1556.2,434.6)],
        309: [(1658,462),(1620,448),(1619.25,418.75)],
    }.items():
        p=next(p for p in plots if p["id"]=="V2-BARRATT-31B-"+str(number))
        pts=p["footprint"][:2]+[[round(v,2) for v in apply_tf(tf,*q)] for q in tail]
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(number),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative rear enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))


def trace_larch_306(data):
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p = next(p for p in plots if p["id"] == "V2-BARRATT-31B-306")
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]
    pts=p["footprint"][:2]+[pt(*q) for q in [(1480,365),(1453,388),(1428,377),(1420,345)]]
    area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
    data["gardens"].append(dict(id="GDN-1B-306",plotId=p["id"],pts=pts,areaM2=round(area,1),
        sitePlanId=p["sitePlanId"],tone=0,aspectDeg=(p["orientationDeg"]+180)%360,
        aspectDir="S",geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
    for a,b in zip(pts[1:],pts[2:]+pts[:1]):
        data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
    a,b,c,d=[pt(*q) for q in [(1498,313.5),(1513,319.5),(1498,364),(1484.5,360.5)]]
    m=[(u+v)/2 for u,v in zip(a,d)]
    n=[(u+v)/2 for u,v in zip(b,c)]
    for i,ring in enumerate(((a,b,n,m),(m,n,c,d))):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
            sitePlanId=p["sitePlanId"],pts=ring))


def trace_larch_east(data):
    """Trace the shared roof and side drives from the enlarged 1B sheet."""
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,1310+x/3,560+y/3)]
    tails = {381: [(214,327.5),(180,423),(95,391),(121,329)],
             382: [(303,377),(275,460),(180,423),(214,327.5)]}
    bays = {381: [(134,91),(176,106),(130,256),(88,241)],
            382: [(363,177),(413,196),(366,351),(314,332)]}
    for n in tails:
        p=next(p for p in plots if p["id"]=="V2-BARRATT-"+str(n))
        pts=p["footprint"][:2]+[pt(*q) for q in tails[n]]
        cleaned=[]
        for q in pts:
            if not cleaned or sum((a-b)**2 for a,b in zip(q,cleaned[-1]))>=0.25:
                cleaned.append(q)
        if sum((a-b)**2 for a,b in zip(cleaned[0],cleaned[-1]))<0.25:
            cleaned.pop()
        pts=cleaned
        area=abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+str(n),plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="S",
            geometryNote="Indicative enclosure from Barratt 1B Larch Drive."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        a,b,c,d=bays[n]
        mid1=tuple((u+v)/2 for u,v in zip(a,d))
        mid2=tuple((u+v)/2 for u,v in zip(b,c))
        for i,ring in enumerate(((a,b,mid2,mid1),(mid1,mid2,c,d))):
            data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=i+1,
                sitePlanId=p["sitePlanId"],pts=[pt(*q) for q in ring]))


def trace_hazel_corner(data):
    """1B pixels, checked against 2B ghost roofs and the Phase 1 layout.
    The southern seam is faint on 1B. Use the visible 2B grass edge there.
    """
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    homes = {p["plotNumber"]: p for p in plots if p["id"] in
             ("V2-BARRATT-459","V2-BARRATT-460","V2-BARRATT-461","V2-BARRATT-462",
              "V2-BARRATT-463","V2-BARRATT-464","V2-BARRATT-465","V2-BARRATT-466","V2-BARRATT-467",
              "V2-BARRATT-470","V2-BARRATT-471","V2-BARRATT-472","V2-BARRATT-473","V2-BARRATT-474", "V2-BARRATT-475", "V2-BARRATT-476",
              "V2-BARRATT-557","V2-BARRATT-559","V2-BARRATT-560","V2-BARRATT-561",
              "V2-BARRATT-562","V2-BARRATT-563")}

    def point(u, v):
        return [round(n, 2) for n in apply_tf(tf, u, v)]

    # Replace the raster fragments including the unassigned duplicate lawn.
    def replaced(q):
        u, v = inv_tf(tf, *q)
        return (1190 < u < 1326 and 987 < v < 1065) or 1325 < u < 1540 and 1015 < v < 1106

    obsolete = {tuple(q) for g in data["gardens"] if g["id"] in
                {"GDN-95","GDN-96","GDN-97","GDN-98","GDN-99","GDN-100"} for q in g["pts"]}
    data["driveways"] = [d for d in data["driveways"] if d.get("id") != "PG-100" and not
                         rc.point_in_poly(*poly_centroid(d["pts"]), [point(*q) for q in
                         [(1404,987),(1437,999),(1418,1054),(1384,1041)]])]
    data["gardens"] = [g for g in data["gardens"] if g["id"] not in
                       {"GDN-95","GDN-96", "GDN-97", "GDN-98", "GDN-99", "GDN-100"}]
    data["fences"] = [f for f in data["fences"] if not (tuple(f["p0"]) in obsolete and tuple(f["p1"]) in obsolete) and not
                      replaced([(a+b)/2 for a,b in zip(f["p0"], f["p1"])])]
    data["patios"] = [p for p in data["patios"] if not replaced(poly_centroid(p["pts"]))]

    # Reuse vertices along each common boundary, including the parking return.
    split, corner, rear = point(1427,1037), point(1418,1054), point(1407,1085)
    # Faded 1B lawn edges constrained by the phase boundary on 2B.
    west, middle, east = point(1195,1026), point(1238,1042), point(1283,1059)
    return1, return2 = point(1259,994), homes["474"]["footprint"][0]
    outlines = {
        "459": [point(681,778),point(709,809),point(669,833),point(648,799)],
        "460": [point(727,750),point(747,783),point(709,809),point(681,778)],
        "461": [point(775,720),point(795,752),point(765,771)],
        "462": [point(841,715),point(810,735)],
        "463": [point(883,692),point(841,715),point(821,681)],
        "464": [point(846,733),point(793,767),point(810,793)],
        "465": [point(810,793),point(827,821)],
        "466": [point(891,807),point(840,839),point(870,862),point(909,864)],
        "467": [point(933,893),point(976,917),point(989,889)],
        "557": [point(604,864),point(569,888),point(549,856)],
        "559": [point(549,856),point(569,888),point(529,914),point(509,893)],
        "560": [point(490,907),point(511,940),point(482,959)],
        "561": [point(442,931),point(464,960),point(422,990)],
        "562": [point(422,990),point(380,1017),point(358,982),point(371,974)],
        "563": [point(300,960),point(317,953),point(341,989),point(295,1016)],
        "470": [west, point(1152,1010), point(1171,961)],
        "471": [return1, middle, west],
        "472": [east, middle, return1],
        "473": [return2, point(1325,1076), east],
        "474": [corner, rear, point(1401,1104), point(1325,1076)],
        "475": [split, point(1434,1019), point(1438,1013), point(1444,1010),
                point(1451,1010), point(1487,1024)],
        "476": [point(1473,1084), point(1470,1099), rear, corner, split],
    }
    edges = set()
    for number, tail in outlines.items():
        p = homes[number]
        pts = p["footprint"][:2] + tail
        if number == "476":
            # The 475/476 source wall is shared. Reuse 475's registered
            # endpoint to remove the 1 cm independent-rounding mismatch.
            pts[0] = homes["475"]["footprint"][1]
        area = abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts, pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+number, plotId=p["id"], pts=pts,
            areaM2=round(area, 1), sitePlanId=p["sitePlanId"], tone=int(number)%3,
            aspectDeg=(p["orientationDeg"]+180)%360, aspectDir=("N","NNE","NE","ENE","E","ESE","SE","SSE",
                "S","SSW","SW","WSW","W","WNW","NW","NNW")[round((p["orientationDeg"]+180)/22.5)%16],
            geometryNote="Estimated enclosure from 1B and 2B sales plans, including paved areas."))
        for a,b in zip(pts[1:], pts[2:]+pts[:1]):
            key = tuple(sorted(tuple(round(v,1) for v in q) for q in (a,b)))
            if key not in edges:
                edges.add(key)
                data["fences"].append(dict(kind="brick_wall" if number=="475" and a!=pts[1]
                                           else "timber_fence", p0=a, p1=b))

    # Each labelled tandem drive split at its painted divider.
    for number, cross_sections in {
        "459": [((670,837),(678,850)),((695,822),(703,835)),((719,807),(727,820))],
        "460": [((646,727),(660,719)),((662,752),(676,744)),((678,777),(692,769))],
        "461": [((695,695),(708,687)),((711,720),(724,712)),((727,745),(740,737))],
        "462": [((743,664),(756,656)),((759,689),(772,681)),((775,714),(788,706))],
        "463": [((789,631),(803,623)),((805,656),(819,648)),((821,681),(835,672))],
        "464": [((846,725),(853,737)),((869,710),(876,722)),((892,695),(899,707))],
        "465": [((889,789),(896,800)),((912,774),(919,785)),((935,759),(942,770))],
        "466": [((941,851),(951,859)),((957,829),(967,837)),((973,807),(983,815))],
        "467": [((997,884),(1009,890)),((1010,860),(1022,866)),((1023,836),(1035,842))],
        "557": [((513,809),(526,800)),((528,832),(541,824)),((544,857),(557,848))],
        "559": [((458,850),(471,842)),((474,874),(487,866)),((490,898),(503,890))],
        "560": [((409,882),(422,874)),((424,906),(437,898)),((440,930),(453,922))],
        "561": [((394,891),(409,882)),((409,915),(424,906)),((425,939),(440,930))],
        "562": [((327,934),(340,926)),((342,958),(355,950)),((358,982),(371,974))],
        "563": [((312,943),(327,934)),((327,967),(342,958)),((343,991),(358,982))],
        "470": [((1193,907),(1207,912)), ((1183,934),(1197,939)), ((1171,961),(1186,967))],
        "471": [((1264,933),(1279,939)), ((1253,960),(1269,966)), ((1243,988),(1259,994))],
        "472": [((1279,939),(1296,945)), ((1269,966),(1285,972)), ((1259,994),(1276,1000))],
        "473": [((1355,968),(1370,974)), ((1344,995),(1359,1001)), ((1334,1022),(1349,1028))],
        "474": [((1404,987),(1420,993)), ((1394,1014),(1410,1020)), ((1384,1041),(1400,1047))],
        "475": [((1420,993),(1437,999)), ((1410,1020),(1427,1026)), ((1400,1047),(1418,1054))],
        "476": [((1473,1084),(1470,1099)), ((1501,1093),(1498,1105)), ((1531,1100),(1527,1112))],
    }.items():
        p = homes[number]
        for i, ((a,b),(c,d)) in enumerate(zip(cross_sections,cross_sections[1:])):
            data["driveways"].append(dict(kind="block_paving", plotId=p["id"], bay=i+1,
                sitePlanId=p["sitePlanId"], pts=[point(*q) for q in (a,b,d,c)]))


def trace_alder_corner(data):
    """Barratt 2B at 2048 x 1433. Keep grouped affordable blocks intact."""
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_2b"]
    homes = {int(p["plotNumber"]): p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
             if p["plotNumber"] in ("477","478","479","480")}

    def pt(x,y):
        return [round(n,2) for n in apply_tf(tf,x,y)]

    old = {"GDN-132","GDN-133","GDN-134","GDN-135"}
    vertices = {tuple(q) for g in data["gardens"] if g["id"] in old for q in g["pts"]}
    data["gardens"] = [g for g in data["gardens"] if g["id"] not in old]
    data["fences"] = [f for f in data["fences"] if not all(tuple(f[k]) in vertices for k in ("p0","p1"))]
    for layer in ("patios","driveways"):
        def outside(feature):
            x,y = inv_tf(tf,*poly_centroid(feature["pts"]))
            return not (982<x<1225 and 465<y<615)
        data[layer] = [f for f in data[layer] if outside(f)]

    # Tie the two phases together at the actual published rear corners.
    by_id = {g["id"]:g["pts"] for g in data["gardens"]}
    seam = by_id["GDN-1B-476"]
    end = by_id["GDN-1B-474"][4]
    split, mid, bend = pt(1112,507), pt(1102,546), pt(1149,553)
    outlines = {
        477: [split,end,seam[4],seam[3],pt(1172,493)],
        478: [pt(1149,541),bend,mid,split],
        479: [pt(1105,586),pt(1110,565),pt(1097,561),mid,bend],
        480: [pt(1144,619),pt(1112,616),pt(1104,612),pt(1100,604),pt(1105,586)],
        481: [pt(1059,523),mid,split,end,by_id["GDN-1B-474"][-1]],
        482: [pt(1027,511),by_id["GDN-1B-474"][-1],by_id["GDN-1B-473"][-1]],
        483: [pt(975,475),pt(1027,511),by_id["GDN-1B-473"][-1],by_id["GDN-1B-472"][-2]],
    }
    edges = set()
    for f in data["fences"]:
        edges.add(tuple(sorted((tuple(f["p0"]),tuple(f["p1"])))))
    for n, tail in outlines.items():
        home = homes.get(n)
        pts = home["footprint"][:2]+tail if home else [tail[0],{481:pt(1092,536),482:pt(1059,523),483:pt(1011,503)}[n]]+tail[1:]
        area = abs(sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        link = {"plotId":home["id"]} if home else {"blockId":"V2-BARRATT-31P2-"+("6" if n==483 else "10")}
        data["gardens"].append(dict(id=f"GDN-2B-{n}",planNumber=n,pts=pts,areaM2=round(area,1),
            sitePlanId=homes[477]["sitePlanId"],tone=n%3,aspectDir="W" if home else "NNE",
            aspectDeg=(home["orientationDeg"]+180)%360 if home else 21,**link))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            edge = tuple(sorted((tuple(a),tuple(b))))
            if edge not in edges:
                edges.add(edge)
                data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    for n, rows in {
        477: [(1175,481,1172,493),(1199,486,1196,499),(1223,490,1220,504)],
        478: [(1161,542,1159,556),(1185,546,1183,560),(1209,550,1207,564)],
        479: [(1159,556,1157,570),(1183,560,1181,574),(1207,564,1205,578)],
        480: [(1097,561,1110,565),(1088,584,1101,589),(1079,607,1092,612)],
        481: [(1055,576,1046,599),(1067,581,1058,604),(1079,586,1070,609)],
        482: [(1028,566,1019,589),(1040,571,1031,594),(1052,576,1043,599)],
        483: [(993,526,1003,530),(984,548,994,552),(975,570,985,574)],
    }.items():
        for i, ((a,b,c,d),(e,f,g,h)) in enumerate(zip(rows,rows[1:])):
            pts = [pt(a,b),pt(c,d),pt(g,h),pt(e,f)]
            if n in (481,482):
                pts = pts[1:]+pts[:1]
            data["driveways"].append(dict(kind="block_paving",planNumber=n,bay=i+1,
                sitePlanId=homes[477]["sitePlanId"],pts=pts,**({"plotId":homes[n]["id"]} if n in homes else {})))


def trace_west_row(data):
    """2B pixel divisions along the north cross street and separate 489 corner."""
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_2b"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]

    plots = [p for f in ("willow-grove-plots","developer-plans")
             for p in json.loads((DST.parent / (f+".json")).read_text())["plots"]]
    homes = {int(p["plotNumber"]):p for p in plots if p["id"].startswith("V2-BARRATT-")
             and str(p["plotNumber"]) in {str(n) for n in [111,*range(483,494)]}}
    old = {"GDN-124","GDN-244","GDN-2B-483"}
    vertices = {tuple(q) for g in data["gardens"] if g["id"] in old for q in g["pts"]}
    data["gardens"] = [g for g in data["gardens"] if g["id"] not in old]
    data["fences"] = [f for f in data["fences"] if not all(tuple(f[k]) in vertices for k in ("p0","p1"))
                      or any(f["p1"] in g["pts"] and f["p0"] in g["pts"]
                             for g in data["gardens"] if g["id"].startswith("GDN-1B-"))]
    data["patios"] = [p for p in data["patios"] if not any(850<x<1010 and 407<y<490
                      for x,y in (inv_tf(tf,*q) for q in p["pts"]))]
    data["driveways"] = [d for d in data["driveways"] if d.get("planNumber")!=483 and d.get("id")!="PG-117"]
    edges = {tuple(sorted((tuple(f["p0"]),tuple(f["p1"])))) for f in data["fences"]}
    def garden(n,tail):
        p = homes[n]
        pts = p["footprint"][:2]+tail
        area = abs(sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id=f"GDN-2B-{n}",planNumber=n,plotId=p["id"],
            pts=pts,areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,
            aspectDeg=(p["orientationDeg"]+180)%360,aspectDir="SSE" if n==489 else "NNE"))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            edge=tuple(sorted((tuple(a),tuple(b))))
            if edge not in edges:
                edges.add(edge)
                data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    seam = {g["id"]:g["pts"] for g in data["gardens"]}
    stations = [pt(732,335),pt(749,342),pt(779,352),pt(804,362),pt(836,375),
                pt(880,391),pt(901,398),seam["GDN-1B-470"][-2],pt(937,393),
                pt(959,401),seam["GDN-1B-472"][-2],seam["GDN-1B-473"][-1]]
    for i,n in enumerate([493,111,492,491,490,488,487,486,485,484,483]):
        garden(n,stations[i:i+2])
    garden(489,[pt(1325,1137),pt(1306,1154),pt(1280,1169),pt(1275,1125),pt(1287,1119)])

    # Parking labels read individually, including the transverse pair beside 490.
    for n,x,y,count in [(493,683,433,2),(111,717,444,2),(492,741,453.6,2),
                        (491,788,473,2),(490,814,483,2),(487,883,511,2),
                        (486,907,520.6,2),(485,949,535,2),(484,973,544.6,2)]:
        for i in range(count):
            u,v=x+i*12,y+i*4.8
            data["driveways"].append(dict(kind="block_paving",planNumber=n,plotId=homes[n]["id"],
                layout="side-by-side",bay=i+1,sitePlanId=homes[n]["sitePlanId"],
                pts=[pt(u,v),pt(u+12,v+4.8),pt(u+3,v+27.8),pt(u-9,v+23)]))
    for n,sections in {489:[(1251,1081,1263,1075),(1263,1103,1275,1097),(1275,1125,1287,1119)],
                       488:[(855,467,866,471),(846,490,857,494),(837,513,848,517)],
                       483:[(1006,531.2,1017,535),(997,554.2,1008,558),(988,577.2,999,581)]}.items():
        for i,((a,b,c,d),(e,f,g,h)) in enumerate(zip(sections,sections[1:])):
            data["driveways"].append(dict(kind="block_paving",planNumber=n,plotId=homes[n]["id"],
                bay=i+1,sitePlanId=homes[n]["sitePlanId"],pts=[pt(a,b),pt(c,d),pt(g,h),pt(e,f)]))


def trace_2b_255_parking(data):
    from georef_utils import apply_tf
    tf=json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_2b"]
    plots=json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    p=next(p for p in plots if p["id"]=="V2-BARRATT-255")
    # The canonical data already has the eastern 255 bay. Add only its
    # western neighbour, preserving the existing bay identity.
    ring=[(1816,704),(1826,704),(1827,728),(1816,729)]
    pts=[[round(v,2) for v in apply_tf(tf,*q)] for q in ring]
    data["driveways"].append(dict(kind="block_paving",plotId=p["id"],bay=2,
        sitePlanId=p["sitePlanId"],pts=pts))


def trace_bend(data):
    """Trace the bend on Barratt 2B, checked against V41009-102-O."""
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_2b"]
    def pt(x,y):
        return [round(v,2) for v in apply_tf(tf,x,y)]

    # Ordered boundary stations run from the 55 end towards 493.
    back = [(602,199),(619,224),(633,248),(656,286),(678,301),
            (694,314),(709,323),(722,330),(732,335)]
    tails = {n:[pt(*back[i]),pt(*back[i+1])] for i,n in
             enumerate([55,500,499,498,497,496,495,494])}
    tails.update({501:[pt(640,557),pt(619,596),pt(578,579),pt(577,552)],
                  502:[pt(656,611),pt(619,596)],
                  503:[pt(702,580),pt(687,622),pt(656,611)]})
    tails[502].insert(1,pt(639,604))
    # The 2B northern frontage has five pairs. Use the same vertices on
    # either side of each drive return and where the two garden rows meet.
    returns = [(702,580),(780,609),(853,639),(925,665),(1002,696),(1074,717)]
    rear = [(687,622),(724,627),(759,639),(800,656),(833,669),(872,685),
            (909,700),(946,713),(988,724),(1026,739),(1067,757)]
    # Complete the short returns along the backs of the numbered parking bays.
    bay_ends = [(713,581),(763,597),(791,607),(837,626),(866,637),
                (908,655),(936,665),(986,685),(1014,695),(1060,712)]
    split = {3:(816,662),6:(926,706)}
    for i in range(10):
        row = [pt(*rear[i+1]),pt(*rear[i])]
        # The south row has more party walls than the north row.
        # Subdivide both sides at the same fence posts.
        if i in split:
            row.insert(1,pt(*split[i]))
        if i%2:
            row[:0] = [pt(*bay_ends[i]),pt(*returns[i//2+1])]
        else:
            row.extend([pt(*returns[i//2]),pt(*bay_ends[i])])
        tails[504+i] = row
    # Turn onto Alder Street. Share the rear corner with 513 and follow
    # the edge of the parking court behind the Woodcote terrace.
    for n,points in {
        515:[(1089,723),(1109,673)],
        516:[(1152,759),(1085,760),(1067,757),(1074,717),(1089,723),(1147,707),(1150,721)],
        517:[(1119,802),(1105,778),(1085,760),(1152,759)],
        518:[(1130,826),(1119,826),(1119,802)],
        519:[(1168,861),(1171,875),(1144,873),(1130,826)],
        # Shared corners around the two garages between 521 and 522.
        521:[(1181,927),(1151,938),(1136,946),(1129,920),(1144,873),(1171,875)],
        522:[(1170,1024),(1150,985),(1143,963),(1136,946),(1151,938),(1162,967),(1192,957)],
        523:[(1106,1022),(1094,995),(1110,986),(1150,985),(1170,1024),(1125,1044)],
        524:[(1143,963),(1150,985)],
        525:[(1090,939),(1114,927),(1129,920),(1136,946),(1143,963)],
        110:[(1114,927),(1090,939),(1085,927),(1070,892)],
        533:[(926,706),rear[7],(946,733),(939,755)],
        534:[(886,743),rear[6],(926,706)],
        535:[(846,731),rear[5],rear[6],(886,743)],
        536:[rear[4],rear[5],(846,731)],
        537:[(795,705),(816,662),rear[4]],
        538:[rear[3],(816,662),(795,705)],
        539:[(744,686),rear[2],rear[3]],
        540:[(699,674),rear[1],rear[2],(744,686)],
        541:[(655,661),(656,611),rear[0],rear[1],(699,674)],
        542:[(639,604),(656,611)],
        543:[(619,596),(639,604)],
        # Behind 98 the shared line steps around the end of 100.
        98:[(996,1320),(998,1330),(1002,1355),(953,1354)],
        99:[(951,1257),(954,1303),(912,1300),(905,1292),(905,1267)],
        100:[(996,1320),(954,1319),(954,1303),(951,1257)],
        101:[(1020,1310),(998,1330),(996,1320)],
        102:[(1043,1300),(1020,1310)],
        103:[(1065,1226),(1082,1282),(1043,1300)],
        104:[(1119,1265),(1082,1282),(1065,1226)],
        105:[(1124,1202),(1137,1196),(1154,1247),(1119,1265)],
        106:[(1187,1229),(1154,1247),(1137,1196),(1150,1190)],
        107:[(1204,1163),(1222,1211),(1187,1229)],
        108:[(1247,1196),(1222,1211),(1204,1163)],
        109:[(1263,1131),(1275,1125),(1280,1169),(1247,1196)],
        25:[(406,1286),(412,1324),(372,1330)],
        545:[(357,1254),(412,1245),(405,1276),(406,1286)],
        26:[(344,1207),(396,1198),(404,1205),(400,1229),(415,1235),(412,1245),(357,1254)],
        558:[(433,1284),(439,1321),(412,1324),(406,1286),(405,1276)],
        27:[(455,1290),(459,1318),(439,1321),(433,1284)],
        28:[(511,1271),(509,1314),(481,1314),(459,1318),(455,1290)],
        29:[(545,1316),(509,1314),(511,1271)],
        30:[(586,1265),(584,1317),(545,1316)],
        31:[(621,1319),(584,1317),(586,1265)],
        32:[(662,1270),(660,1321),(621,1319)],
        33:[(697,1323),(660,1321),(662,1270)],
        34:[(738,1274),(736,1324),(697,1323)],
        35:[(772,1326),(736,1324),(738,1274)],
        36:[(800,1276),(798,1302),(790,1302),(789,1328),(772,1326)],
        37:[(834,1294),(827,1301),(798,1302),(800,1276)],
        544:[(578,579),(619,596),(616,647)],
        547:[(547,625),(558,616),(578,579)],
        548:[(560,576),(578,579),(558,616)],
        549:[(558,553),(560,576)],
        550:[(542,530),(558,553)],
        551:[(529,510),(542,530),(507,563)],
        552:[(512,485),(529,510)],
        546:[(594,488),(578,548),(558,531),(541,517),(552,507)],
        528:[(1070,892),(1085,927),(1040,947),(1034,930)],
        529:[(936,830),(944,807),(931,803),(939,780),(970,792)],
        530:[(933,773),(939,755)],
        531:[(939,755),(946,733)],
        532:[(946,733),(946,713),(988,724)],
        # Eastern row on 2B. Leave gaps for the three paired garage roofs.
        125:[(1441,1069),(1468,1054),(1493,1069),(1484,1091)],
        126:[(1434,1060),(1401,1077),(1393,1077),(1387,1068)],
        127:[(1491,1008),(1504,1036),(1511,1033),(1516,1056),(1493,1069),(1468,1054),(1452,1023)],
        128:[(1557,1035),(1516,1056),(1511,1033),(1518,1030),(1505,1001)],
        129:[(1588,984),(1591,1018),(1557,1035)],
        130:[(1640,981),(1639,1026),(1608,1020),(1604,984)],
        131:[(1695,995),(1664,1030),(1639,1026),(1640,981)],
        40:[(1721,806),(1730,773),(1690,773),(1680,780),(1677,801)],
        242:[(1405,357),(1434,368),(1443,360),(1458,365),(1471,328),(1451,331)],
        243:[(1420,418),(1431,386),(1397,373)],
        244:[(1502,384),(1517,347),(1471,328),(1458,365),(1448,395),(1451,396)],
        245:[(1549,403),(1564,366),(1517,347),(1502,384)],
        246:[(1597,433),(1623,389),(1564,366),(1549,403)],
        247:[(1628,463),(1662,417),(1623,389),(1597,433)],
        248:[(1664,505),(1704,462),(1662,417),(1628,463)],
        249:[(1664,505),(1704,462),(1738,510),(1696,540)],
        250:[(1696,540),(1738,510),(1771,557),(1725,585)],
        251:[(1725,585),(1771,557),(1802,602),(1740,627)],
        252:[(1740,627),(1802,602),(1824,638),(1804,640),(1804,663),(1799,670),(1750,680)],
        253:[(1731,707),(1759,707),(1767,714),(1771,768),(1735,770),(1735,755)],
        254:[(757,1025),(736,1025)],
        624:[(778,1025),(757,1025)],
        623:[(797,1040),(794,1032),(786,1025),(778,1025)],
        622:[(836,1024),(828,1024),(820,1033)],
        621:[(857,1023),(836,1024)],
        620:[(878,1022),(857,1023)],
        526:[(730,982),(730,951),(672,935)],
        626:[(730,1002),(730,982)],
        625:[(657,1017),(730,1019),(730,1002)],
        514:[(793,962),(793,956),(764,947),(731,940),(731,962)],
        602:[(659,932),(672,935),(730,951),(731,940),(737,933),(727,912)],
        603:[(727,912),(741,873),(748,854),(706,842),(691,838)],
        604:[(735,825),(752,843),(748,854),(706,842)],
        605:[(764,947),(731,940),(737,933),(727,912),(741,873),(741,881),(753,886)],
        606:[(808,959),(793,956),(764,947)],
        564:[(244,421),(223,390),(205,400)],
        565:[(244,469),(286,448),(262,410),(244,421)],
        566:[(283,493),(306,480),(286,448),(244,469)],
        567:[(315,522),(302,504),(293,488),(283,493)],
        637:[(269,695),(252,697),(243,692)],
        636:[(283,647),(296,646),(302,690),(269,695)],
        572:[(358,682),(346,704),(302,690),(296,646)],
        573:[(387,641),(378,647),(366,675),(358,682),(348,642)],
        635:[(355,735),(346,704),(302,690),(293,695)],
        634:[(368,771),(355,735)],
        633:[(368,805),(380,780),(368,771),(309,768)],
        632:[(365,834),(370,815),(368,805)],
        631:[(377,857),(371,846),(365,834)],
        630:[(374,890),(390,869),(377,857),(327,859)],
        629:[(403,908),(374,890)],
        628:[(411,945),(424,917),(403,908),(339,919)],
        627:[(417,951),(411,945)],
        580:[(403,1014),(425,966),(417,951)],
        575:[(388,743),(368,771),(355,735),(346,704),(358,682),(368,675),(375,685)],
        576:[(448,775),(422,766),(414,788),(380,780),(368,771),(407,740)],
        578:[(365,834),(370,815),(368,805),(380,780)],
        579:[(481,785),(488,757),(525,769),(531,757),(540,756)],
        527:[(1130,826),(1144,873),(1129,920),(1114,927)],
    }.items():
        tails[n] = [pt(*q) for q in points]
    homes = {int(p["plotNumber"]):p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
             if not p["id"].startswith("V2-BARRATT-R8-") and p["plotNumber"] in {str(n) for n in tails}}
    homes.update({int(p["plotNumber"]):p for p in json.loads((DST.parent / "developer-plans.json").read_text())["plots"]
                  if p["id"].startswith("V2-BARRATT-31P2-") and str(p["plotNumber"]) in ("529","531","532","544","547","548","549","550","551","552")})
    old = {f"GDN-{n}" for n in (90,102,125,126,127,128,*range(166,173),181,182,183,185,194,195,196,199,209,212,224,225,*range(200,208),216,223,226,227,111,112,117,118,119,163,129,131,136,137,328,329,113,114,115,116,120,121,122,330,331,176,164,174,179,184,210,213,214,215,217,219,220,221,222,228,368,369,378,383,*range(233,244),245,246,248,94,250,427,429,438,*range(251,263),441,442,444,445,446,447,160,161,180,80,103,104,105,106,107,108,109,138,139,140,*range(141,160),*range(186,193))}
    vertices = {tuple(q) for g in data["gardens"] if g["id"] in old for q in g["pts"]}
    data["gardens"] = [g for g in data["gardens"] if g["id"] not in old]
    data["fences"] = [f for f in data["fences"] if not all(tuple(f[k]) in vertices for k in ("p0","p1"))]
    data["driveways"] = [d for d in data["driveways"] if d.get("id") not in {"PG-105","PG-106","PG-107","PG-118","PG-123","PG-125","PG-128","PG-129","PG-138","PG-215","PG-219","PG-144","PG-154","PG-224","PG-137","PG-121","PG-126",*(f"PG-{n}" for n in (111,114,116,122,130,134,139,153,162,135,142,145,151,155,156,157,160,109,113,115,120,124,136,140,146,147,148,149,150,152,158,223,159,163,166,168,169,170,171,172,173,174,175,176,246,257,279,280)),"PG-132","PG-133"}]
    def stale(p):
        x,y = inv_tf(tf,*poly_centroid(p["pts"]))
        return (170<x<600 and 405<y<1070 and x<0.58*y+62) or (610<x<898 and 825<y<1140) or (1340<x<1660 and 310<y<555) or (1630<x<1850 and 500<y<860) or (1360<x<1700 and 920<y<1080) or (890<x<1250 and 1140<y<1370) or (300<x<840 and 1180<y<1410) or (530<x<610 and 470<y<620) or (925<x<980 and 720<y<800) or (1050<x<1210 and 880<y<1030) or (1100<x<1120 and 830<y<870) or (1120<x<1165 and 710<y<850) or (710<x<1060 and abs(y-(0.39*x+302))<12) or (560<x<710 and 220<y<380) or (590<x<690 and 540<y<585)
    data["patios"] = [p for p in data["patios"] if not stale(p)]
    edges = {tuple(sorted((tuple(f["p0"]),tuple(f["p1"])))) for f in data["fences"]}
    for n,tail in tails.items():
        p = homes[n]
        pts = p["footprint"][:2]+tail
        # 523 has parking behind the house and a garden against the gable.
        if n in (37,529,604):
            pts = [p["footprint"][1],p["footprint"][2]] + tail
        if n == 514:
            pts = [p["footprint"][0], p["footprint"][3]] + tail
        if n == 523:
            pts = [p["footprint"][3], p["footprint"][0]] + tail
        area = abs(sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        aspect = (p["orientationDeg"]+180)%360
        if n in (37,529,604):
            aspect = (p["orientationDeg"]+90)%360
        if n in (514,523):
            aspect = (p["orientationDeg"]-90)%360
        compass = "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
        data["gardens"].append(dict(id=f"GDN-2B-{n}",planNumber=n,plotId=p["id"],pts=pts,
            areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=n%3,aspectDeg=aspect,
            aspectDir=compass[round(aspect/22.5)%16]))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            edge=tuple(sorted((tuple(a),tuple(b))))
            if edge not in edges:
                edges.add(edge)
                data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))

    # The shared paved entrance runs between 528 and 529 to the court.
    court = [(990,864),(1013,835),(1024,812),(1039,813),(1079,773),
             (1075,780),(1080,790),(1089,801),(1095,812),(1099,824),(1048,844),(1034,850),(1014,869),(1005,877)]
    data["driveways"].append(dict(id="court-528",kind="block_paving",pts=[pt(*q) for q in court]))
    # Cross sections at the edges and shared stripe of each pair.
    for n,rows in {
        55: [(505,270,526,257),(512,281,533,268),(519,292,540,279)],
        500:[(519,292,540,279),(526,303,547,290),(533,314,554,301)],
        499:[(537,320,558,307),(544,331,565,318),(551,342,572,329)],
        498:[(551,342,572,329),(558,353,579,340),(565,364,586,351)],
        497:[(579,381,598,367),(587,392,606,378),(595,403,614,389)],
        496:[(595,403,614,389),(604,413,623,399),(614,422,633,408)],
        495:[(626,431,638,411),(637,437,649,417),(648,443,660,423)],
        494:[(650,444,660,423),(662,449,672,428),(674,454,683,433)],
        501:[(603,482,615,487),(593,506,605,511),(583,530,595,535)],
        502:[(647,504,658,508),(638,527,649,531),(629,550,640,554)],
        503:[(705,525,717,530),(696,548,708,553),(687,571,699,576)],
        504:[(717,530,731,535),(708,553,722,558),(699,576,713,581)],
        505:[(783,547,797,552),(773,572,787,577),(763,597,777,602)],
        506:[(797,552,811,557),(787,577,801,582),(777,602,791,607)],
        507:[(858,576,871,581),(848,601,861,606),(838,626,851,631)],
        508:[(871,581,886,587),(861,606,876,612),(851,631,866,637)],
        509:[(928,605,942,610),(918,630,932,635),(908,655,922,660)],
        510:[(942,610,956,615),(932,635,946,640),(922,660,936,665)],
        511:[(1006,635,1020,640),(996,660,1010,665),(986,685,1000,690)],
        512:[(1020,640,1034,645),(1010,665,1024,670),(1000,690,1014,695)],
        513:[(1080,662,1094,667),(1070,687,1084,692),(1060,712,1074,717)],
        515:[(1094,667,1109,673),(1084,692,1099,698),(1074,717,1089,723)],
        516:[(1149,708,1150,721),(1173,706,1174,719),(1198,704,1199,717)],
        517:[(1152,759,1154,772),(1176,756,1178,769),(1200,753,1202,766)],
        519:[(1165,847,1168,861),(1190,843,1193,857),(1215,839,1218,853)],
        518:[(1168,861,1171,875),(1193,857,1196,871),(1218,853,1221,867)],
        521:[(1181,927,1186,941),(1206,918,1211,932),(1231,909,1236,923)],
        522:[(1186,941,1192,957),(1211,932,1217,948),(1236,923,1242,939)],
        523:[(1056,1029,1062,1042),(1078,1019,1084,1032),(1100,1009,1106,1022)],
        524:[(1050,1015,1056,1029),(1072,1005,1078,1019),(1094,995,1100,1009)],
        525:[(1040,953,1046,966),(1062,943,1068,956),(1084,933,1090,946)],
        110:[(1075,780,1087,769),(1080,790,1095,778),(1089,801,1104,789)],
        533:[(893,795,884,818),(906,800,897,823),(919,799,911,822)],
        534:[(867,785,858,808),(880,790,871,813),(893,795,884,818)],
        535:[(834,774,825,797),(846,779,837,802),(858,784,849,807)],
        536:[(800,762,791,785),(812,767,803,790),(824,772,815,795)],
        537:[(776,752,767,775),(788,757,779,780),(800,762,791,785)],
        538:[(749,742,740,765),(761,747,752,770),(773,752,764,775)],
        539:[(725,732,716,755),(737,737,728,760),(749,742,740,765)],
        540:[(698,724,689,747),(710,729,701,752),(722,734,713,757)],
        541:[(659,710,650,733),(671,715,662,738),(683,720,674,743)],
        542:[(617,693,608,716),(629,698,620,721),(641,703,632,726)],
        543:[(593,683,584,706),(605,688,596,711),(617,693,608,716)],
        98:[(900,1350,899,1364),(924,1351,923,1365),(948,1352,947,1366)],
        99:[(900,1302,899,1315),(925,1303,924,1316),(950,1304,949,1317)],
        100:[(932,1209,945,1206),(937,1233,950,1230),(942,1257,955,1254)],
        101:[(953,1201,958,1224),(965,1198,970,1221),(977,1195,982,1218)],
        102:[(1001,1189,1007,1212),(1013,1186,1019,1209),(1025,1183,1031,1206)],
        103:[(1030,1183,1043,1178),(1039,1207,1052,1202),(1048,1231,1061,1226)],
        104:[(1043,1178,1056,1173),(1052,1202,1065,1197),(1061,1226,1074,1221)],
        105:[(1102,1156,1115,1150),(1113,1179,1126,1173),(1124,1202,1137,1196)],
        106:[(1115,1150,1128,1144),(1126,1173,1139,1167),(1137,1196,1150,1190)],
        107:[(1167,1121,1180,1114),(1179,1144,1192,1137),(1191,1167,1204,1160)],
        108:[(1180,1114,1193,1107),(1192,1137,1205,1130),(1204,1160,1217,1153)],
        109:[(1239,1087,1251,1081),(1251,1109,1263,1103),(1263,1131,1275,1125)],
        25:[(317,1330,320,1344),(341,1326,344,1340),(365,1322,368,1336)],
        545:[(303,1264,305,1278),(327,1260,329,1274),(351,1256,353,1270)],
        26:[(301,1250,303,1264),(325,1246,327,1260),(349,1242,351,1256)],
        558:[(421,1181,434,1186),(412,1204,425,1209),(403,1227,416,1232)],
        27:[(452,1197,445,1220),(465,1201,458,1224),(478,1205,471,1228)],
        28:[(499,1205,512,1206),(498,1230,511,1231),(497,1255,510,1256)],
        29:[(512,1206,525,1207),(511,1231,524,1232),(510,1256,523,1257)],
        30:[(577,1208,590,1209),(576,1233,589,1234),(575,1258,588,1259)],
        31:[(590,1209,603,1210),(589,1234,602,1235),(588,1259,601,1260)],
        32:[(651,1214,664,1215),(650,1239,663,1240),(649,1264,662,1265)],
        33:[(664,1215,677,1216),(663,1240,676,1241),(662,1265,675,1266)],
        34:[(727,1217,740,1218),(726,1242,739,1243),(725,1267,738,1268)],
        35:[(740,1218,753,1219),(739,1243,752,1244),(738,1268,751,1269)],
        36:[(800,1218,809,1219),(799,1243,808,1244),(798,1268,807,1269)],
        37:[(792,1303,791,1316),(816,1304,815,1317),(840,1305,839,1318)],
        544:[(593,655,603,660),(583,678,593,683),(574,701,584,706)],
        546:[(511,474,524,465),(525,495,538,486),(539,516,552,507)],
        547:[(531,634,544,639),(522,655,535,660),(513,676,526,681)],
        548:[(489,628,473,646),(499,637,483,655),(509,646,493,664)],
        549:[(469,610,453,628),(479,619,463,637),(489,628,473,646)],
        632:[(382,838,403,847),(377,849,398,858)],
        550:[(429,581,450,568),(436,592,457,579)],
        551:[(436,592,457,579),(443,603,464,590)],
        552:[(415,559,436,546),(422,570,443,557),(429,581,450,568)],
        528:[(1034,850,1048,844),(1045,872,1059,866),(1056,894,1070,888)],
        529:[(911,822,923,826),(919,799,931,803),(927,776,939,780)],
        530:[(973,793,969,806),(995,801,991,813),(1017,809,1013,821)],
        531:[(1024,798,1039,813),(1034,788,1049,803),(1044,778,1059,793)],
        532:[(1044,778,1059,793),(1054,768,1069,783),(1064,758,1079,773)],
        125:[(1395,1082,1401,1093),(1416,1071,1422,1082),(1435,1062,1441,1073)],
        126:[(1403,996,1415,990),(1414,1016,1426,1010),(1425,1036,1437,1030)],
        127:[(1415,990,1427,984),(1426,1010,1438,1004),(1437,1030,1449,1024)],
        128:[(1470,960,1482,955),(1480,981,1492,976),(1490,1002,1502,997)],
        129:[(1585,933,1598,932),(1588,956,1601,955),(1591,979,1604,978)],
        130:[(1649,931,1661,934),(1644,954,1656,957),(1639,977,1651,980)],
        131:[(1700,946,1712,950),(1693,968,1705,972),(1686,990,1698,994)],
        40:[(1678,761,1678,772),(1703,760,1703,772),(1728,759,1728,772)],
        242:[(1355,343,1351,354),(1377,351,1373,362),(1399,359,1395,370)],
        243:[(1432,394,1444,398),(1424,415,1436,419),(1416,436,1428,440)],
        244:[(1457,425,1448,448),(1469,430,1460,453),(1481,435,1472,458)],
        245:[(1502,442,1493,465),(1514,447,1505,470),(1526,452,1517,475)],
        246:[(1543,468,1530,488),(1553,475,1540,495),(1563,482,1550,502)],
        247:[(1565,483,1552,503),(1575,491,1562,511),(1585,499,1572,519)],
        248:[(1609,515,1594,533),(1619,523,1604,541),(1629,531,1614,549)],
        249:[(1617,561,1637,548),(1624,571,1644,558),(1631,581,1651,568)],
        250:[(1643,604,1665,593),(1649,615,1671,604),(1655,626,1677,615)],
        251:[(1656,629,1679,620),(1661,641,1684,632),(1666,653,1689,644)],
        252:[(1806,641,1807,664),(1817,640,1818,663),(1828,639,1829,662)],
        253:[(1834,673,1857,672),(1835,684,1858,683),(1836,695,1859,694)],
        254:[(718,1091,730,1091),(717,1115,729,1115),(716,1139,728,1139)],
        624:[(706,1091,718,1091),(705,1115,717,1115),(704,1139,716,1139)],
        620:[(829,970,852,970),(829,982,852,982),(829,994,852,994)],
        621:[(829,994,852,994),(829,1006,852,1006),(829,1018,852,1018)],
        623:[(768,980,792,980),(768,992,792,992)],
        622:[(768,968,792,968),(768,980,792,980)],
        514:[(768,1004,792,1004),(768,1016,792,1016)],
        526:[(611,915,607,926),(633,923,629,934),(655,931,651,942)],
        626:[(593,955,616,960),(591,966,614,971),(589,977,612,982)],
        625:[(582,1003,582,1015),(606,1003,606,1015),(630,1003,630,1015)],
        602:[(616,900,612,911),(638,908,634,919),(660,916,656,927)],
        603:[(638,840,634,850),(660,848,656,858),(682,856,678,866)],
        604:[(644,827,640,838),(666,835,662,846),(688,843,684,854)],
        605:[(759,835,771,840),(750,858,762,863),(741,881,753,886)],
        606:[(830,861,842,866),(821,884,833,889),(812,907,824,912)],
        564:[(152,432,159,443),(174,419,181,430),(196,406,203,417)],
        565:[(185,485,191,495),(206,473,212,483),(227,461,233,471)],
        566:[(191,495,197,505),(212,483,218,493),(233,471,239,481)],
        567:[(295,489,306,482),(309,508,320,501),(323,527,334,520)],
        637:[(246,701,248,714),(269,697,271,710),(292,693,294,706)],
        636:[(275,597,287,595),(279,621,291,619),(283,645,295,643)],
        572:[(291,594,303,592),(295,618,307,616),(299,642,311,640)],
        573:[(396,642,414,631),(402,652,420,641),(408,662,426,651)],
        635:[(248,714,250,727),(271,710,273,723),(294,706,296,719)],
        634:[(257,779,259,791),(281,775,283,787),(305,771,307,783)],
        633:[(259,791,261,803),(283,787,285,799),(307,783,309,795)],
        631:[(278,871,280,883),(302,867,304,879),(326,863,328,875)],
        629:[(291,939,296,950),(313,930,318,941),(335,921,340,932)],
        628:[(296,950,302,961),(318,941,324,952),(340,932,346,943)],
        580:[(347,1030,354,1040),(368,1016,375,1026),(389,1002,396,1012)],
        630:[(392,872,413,882),(386,883,407,893),(381,892,402,902)],
        627:[(413,882,435,892),(407,893,429,903),(401,904,423,914)],
        575:[(409,728,417,737),(427,713,435,722),(445,698,453,707)],
        576:[(426,779,448,788),(421,791,443,800),(416,803,438,812)],
        578:[(404,827,426,836),(399,839,421,848)],
        579:[(497,734,490,754),(509,738,502,758),(521,742,514,762),(533,746,526,766)],
        527:[(1089,801,1104,789),(1095,812,1113,804),(1099,824,1118,817)],
    }.items():
        for i,((a,b,c,d),(e,f,g,h)) in enumerate(zip(rows,rows[1:])):
            pts = [pt(a,b),pt(c,d),pt(g,h),pt(e,f)]
            if n in (27,55) or 493 <= n <= 500 or 533 <= n <= 543:
                pts = pts[1:]+pts[:1]
            tandem = n in (564,565,566,567,572,575,628,629,631,633,634,635,636,637,580,40,242,243,254,624,526,625,602,603,604,605,606) or 125 <= n <= 131 or n in (100,103,104,105,106,107,108,109) or 501 <= n <= 525 or n in (528,529,544,546,547,558,545) or 28 <= n <= 36
            layout = "single" if n in (632,550,551,514,622,623,578) else ("tandem" if tandem else "side-by-side")
            data["driveways"].append(dict(kind="block_paving",planNumber=n,plotId=homes[n]["id"],
                layout=layout,bay=i+1,
                sitePlanId=homes[n]["sitePlanId"],pts=pts))

    # Separated end bays on the turn, one per household.
    for n,points in {
        632:[(411,813),(433,822),(429,833),(407,824)],
        550:[(443,603),(464,590),(471,601),(450,614)],
        551:[(457,579),(478,566),(485,577),(464,590)],
    }.items():
        data["driveways"].append(dict(kind="block_paving",planNumber=n,plotId=homes[n]["id"],
            sitePlanId=homes[n]["sitePlanId"],layout="single",bay=2,pts=[pt(*q) for q in points]))

    # The coach house has one marked space in the shared court. The
    # adjoining numbered spaces serve other homes, with no private lawn shown.
    coach = next(p for p in json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
                 if p["id"] == "V2-BARRATT-255")
    data["driveways"].append(dict(kind="block_paving",planNumber=255,plotId=coach["id"],
        sitePlanId=coach["sitePlanId"],layout="single",bay=1,
        pts=[pt(1829,703),pt(1840,702),pt(1841,728),pt(1830,729)]))

    # 573 has a separate transverse bay beside the paired spaces.
    data["driveways"].append(dict(kind="block_paving",planNumber=573,plotId=homes[573]["id"],
        sitePlanId=homes[573]["sitePlanId"],layout="single",bay=3,
        pts=[pt(368,675),pt(389,661),pt(396,671),pt(375,685)]))

    # The third 529 bay sits beside the tandem pair on the street.
    data["driveways"].append(dict(kind="block_paving",planNumber=529,plotId=homes[529]["id"],
        sitePlanId=homes[529]["sitePlanId"],layout="single",bay=3,
        pts=[pt(923,826),pt(936,830),pt(944,807),pt(931,803)]))



def trace_cromwell_phase1_frontages(data):
    """Two identifiable gardens and numbered bays on the TW Phase 1 sheet.

    The published building IDs are raster components, not developer plot IDs.
    Source plot numbers are retained separately for review.
    """
    from georef_utils import apply_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["taylor_wimpey_ph1"]
    plots = json.loads((DST.parent / "developer-plans.json").read_text())["plots"]
    def pt(x, y):
        return [round(v, 2) for v in apply_tf(tf, x, y)]
    cases = {
        145: ("V3-TW1-P145", (2, 1), [(486,726),(485,735),(505,739),(503,748)],
              [[(494,680),(515,683),(513,704),(492,701)],
               [(492,704),(513,707),(509,733),(490,731)]]),
        144: ("V3-TW1-P144", (2, 1), [(503,758),(500,779)], []),
        143: ("V3-TW1-P143", (2, 1), [(500,782),(497,804)], []),
        142: ("V3-TW1-P142", (2, 1), [(497,806),(494,825)], []),
        104: ("V3-TW1-P104", (1, 0), [(601,1429),(611,1398),(655,1425),(638,1452)], []),
        103: ("V3-TW1-P103", (1, 0), [(668,1460),(678,1445),(701,1450)],
              [[(650,1456),(664,1461),(659,1480),(645,1474)],
               [(645,1476),(659,1482),(652,1500),(638,1493)]]),
        105: ("V3-TW1-P105", (1, 0), [(529,1369),(558,1382),(555,1416)],
              [[(557,1418),(571,1423),(563,1453),(547,1447)],
               [(546,1450),(562,1456),(553,1478),(536,1472)]]),
        107: ("V3-TW1-P107", (1, 0), [(444,1375),(458,1341),(486,1352)], []),
        106: ("V3-TW1-P106", (1, 0), [(486,1353),(510,1362),(495,1400)], []),
        134: ("V3-TW1-P134", (2, 1), [(585,1331),(628,1348),(621,1368)], []),
        135: ("V3-TW1-P135", (2, 1), [(628,1371),(619,1391)], []),
        131: ("V3-TW1-P131", (2, 1), [(615,1209),(615,1229),(634,1230),(632,1251)],
              [[(531,1202),(551,1210),(547,1220),(527,1212)],
               [(527,1213),(547,1221),(543,1231),(523,1223)]]),
        132: ("V3-TW1-P132", (1, 2), [(612,1268),(624,1252)], []),
        128: ("V3-TW1-P128", (3, 2), [(561,1164),(539,1155)],
              [[(532,1177),(555,1186),(552,1196),(529,1187)],
               [(529,1189),(551,1198),(547,1208),(525,1199)]]),
        129: ("V3-TW1-P129", (3, 2), [(584,1173),(562,1165)],
              [[(540,1158),(561,1166),(555,1184),(533,1175)],
               [(562,1167),(592,1178),(585,1196),(556,1185)]]),
        130: ("V3-TW1-P130", (3, 2), [(617,1160),(635,1168),(627,1203),(597,1193),(597,1179)],
              [[(640,1101),(661,1109),(655,1133),(634,1125)],
               [(634,1127),(655,1135),(646,1159),(625,1151)]]),
        118: ("V3-TW1-P118", (2, 1), [(340,1258),(332,1280)],
              [[(241,1194),(256,1199),(249,1220),(238,1216)],
               [(256,1199),(270,1203),(263,1225),(249,1220)]]),
        117: ("V3-TW1-P117", (2, 1), [(331,1282),(321,1303)], []),
        123: ("V3-TW1-P123", (2, 1), [(391,1069),(382,1092)],
              [[(365,1180),(384,1184),(379,1206),(359,1202)],
               [(384,1184),(403,1189),(398,1210),(379,1206)]]),
        122: ("V3-TW1-P122", (2, 1), [(382,1094),(373,1114)],
              [[(439,1197),(453,1200),(448,1219),(433,1216)],
               [(453,1200),(466,1203),(461,1222),(448,1219)]]),
        121: ("V3-TW1-P121", (2, 1), [(375,1125),(367,1146)],
              [[(334,1222),(351,1229),(347,1241),(330,1234)],
               [(330,1235),(347,1242),(343,1254),(326,1247)]]),
        120: ("V3-TW1-P120", (2, 1), [(367,1148),(359,1169)],
              [[(342,1197),(359,1204),(355,1216),(338,1209)],
               [(338,1210),(355,1217),(351,1228),(334,1221)]]),
        119: ("V3-TW1-P119", (2, 1), [(359,1171),(351,1190)],
              [[(270,1203),(284,1207),(276,1231),(263,1225)],
               [(284,1207),(299,1212),(289,1236),(276,1231)]]),
        125: ("V3-TW1-P125", (3, 2), [(432,1132),(400,1120),(410,1087),(425,1090)],
              [[(386,1123),(400,1128),(392,1150),(378,1145)],
               [(400,1128),(414,1133),(406,1155),(392,1150)]]),
        126: ("V3-TW1-P126", (3, 2), [(456,1142),(433,1133)],
              [[(416,1134),(430,1139),(422,1161),(408,1156)],
               [(430,1139),(444,1144),(436,1166),(422,1161)]]),
        127: ("V3-TW1-P127", (3, 2), [(479,1150),(457,1143)],
              [[(446,1145),(460,1150),(452,1172),(438,1167)],
               [(460,1150),(474,1155),(466,1177),(452,1172)]]),
        160: ("V3-TW1-P160", (0, 3), [(496,861),(498,837)],
              [[(598,848),(622,852),(620,864),(596,860)],
               [(596,861),(620,865),(618,877),(594,873)]]),
        161: ("V3-TW1-P161", (0, 3), [(494,885),(496,863)],
              [[(593,878),(618,882),(616,894),(591,890)],
               [(591,891),(616,895),(614,907),(589,903)]]),
        162: ("V3-TW1-P162", (0, 3), [(492,910),(494,887)],
              [[(541,922),(575,928),(572,938),(538,932)],
               [(577,929),(610,935),(607,948),(574,942)]]),
        157: ("V3-TW1-P157", (0, 3), [(510,763),(512,741)],
              [[(610,750),(635,752),(634,764),(609,762)],
               [(609,763),(634,765),(633,775),(608,773)]]),
        158: ("V3-TW1-P158", (0, 3), [(508,787),(510,765)],
              [[(607,777),(633,779),(632,790),(606,788)],
               [(606,790),(632,792),(630,804),(605,802)]]),
        159: ("V3-TW1-P159", (0, 3), [(506,812),(508,789)],
              [[(550,821),(588,825),(588,839),(550,835)],
               [(589,825),(630,829),(630,843),(589,839)]]),
        154: ("V3-TW1-P154", (0, 3), [(521,664),(522,645),(539,633)],
              [[(618,644),(643,644),(643,656),(618,656)],
               [(618,657),(643,657),(643,669),(618,669)]]),
        155: ("V3-TW1-P155", (0, 3), [(519,689),(521,667)],
              [[(617,670),(643,670),(643,683),(617,683)],
               [(617,684),(643,684),(643,696),(617,696)]]),
        156: ("V3-TW1-P156", (0, 3), [(517,731),(519,692)],
              [[(579,722),(612,724),(612,739),(579,737)],
               [(613,724),(643,726),(643,741),(613,739)]]),
        151: ("V3-TW1-P151", (3, 2), [(584,619),(559,615)],
              [[(569,510),(582,510),(582,529),(569,529)],
               [(582,510),(595,510),(595,529),(582,529)]]),
        152: ("V3-TW1-P152", (3, 2), [(609,618),(586,620)],
              [[(582,621),(614,620),(614,638),(582,639)],
               [(614,620),(642,619),(642,637),(614,638)]]),
        153: ("V3-TW1-P153", (3, 2), [(634,616),(628,618),(610,618)],
              [[(595,510),(609,510),(609,529),(595,529)],
               [(609,510),(623,510),(623,529),(609,529)]]),
        147: ("V3-TW1-P147", (2, 1), [(489,680),(487,700)], []),
        146: ("V3-TW1-P146", (2, 1), [(487,704),(485,725)], []),
        149: ("V3-TW1-P149", (2, 1), [(499,560),(499,581)],
              [[(500,571),(525,571),(525,585),(500,585)],
               [(500,585),(525,585),(525,599),(500,599)]]),
        148: ("V3-TW1-P148", (2, 1), [(499,583),(499,607)], []),
        139: ("V3-TW1-BLDG-7", (0, 1), [(493,950),(485,980)],
              [[(540,941),(573,950),(568,967),(535,958)],
               [(573,950),(606,959),(601,976),(568,967)]]),
        140: ("V3-TW1-P140", (2, 1), [(449,935),(442,961)],
              [[(458,912),(480,920),(475,939),(452,931)],
               [(452,931),(475,939),(469,958),(446,950)]]),
        150: ("V3-TW1-BLDG-1", (1, 0), [(488,522),(499,535),(499,559),(449,559)],
              [[(501,511),(515.5,508),(515.5,537),(501,538)],
               [(515.5,508),(530,505),(530,535),(515.5,537)]]),
        124: ("V3-TW1-BLDG-8", (0, 3), [(410,1031),(403,1061)],
              [[(415,1028),(435,1035),(430,1052),(410,1045)],
               [(410,1045),(430,1052),(424,1070),(404,1063)]]),
    }
    for number, (pid, wall, tail, bays) in cases.items():
        p = next(p for p in plots if p["id"] == pid)
        pts = [p["footprint"][i] for i in wall] + [pt(*q) for q in tail]
        if number == 105:
            garage = next(q for q in plots if q["id"] == "V3-TW1-BLDG-30")
            pts = [p["footprint"][i] for i in wall] + [garage["footprint"][3], garage["footprint"][2]] + [pt(*q) for q in tail]
        if number == 106:
            garage = next(q for q in plots if q["id"] == "V3-TW1-BLDG-30")
            pts = [p["footprint"][i] for i in wall] + [pt(486,1353), garage["footprint"][1],
                                                       garage["footprint"][0], pt(495,1400)]
        if number == 139:
            garage = next(q for q in plots if q["id"] == "V3-TW1-BLDG-6")
            # Follow the ancillary roof edge instead of crossing it.
            pts = [p["footprint"][i] for i in wall] + garage["footprint"][:2] + [pt(485,980)]
        area = abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id=f"GDN-TW1-{number}",plotId=pid,planNumber=number,
            pts=pts,areaM2=round(area,1),sitePlanId=p["sitePlanId"],tone=number%3,
            geometryNote="Indicative enclosure on the Cromwell Place Phase 1 sales sheet."))
        for a,b in zip(pts[1:],pts[2:]+pts[:1]):
            data["fences"].append(dict(kind="timber_fence",p0=a,p1=b))
        for i,ring in enumerate(bays):
            data["driveways"].append(dict(kind="block_paving",plotId=pid,planNumber=number,
                sitePlanId=p["sitePlanId"],bay=i+1,pts=[pt(*q) for q in ring]))

    # The 102 pair is west of the pink row. No private garden is assigned
    # across the red sales-phase line without a distinct boundary.
    p = next(p for p in plots if p["id"] == "V3-TW1-P102")
    for bay, ring in enumerate([
        [(638,1452),(649,1456),(644,1474),(633,1470)],
        [(633,1472),(644,1476),(638,1493),(627,1489)]
    ], 1):
        data["driveways"].append(dict(kind="block_paving",plotId=p["id"],planNumber=102,
            sitePlanId=p["sitePlanId"],bay=bay,pts=[pt(*q) for q in ring]))


def review_gardens(data, plots, buildings, segments, cells):
    """Only publish private outlines tied to a trace and a current home."""
    homes = {p['id'] for p in plots}
    traces = []
    parking = [(rc.bbox_pts(d['pts']),d['pts']) for d in data['driveways'] if d.get('bay')]

    def overlaps(left,right):
        # The concave area sampler can miss a thin sliver between grid points.
        # Strict crossings exclude shared posts and touching party lines.
        def side(a,b,c):
            return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
        return rc.polygon_intersection_area(left,right)>1e-6 or any(
            side(a,b,c)*side(a,b,d)<0 and side(c,d,a)*side(c,d,b)<0
            for a,b in zip(left,left[1:]+left[:1]) for c,d in zip(right,right[1:]+right[:1]))

    for i, (box, pts) in enumerate(parking):
        for bb, poly in buildings + parking[:i]:
            if rc.bboxes_overlap(box,bb) and overlaps(pts,poly):
                print('COLLISION',pts,poly)
                raise ValueError(f'Numbered bay intersects building or another bay at {pts}')

    def edge(a, b):
        return tuple(sorted((tuple(a), tuple(b))))

    for g in data['gardens']:
        traced = g['id'].startswith(('GDN-1B-', 'GDN-2B-', 'GDN-R8-', 'GDN-TW1-'))
        sheet = ('taylor_wimpey_cromwell_ph1.jpg' if g['id'].startswith('GDN-TW1-') else
                 'barratt_r8_r9.jpg' if g['id'].startswith('GDN-R8-') else
                 'barratt_31_' + g['id'].split('-')[1].lower() + '.jpg' if traced else None)
        g.update(sourceSheet=sheet, revision=None, reviewStatus='unverified')
        if not traced:
            continue
        pts = g['pts']
        edges = list(zip(pts, pts[1:] + pts[:1]))
        box = rc.bbox_pts(pts)
        reason = None
        if g.get('plotId') not in homes:
            reason = 'shared block' if g.get('blockId') else 'missing home'
        elif len(pts)<3 or rc.polygon_area(pts)<0.01 or any(a==b for a,b in edges) or any(
                rc.min_dist_seg_to_seg(a,b,c,d)<1e-7
                for i,(a,b) in enumerate(edges) for j,(c,d) in enumerate(edges)
                if i+1 < j and (i,j)!=(0,len(edges)-1)):
            reason = 'invalid ring'
        elif any(rc.bboxes_overlap(box, bb) and overlaps(pts,poly)
                 for bb, poly in buildings):
            reason = 'building'
        elif any(rc.bboxes_overlap(box, bb) and overlaps(pts,poly) for bb,poly in parking):
            if g["id"]=="GDN-R8-130":
                for bb,poly in parking:
                    if rc.bboxes_overlap(box,bb) and overlaps(pts,poly): print("GCONFLICT",poly)
            reason = 'numbered bay'
        elif any(rc.bboxes_overlap(box, bb) and (rc.point_in_poly(*a, pts) or
                 any(rc.min_dist_seg_to_seg(a,b,c,d)<half for c,d in edges))
                 for cell in cells(box) for a,b,half,bb,_ in segments.get(cell, ())):
            reason = 'road'
        if reason is None and g.get('id') in {'GDN-R8-160', 'GDN-R8-162', 'GDN-R8-167'}:
            # These three sales-sheet lawns passed coarse collision checks,
            # but their 5.92 m / 5.14 m registration places them across the
            # corresponding lots on the 2021 approved R8/R9 layout (0.27 m
            # fit RMSE, 0.50 m independent-check RMSE). Keep the traces for
            # review and withhold them until retraced from the approved sheet.
            reason = 'registration'
        if reason is None and g.get('id') in {'GDN-R8-319', 'GDN-R8-320', 'GDN-R8-321', 'GDN-R8-322'}:
            # The broad R8/R9 sales-sheet registration drifts by several metres
            # here, placing these narrow candidate lawns over the source roofs.
            # Keep the digitised references for review until local controls exist.
            reason = 'registration'
        if reason:
            g.update(reviewStatus='withheld', conflict=reason)
            continue
        for other, bb, _ in traces:
            if rc.bboxes_overlap(box, bb) and overlaps(pts,other['pts']):
                for item in (g, other):
                    item.update(reviewStatus='withheld', conflict='garden')
        traces.append((g, box, edges))

    accepted = set()
    for g, _, edges in traces:
        if g.get('conflict'):
            continue
        g['reviewStatus'] = 'indicative'
        # First edge is the house wall, including on gable gardens.
        accepted.update(edge(a,b) for a,b in edges[1:])
    for fence in data['fences']:
        key = edge(fence['p0'], fence['p1'])
        if key in accepted:
            fence['reviewStatus'] = 'indicative'
            accepted.remove(key)


def reconcile_traces(data, roads):
    """Reapply landscape clearance after road revisions, retaining rejected
    features in the digitised source and logging their original indices."""
    def cells(bb):
        for i in range(int(bb[0]//32), int(bb[1]//32)+1):
            for j in range(int(bb[2]//32), int(bb[3]//32)+1):
                yield i, j

    # OSM driveway centre lines can run through the marked parking courts.
    # Keep this exception limited to source-traced courts reviewed against R8.
    private_driveway_segments = set()
    segments = defaultdict(list)
    for road in roads:
        if road.get('source') == 'osm' and road.get('cls') == 'service' and road.get('svc') == 'driveway':
            private_driveway_segments.update((tuple(a),tuple(b)) for a,b in zip(road['pts'],road['pts'][1:]))

        half = (rc.road_width_m(road) or 0) / 2
        if not half:
            continue
        for a, b in zip(road['pts'], road['pts'][1:]):
            bounds = rc.bbox_pts([a, b], half + 0.35)
            for cell in cells(bounds):
                segments[cell].append((a, b, half, bounds, road.get('id') or road.get('name') or 'osm'))
    plots = json.loads((DST.parent / 'willow-grove-plots.json').read_text())['plots']
    frontage = [p for p in plots if p['id'] in ('V2-BARRATT-475','V2-BARRATT-476')]
    buildings = [p['footprint'] for p in plots if p.get('footprint')]
    developer = json.loads((DST.parent / 'developer-plans.json').read_text())['plots']
    buildings += [p['footprint'] for p in developer if p.get('footprint') and p.get('geometryAccuracy') != 'site_plan_plot_boundary']
    buildings += [b['pts'] for b in json.loads((DST.parent / 'town-context.json').read_text())['buildings']]
    bounds_list = [(rc.bbox_pts(poly), poly) for poly in buildings]
    rejected = []
    displaced = []
    numbered_bay_road_conflicts = []
    driveway_overlays = set()
    for key in ('trees', 'gardens', 'fences', 'patios', 'driveways'):
        keep = []
        for index, feature in enumerate(data[key]):
            if key == 'trees':
                points = [(feature['x'], feature['z'])]
            elif key != 'fences':
                points = [poly_centroid(feature['pts'])]
            else:
                points = [feature['p0'], feature['p1']]
            # The two Alder Street entrances are open on the 1B plan.
            # Raster garden outlines here include false front fences.
            if key == 'fences':
                x,z = [(a+b)/2 for a,b in zip(*points)]
                if any(3.8 < (x-p['x'])*0.9563+(z-p['z'])*0.2924 < 10
                       and abs((z-p['z'])*0.9563-(x-p['x'])*0.2924) < 2.1 for p in frontage):
                    displaced.append([key,index])
                    continue
            bbox = rc.bbox_pts(points)
            if len(points) == 1 and any(rc.bboxes_overlap(bbox, bb) and rc.point_in_poly(*points[0], poly)
                                        for bb, poly in bounds_list):
                displaced.append([key, index])
                continue
            for a, b, half, bounds, road_id in (item for cell in cells(bbox) for item in segments.get(cell, ())):
                if not rc.bboxes_overlap(bbox, bounds):
                    continue
                distance = (rc.dist_pt_seg(*points[0], a, b) if len(points) == 1
                            else rc.min_dist_seg_to_seg(*points, a, b))
                if distance < half + (0.35 if key == 'trees' else 0):
                    if (key == 'driveways' and feature.get('bay') and
                        feature.get('plotId') in {'V2-BARRATT-148','V2-BARRATT-149','V2-BARRATT-152'} and
                        (tuple(a),tuple(b)) in private_driveway_segments):
                        driveway_overlays.add((feature['plotId'],feature['bay']))
                        continue
                    rejected.append([key, index, road_id])
                    if key == 'driveways' and feature.get('bay') and feature.get('plotId'):
                        numbered_bay_road_conflicts.append(dict(plotId=feature['plotId'], bay=feature['bay'], roadId=road_id))
                    break
            else:
                keep.append(feature)
        data[key] = keep
        data['metadata']['counts'][key] = len(keep)
    data['metadata']['buildingConflictsBySourceIndex'] = displaced
    review_gardens(data, plots + developer, bounds_list, segments, cells)
    paths = []
    for index, path in enumerate(data['footpaths']):
        pts = path['pts']
        if any(rc.bboxes_overlap(rc.bbox_pts([a,b], 0.1), bb)
               and any(rc.min_dist_seg_to_seg(a,b,c,d) < 0.1 for c,d in zip(poly, poly[1:]+poly[:1]))
               for a,b in zip(pts, pts[1:]) for bb,poly in bounds_list):
            displaced.append(['footpaths', index])
        else:
            paths.append(path)
    data['footpaths'] = paths
    counts = data['metadata']['counts']
    counts['footpaths'] = len(paths)
    counts['matchedPlotGardens'] = sum(bool(g.get('plotId')) for g in data['gardens'])
    counts['brickWalls'] = sum(f['kind'] == 'brick_wall' for f in data['fences'])
    data['metadata']['roadConflictsBySourceIndex'] = rejected
    data['metadata']['numberedBayRoadConflicts'] = numbered_bay_road_conflicts
    data['metadata']['numberedBayDrivewayOverlays'] = [dict(plotId=p,bay=b) for p,b in sorted(driveway_overlays)]


def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Missing canonical site details source: {SRC}")
    data = json.loads(SRC.read_text(encoding="utf-8"))
    trace_cromwell_phase1_frontages(data)
    trace_hazel_blue(data)
    trace_hazel_1b_end(data)
    trace_hazel_402(data)
    trace_hazel_404(data)
    trace_r8_east(data)
    trace_r8_next(data)
    trace_r8_130(data)
    trace_r8_132(data)
    trace_r8_131(data)
    trace_r8_133(data)
    trace_r8_134(data)
    trace_r8_south_frontage(data)
    trace_r8_numbered_bays(data)
    trace_r8_bend_gardens(data)
    trace_hazel_shared(data)
    trace_hazel_south(data)
    trace_larch_377(data)
    trace_larch_289(data)
    trace_larch_292(data)
    trace_larch_290(data)
    trace_larch_pairs(data)
    trace_larch_south_pair(data)
    trace_larch_south_row(data)
    trace_larch_turn(data)
    trace_larch_west(data)
    trace_larch_rear_gardens(data)
    trace_larch_side_bays(data)
    trace_larch_306(data)
    trace_larch_east(data)
    trace_larch_drive(data)
    trace_hazel_corner(data)
    trace_alder_corner(data)
    trace_west_row(data)
    trace_2b_255_parking(data)
    trace_bend(data)
    reconcile_traces(data, json.loads((DST.parent / "town-context.json").read_text())["roads"])
    DST.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    counts = data.get("metadata", {}).get("counts", {})
    print(f"Published {DST.relative_to(REPO)} ({DST.stat().st_size / 1024:.1f} KB) — {counts}")


if __name__ == "__main__":
    main()
