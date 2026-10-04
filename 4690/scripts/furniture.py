"""4690 house furniture builders, starting with the photo-reference family room.

Run this file manually in Blender: Text > Open > Run Script.
No import or execution of house.py is required. Furniture uses the same plan
coordinates and lives in its own H4690_Furniture collection, outside the house.
Rerunning replaces only this script's tagged objects (plus legacy Family photo
objects in the old house furniture collection). House geometry stays untouched.
Keep future room furniture builders here; fixed architectural built-ins stay in
house.py. Family-room geometry, materials, and placement are unchanged.
"""
import math
import random
from mathutils import Matrix, Vector


def build_family_furniture(*, material, box, mesh, beam, pt, root,
                           SCALE, fz, thick, ceramic, dark):
    """Build the family-room furniture into the house's furniture collection."""
    def photo_family_furniture():
        # View from the kitchen toward the existing north-wall fireplace.
        # Photo-based sizes; nothing changes the shell or the fireplace.
        group = 'Interior furniture'
        linen = material('Family slipcover natural linen',(.78,.75,.66),.95,.001)
        piping = material('Family cushion piping',(.65,.61,.52),.92)
        cream = material('Family furniture cream paint',(.88,.85,.74),.48)
        honey = material('Family furniture honey tops',(.53,.29,.10),.40,.001)
        wicker = material('Family woven basket',(.38,.24,.10),.86)
        green = material('Family botanical green',(.15,.28,.16),.80)
        leaves = [material('Family foliage %d' % i,c,.85) for i,c in enumerate([
            (.09,.19,.07),(.17,.29,.10),(.23,.36,.14),(.12,.25,.13)])]
        shade = material('Family warm linen lampshades',(.95,.84,.56),.88)
        shade.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value = (1,.77,.40,1)
        shade.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = .18
        tvscreen = material('Family television screen',(.012,.019,.022),.15)
        rng = random.Random(4690337)

        def soft(name,center,size,mat=cream,angle=0,radius=.008):
            ob = box('Family photo '+name,center,size,mat,group,angle)
            if radius:
                bevel = ob.modifiers.new('Rounded furniture edges','BEVEL')
                bevel.width = radius
                bevel.segments = 5 if radius > .025 else 3
            return ob

        def turned(name,center,profile,mat=cream,segments=32):
            # Profile is (height,radius); supports hollow bowls/shades too.
            center = Vector(center)
            verts,faces = [],[]
            for z,r in profile:
                for j in range(segments):
                    t = 2*math.pi*j/segments
                    verts.append(tuple(center+Vector((r*math.cos(t),r*math.sin(t),z))))
            for row in range(len(profile)-1):
                for j in range(segments):
                    a = row*segments+j
                    b = row*segments+(j+1)%segments
                    faces.append((a,b,b+segments,a+segments))
            faces += [tuple(reversed(range(segments))),
                      tuple(range((len(profile)-1)*segments,len(profile)*segments))]
            ob = mesh('Family photo '+name,verts,faces,mat,group)
            for face in ob.data.polygons:
                if len(face.vertices) == 4:
                    face.use_smooth = True
            return ob

        def upholstered(name,p,width,angle):
            # Local front is -Y; rotate the west sofa to face east.
            base = Vector(pt(p,fz))
            def q(x,y,z):
                return base+Vector((x*math.cos(angle)-y*math.sin(angle),
                                    x*math.sin(angle)+y*math.cos(angle),z))
            def piece(label,x,y,z,size,r=.065):
                return soft(name+' '+label,q(x,y,z),size,linen,angle,r)
            piece('soft base',0,0,.275,(width,.90,.40))
            piece('upholstered back',0,.34,.68,(width,.22,.69))
            # Individual skirt panels and small breaks, not a floating box.
            for i in range(3):
                x = -width/2+(i+.5)*width/3
                piece('front skirt',x,-.445,.19,(width/3-.008,.025,.30),.01)
                piece('rear skirt',x,.445,.19,(width/3-.008,.025,.30),.01)
            for side in (-1,1):
                piece('side skirt',side*(width/2-.01),0,.19,(.025,.88,.30),.01)
                piece('rolled arm',side*(width/2-.12),-.025,.64,(.25,.92,.28),.115)
            usable = width-.48
            for i in range(2):
                x = (i-.5)*usable/2
                w = usable/2-.016
                piece('seat cushion',x,-.09,.49,(w,.65,.18),.075)
                back = piece('loose back cushion',x,.22,.79,(w+.015,.22,.53),.09)
                # Gentle backwards lean around the sofa's local X axis.
                back.rotation_euler = (Matrix.Rotation(angle,4,'Z') @
                                       Matrix.Rotation(math.radians(-8),4,'X')).to_euler()
                # Fine cushion welt along the visible front edge.
                beam('Family photo '+name+' cushion welt',
                     q(x-w/2+.055,-.413,.50),q(x+w/2-.055,-.413,.50),
                     .008,piping,group)
            for side in (-1,1):
                pillow = piece('throw pillow',side*(width/2-.35),.04,.77,
                               (.34,.19,.34),.085)
                pillow.rotation_euler = (Matrix.Rotation(angle,4,'Z') @
                                         Matrix.Rotation(side*.14,4,'Y')).to_euler()

        upholstered('west sofa',(402,337),1.90,math.pi/2)
        upholstered('fireplace-facing loveseat',(485,411),1.90,math.pi)

        def table(name,p,w,d,h,lower=False,drawers=False):
            base = Vector(pt(p,fz))
            def q(x,y,z):
                return base+Vector((x,y,z))
            soft(name+' honey top',q(0,0,h-.025),(w,d,.05),honey,radius=.016)
            soft(name+' top molding',q(0,0,h-.06),(w-.025,d-.025,.035))
            for sy in (-1,1):
                soft(name+' apron',q(0,sy*(d/2-.065),h-.145),(w-.12,.045,.16))
            for sx in (-1,1):
                soft(name+' end apron',q(sx*(w/2-.065),0,h-.145),(.045,d-.12,.16))
                for sy in (-1,1):
                    leg = q(sx*(w/2-.085),sy*(d/2-.085),0)
                    turned(name+' turned leg',leg,[(0,.032),(.04,.042),
                           (h*.42,.036),(h*.55,.07),(h*.63,.068),
                           (h*.70,.041),(h-.08,.043)])
                    soft(name+' leg block',leg+Vector((0,0,h-.16)),(.105,.105,.17))
            if lower:
                soft(name+' lower shelf',q(0,0,.16),(w-.10,d-.10,.035))
            if drawers:
                for side in (-1,1):
                    soft(name+' drawer face',q(side*w/4,-d/2+.025,h-.15),
                         (w/2-.055,.035,.14))
                    soft(name+' drawer knob',q(side*w/4,-d/2-.008,h-.15),
                         (.03,.035,.03),radius=.014)
            return base

        table('coffee table',(477,345),1.10,.70,.44)
        table('sofa console',(477,451),1.55,.43,.79,True,True)
        table('east lamp table',(553,414),.65,.68,.64)
        table('west lamp table',(397,271),.52,.52,.62)
        # Green-bordered decorative inserts on the honey-colored tops.
        for name,p,w,d,z in [('coffee',(477,345),.88,.49,.443),
                             ('east',(553,414),.48,.51,.643)]:
            soft(name+' botanical border',pt(p,fz+z),(w,d,.006),green,radius=.002)
            soft(name+' botanical inset',pt(p,fz+z+.004),(w-.055,d-.055,.004),cream,radius=.001)
            for i in range(14):
                x = rng.uniform(-w*.39,w*.39)
                y = rng.uniform(-d*.36,d*.36)
                soft('table botanical leaf',Vector(pt(p,fz+z+.007))+Vector((x,y,0)),
                     (.036,.015,.002),green,rng.uniform(0,math.pi),.001)

        def lamp(p,h):
            base = Vector(pt(p,fz+h))
            soft('lamp square foot',base+Vector((0,0,.025)),(.22,.22,.05))
            turned('lamp sculpted stem',base,[(.05,.085),(.09,.072),(.13,.072),
                   (.18,.043),(.28,.031),(.36,.055),(.41,.067),(.45,.037),(.50,.026)])
            # Open-bottom tapered shade with an inner surface.
            turned('tapered linen shade',base,[(.45,.255),(.84,.15),
                   (.84,.143),(.453,.248)],shade,64)
            turned('shade lower binding',base,[(.447,.256),(.459,.256)],cream,64)
            turned('shade upper binding',base,[(.833,.151),(.845,.151)],cream,64)
            for i in range(48):
                t = 2*math.pi*i/48
                beam('Family photo shade pleat',
                     base+Vector((.255*math.cos(t),.255*math.sin(t),.46)),
                     base+Vector((.15*math.cos(t),.15*math.sin(t),.835)),
                     .002,cream,group)
        lamp((553,414),.64)
        lamp((397,271),.62)

        # Television to the LEFT of the fireplace, facing the seating.
        table('TV stand',(421,258),.95,.43,.58,True)
        base = Vector(pt((421,258),fz))
        soft('TV foot',base+Vector((0,0,.595)),(.40,.24,.03),dark)
        soft('TV neck',base+Vector((0,0,.64)),(.055,.065,.08),dark)
        soft('TV housing',base+Vector((0,0,.98)),(.94,.075,.59),dark)
        soft('TV screen',base+Vector((0,-.041,.98)),(.89,.008,.535),tvscreen,radius=.004)
        soft('TV receiver',base+Vector((0,0,.215)),(.36,.24,.075),dark)

        # Small cream chair beside, not across, the fireplace.
        c = Vector(pt((562,233),fz))
        soft('accent chair seat',c+Vector((0,0,.46)),(.58,.55,.10),linen,radius=.045)
        for sx in (-1,1):
            for sy in (-1,1):
                beam('Family photo accent chair leg',c+Vector((sx*.24,sy*.22,0)),
                     c+Vector((sx*.22,sy*.22,.44)),.035,cream,group)
            beam('Family photo accent chair back post',c+Vector((sx*.25,.24,.40)),
                 c+Vector((sx*.25,.24,.99)),.035,cream,group)
        soft('accent chair top rail',c+Vector((0,.24,.95)),(.54,.045,.09))
        for x in (-.16,-.08,0,.08,.16):
            beam('Family photo accent chair back spindle',c+Vector((x,.24,.49)),
                 c+Vector((x,.24,.92)),.022,cream,group)

        # Console tray, pottery, and lower-shelf serving bowls.
        tray = Vector(pt((477,451),fz+.79))
        soft('woven tray bottom',tray+Vector((0,0,.018)),(.66,.30,.035),wicker)
        for sy in (-1,1):
            soft('woven tray rim',tray+Vector((0,sy*.145,.06)),(.67,.02,.09),wicker)
        for sx in (-1,1):
            soft('woven tray end',tray+Vector((sx*.325,0,.06)),(.02,.30,.09),wicker)
        for i in range(28):
            x = -.31+i*.023
            for sy in (-1,1):
                beam('Family photo basket weave',tray+Vector((x,sy*.157,.022)),
                     tray+Vector((x,sy*.157,.10)),.004,honey,group)
        for x in (-.19,0,.19):
            turned('tray ceramic vessel',tray+Vector((x,0,.035)),
                   [(0,.035),(.025,.052),(.12,.053),(.16,.038),(.16,.032),(.025,.030)],ceramic)
        for x in (-.45,0,.45):
            turned('console serving bowl',Vector(pt((477,451),fz+.18))+Vector((x,0,0)),
                   [(0,.07),(.035,.105),(.11,.145),(.12,.145),(.12,.13),(.025,.065)],ceramic)
        # Candlesticks and a shallow bowl on the coffee table.
        for x in (-.38,.38):
            b = Vector(pt((477,345),fz+.45))+Vector((x,0,0))
            turned('coffee candlestick',b,[(0,.055),(.03,.055),(.06,.025),
                   (.18,.018),(.22,.045),(.24,.045)])
            turned('pillar candle',b,[(.24,.027),(.34,.027)],ceramic)
        turned('coffee display bowl',pt((477,345),fz+.45),
               [(0,.075),(.07,.14),(.085,.14),(.085,.125),(.015,.06)],wicker)

        # Tall three-tier topiary beside the console; leaf mesh is batched.
        plant = Vector(pt((397,416),fz))
        turned('topiary basket planter',plant,[(0,.17),(.04,.18),(.36,.23),
               (.39,.23),(.39,.205),(.06,.145)],wicker)
        beam('Family photo topiary trunk',plant+Vector((0,0,.25)),
             plant+Vector((0,0,2.22)),.043,honey,group)
        verts,faces,indices = [],[],[]
        for z,r in ((.84,.30),(1.46,.35),(2.05,.29)):
            for i in range(160):
                direction = Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1)))
                if direction.length < .01:
                    continue
                direction.normalize()
                center = plant+Vector((0,0,z))+direction*r*rng.uniform(.58,1)
                axis = direction.cross(Vector((0,0,1)))
                if axis.length < .01:
                    axis = Vector((1,0,0))
                axis.normalize()
                start = len(verts)
                verts.extend(tuple(v) for v in (center-direction*.065,
                             center+axis*.026,center+direction*.065,
                             center-axis*.026,center+Vector((0,0,.013))))
                faces.extend((start+a,start+b,start+4) for a,b in ((0,1),(1,2),(2,3),(3,0)))
                indices.extend([rng.randrange(len(leaves))]*4)
        ob = mesh('Family photo topiary individual leaves',verts,faces,None,group)
        for mat in leaves:
            ob.data.materials.append(mat)
        for face,index in zip(ob.data.polygons,indices):
            face.material_index = index

        # Narrow cookware display rack on the west wall, behind the plant.
        rack = Vector(pt((384,466),fz))
        for sx in (-1,1):
            for sy in (-1,1):
                beam('Family photo pot rack upright',rack+Vector((sx*.13,sy*.20,0)),
                     rack+Vector((sx*.11,sy*.14,1.88)),.016,dark,group)
        pot_colors = [material('Family enamel pot '+str(i),c,.22) for i,c in enumerate([
            (.025,.14,.27),(.09,.28,.10),(.45,.045,.02),(.83,.81,.69)])]
        for i in range(7):
            z = .13+i*.245
            soft('pot rack shelf',rack+Vector((0,0,z)),(.30,.40,.018),dark)
            mat = pot_colors[i%len(pot_colors)]
            turned('enamel display pot',rack+Vector((0,0,z+.01)),
                   [(0,.10),(.025,.13),(.12,.13),(.13,.14),(.145,.10)],mat)
            turned('pot lid knob',rack+Vector((0,0,z+.01)),[(.145,.02),(.17,.02)],dark)
            for sy in (-1,1):
                soft('pot handle',rack+Vector((0,sy*.145,z+.10)),(.10,.05,.025),mat)

        # Botanical picture on the west wall above the sofa.
        picture = Vector(pt((367+thick/(2*SCALE)+1,337),1.72))
        soft('botanical picture frame',picture,(.035,1.05,.72),honey)
        soft('botanical picture mat',picture+Vector((.022,0,0)),(.01,.99,.66),green)
        soft('botanical picture paper',picture+Vector((.030,0,0)),(.006,.87,.55),cream)
        for i in range(40):
            y,z = rng.uniform(-.39,.39),rng.uniform(-.23,.23)
            soft('botanical picture motif',picture+Vector((.035,y,z)),
                 (.003,.055,.025),green,radius=.001)

        root['family_furniture_reference'] = (
            'User fireplace-room photo: two cream sofas, turned-leg honey-top '
            'tables, console, pleated lamps, left-side TV stand, accent chair, '
            'topiary, cookware rack and decorative pottery; estimated sizes'
        )
        # Maintain the pool-side route and stop before the kitchen island.
        assert 607-(553+.325/SCALE) > .65/SCALE
        assert 451+.215/SCALE < 496

    photo_family_furniture()


def build_pool_bedroom_furniture(*, material, box, mesh, beam, pt, root,
                                 SCALE, fz, dark, ceramic):
    """Bedroom 3: photo-estimated furniture; architecture stays untouched."""
    group = 'Interior furniture'
    wood = material('Bedroom 3 golden walnut',(.31,.145,.047),.43,.001)
    panel = material('Bedroom 3 walnut panels',(.39,.20,.075),.49,.001)
    cream = material('Bedroom 3 cream chair',(.86,.83,.70),.55)
    linen = material('Bedroom 3 ivory mattress',(.85,.82,.73),.95,.001)
    brass = material('Bedroom 3 aged brass',(.32,.23,.10),.28)
    brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .7
    quilt = [material('Bedroom 3 quilt '+str(i),c,.96,.001) for i,c in enumerate([
        (.53,.065,.08),(.15,.24,.35),(.69,.68,.55),(.30,.39,.24),
        (.77,.73,.62),(.34,.38,.43),(.65,.24,.22)])]
    rng = random.Random(46903224)

    def soft(label,center,size,mat=wood,angle=0,radius=.008):
        ob = box('Bedroom 3 photo '+label,center,size,mat,group,angle)
        bevel = ob.modifiers.new('Soft furniture edges','BEVEL')
        bevel.width = radius
        bevel.segments = 3
        return ob

    def turned(label,base,profile,mat=wood,segments=24):
        base = Vector(base)
        verts,faces = [],[]
        for z,r in profile:
            for j in range(segments):
                t = 2*math.pi*j/segments
                verts.append(tuple(base+Vector((r*math.cos(t),r*math.sin(t),z))))
        for row in range(len(profile)-1):
            for j in range(segments):
                a = row*segments+j
                b = row*segments+(j+1)%segments
                faces.append((a,b,b+segments,a+segments))
        faces += [tuple(reversed(range(segments))),
                  tuple(range((len(profile)-1)*segments,len(profile)*segments))]
        ob = mesh('Bedroom 3 photo '+label,verts,faces,mat,group)
        for face in ob.data.polygons:
            if len(face.vertices) == 4:
                face.use_smooth = True
        return ob

    # Headboard on the north wall; bath door occupies x=308..354, y=224.
    # The single bed stays west of that door, with a clear eastern aisle.
    bed = Vector(pt((267,289),fz))
    def q(x,y,z):
        return bed+Vector((x,y,z))
    soft('bed platform',q(0,0,.32),(1.10,2.10,.14))
    for x in (-.53,.53):
        soft('bed side rail',q(x,0,.39),(.065,2.10,.22),panel)
        for y in (-1.04,1.04):
            turned('bed turned post',q(x,y,0),[(0,.04),(.08,.055),(.14,.055),
                    (.20,.038),(.28,.064),(.34,.05),(.40,.044),
                    (1.14 if y > 0 else .73,.044)])
            top = 1.14 if y > 0 else .73
            turned('bed post finial',q(x,y,top),[(0,.055),(.03,.037),
                    (.065,.052),(.10,.031),(.11,.005)])
    for y,top in ((1.04,1.10),(-1.04,.68)):
        soft('headboard' if y > 0 else 'footboard',q(0,y,(.30+top)/2),
             (1.04,.065,top-.30),panel)
        soft('bed end cap',q(0,y,top),(1.12,.09,.055))
        for x in (-.40,-.27,-.14,0,.14,.27,.40):
            soft('bed panel vertical groove',q(x,y-.036,(.36+top-.06)/2),
                 (.007,.005,top-.42),wood,radius=.001)
    soft('single mattress',q(0,0,.51),(1.00,1.99,.25),linen,radius=.065)
    soft('quilted pillow',q(0,.69,.72),(.76,.43,.15),quilt[4],radius=.065)
    # Patchwork surface bends over both sides and the foot of the mattress.
    # Batched geometry keeps this detailed textile to a single object.
    verts,faces,indices = [],[],[]
    def surface(x,y):
        side = max(0,abs(x)-.50)
        foot = max(0,-y-.99)
        return q(x,y,.648-max(side,foot)*1.15+.004*math.sin(x*22+y*17))
    for ix in range(7):
        for iy in range(10):
            x0 = -.77+ix*1.54/7
            y0 = -1.22+iy*1.95/10
            base_color = rng.randrange(len(quilt))
            # Alternate stripe direction from patch to patch, like the photo.
            for stripe in range(8):
                xa,xb = x0,x0+1.54/7
                ya,yb = y0,y0+1.95/10
                if (ix+iy)%2:
                    xa += stripe*(1.54/7)/8
                    xb = xa+(1.54/7)/8
                else:
                    ya += stripe*(1.95/10)/8
                    yb = ya+(1.95/10)/8
                start = len(verts)
                verts.extend(tuple(surface(x,y)) for x,y in
                             ((xa,ya),(xb,ya),(xb,yb),(xa,yb)))
                faces.append(tuple(range(start,start+4)))
                indices.append(base_color if stripe%3 else 4)
    ob = mesh('Bedroom 3 photo draped striped patchwork quilt',verts,faces,None,group)
    for mat in quilt:
        ob.data.materials.append(mat)
    for face,index in zip(ob.data.polygons,indices):
        face.material_index = index
    solid = ob.modifiers.new('Quilt thickness','SOLIDIFY')
    solid.thickness = .006
    # Matching patterned stripes across the pillow's top.
    for i in range(15):
        soft('pillow stripe',q(-.34+i*.048,.69,.797),(.016,.33,.003),
             quilt[i%len(quilt)],radius=.001)

    # Dresser against the west wall, facing east (local front = -Y).
    dresser = Vector(pt((184,359),fz))
    angle = math.pi/2
    def dq(x,y,z):
        return dresser+Vector((-y,x,z))
    soft('dresser carcass',dq(0,0,.47),(1.20,.49,.76),wood,angle)
    soft('dresser overhanging top',dq(0,0,.89),(1.28,.56,.055),panel,angle)
    soft('dresser base molding',dq(0,0,.13),(1.25,.53,.07),wood,angle)
    for x in (-.53,.53):
        for y in (-.19,.19):
            turned('dresser foot',dq(x,y,0),[(0,.035),(.04,.046),(.10,.028),(.16,.04)])
    for row in range(3):
        z = .25+row*.215
        soft('dresser drawer face',dq(0,-.259,z),(1.09,.035,.19),panel,angle)
        soft('drawer inset',dq(0,-.281,z),(.98,.012,.12),wood,angle)
        for x in (-.34,.34):
            turned('drawer brass knob',dq(x,-.302,z),[(0,.017),(.02,.017)],brass)
    # Pleated striped lampshade on the dresser; no scene lights added.
    lamp = dq(.27,0,.92)
    soft('lamp square foot',lamp+Vector((0,0,.02)),(.18,.18,.04),cream)
    turned('lamp ivory stem',lamp,[(.04,.065),(.08,.075),(.12,.035),
            (.31,.022),(.36,.045),(.40,.032)],cream)
    turned('lamp shade',lamp,[(.36,.22),(.70,.145),(.70,.138),(.365,.213)],linen,48)
    for i in range(48):
        t = 2*math.pi*i/48
        beam('Bedroom 3 photo shade stripe',lamp+Vector((.222*math.cos(t),.222*math.sin(t),.365)),
             lamp+Vector((.146*math.cos(t),.146*math.sin(t),.695)),.007,
             quilt[1] if i%2 else cream,group)

    chair = Vector(pt((187,301),fz))
    def cq(x,y,z):
        return chair+Vector((-y,x,z))
    soft('cream chair seat',cq(0,0,.46),(.49,.47,.085),linen,angle,radius=.035)
    for x in (-.20,.20):
        for y in (-.18,.18):
            beam('Bedroom 3 photo chair leg',cq(x*1.08,y*1.08,0),cq(x,y,.44),.035,cream,group)
        beam('Bedroom 3 photo chair back post',cq(x,.19,.38),cq(x,.22,1.02),.035,cream,group)
        beam('Bedroom 3 photo chair stretcher',cq(x,-.18,.20),cq(x,.18,.20),.025,cream,group)
    soft('chair crest rail',cq(0,.22,1.01),(.46,.045,.07),cream,angle)
    for x in (-.15,-.075,0,.075,.15):
        beam('Bedroom 3 photo chair spindle',cq(x,.19,.50),cq(x,.22,.97),.018,cream,group)

    # Tall open walnut bookcase on the east wall, south of the bath approach.
    shelf = Vector(pt((351,350),fz))
    def sq(x,y,z):
        return shelf+Vector((x,y,z))
    soft('bookcase back',sq(.145,0,1.02),(.025,.91,1.98),panel)
    for y in (-.445,.445):
        soft('bookcase side',sq(0,y,1.02),(.32,.035,1.98))
        soft('bookcase face stile',sq(-.17,y,1.02),(.055,.055,1.98))
    for z in (.10,.48,.87,1.26,1.65,2.02):
        soft('bookcase shelf',sq(0,0,z),(.33,.89,.03),panel)
    soft('bookcase crown',sq(0,0,2.065),(.39,1.00,.065))
    pages = material('Bedroom 3 book pages',(.72,.68,.56),.95)
    for level,z in enumerate((.12,.50,.89,1.28)):
        for i in range(7 if level%2 else 4):
            y = -.36+i*.075
            h = rng.uniform(.18,.29)
            soft('book page block',sq(-.025,y,z+h/2),(.22,.045,h),pages,radius=.001)
            soft('book spine',sq(-.14,y,z+h/2),(.015,.052,h+.006),
                 quilt[(i+level)%len(quilt)],radius=.002)
    # Small abstract carved figure on top, suggested by the reference photo.
    turned('bookcase sculpture base',sq(0,0,2.10),[(0,.075),(.035,.075)],wood)
    soft('carved figure body',sq(0,0,2.27),(.09,.08,.23),wood,radius=.025)
    turned('carved figure head',sq(0,0,2.39),[(0,.035),(.04,.055),(.085,.03)],wood)
    for y in (-.027,.027):
        beam('Bedroom 3 photo sculpture leg',sq(0,y,2.13),sq(0,y,2.23),.025,wood,group)

    # Wall clock beside the bathroom doorway (no wall or window changes).
    clock = Vector(pt((381-80,228),1.96))
    def disc(label,r,offset,mat):
        vs = [tuple(clock+Vector((r*math.cos(2*math.pi*i/48),offset,
                                  r*math.sin(2*math.pi*i/48)))) for i in range(48)]
        mesh('Bedroom 3 photo clock '+label,vs,[tuple(range(48))],mat,group)
    disc('dark rim',.145,0,dark)
    disc('ivory face',.130,-.004,ceramic)
    for i in range(12):
        t = 2*math.pi*i/12
        beam('Bedroom 3 photo clock tick',clock+Vector((.111*math.sin(t),-.008,.111*math.cos(t))),
             clock+Vector((.122*math.sin(t),-.008,.122*math.cos(t))),.004,dark,group)
    beam('Bedroom 3 photo clock hour hand',clock+Vector((0,-.012,0)),
         clock+Vector((.055,-.012,.025)),.007,dark,group)
    beam('Bedroom 3 photo clock minute hand',clock+Vector((0,-.013,0)),
         clock+Vector((-.045,-.013,.085)),.006,dark,group)
    # Photo-style white ceiling fan, entirely below the existing ceiling.
    fan = Vector(pt((250,315),0))
    turned('fan ceiling canopy',fan,[(3.07,.09),(3.17,.09)],cream)
    beam('Bedroom 3 photo fan downrod',fan+Vector((0,0,2.86)),fan+Vector((0,0,3.10)),.035,cream,group)
    turned('fan motor',fan,[(2.77,.10),(2.80,.14),(2.88,.14),(2.91,.09)],cream)
    for i in range(5):
        t = i*2*math.pi/5
        soft('ceiling fan blade',fan+Vector((.37*math.cos(t),.37*math.sin(t),2.84)),
             (.54,.14,.022),cream,t,radius=.02)
    for i in range(3):
        t = i*2*math.pi/3
        turned('fan frosted light shade',fan+Vector((.10*math.cos(t),.10*math.sin(t),2.66)),
                [(0,.06),(.04,.075),(.11,.035)],ceramic)

    assert 267+.57/SCALE < 308  # Bed never crosses the bathroom door.
    assert 350+.50/SCALE < 400  # Bookcase stops before the closet wall.
    root['bedroom_3_furniture_reference'] = (
        'Pool-bath-adjacent bedroom photo: walnut single bed, striped patchwork '
        'quilt, dresser and lamp, cream spindle chair, walnut bookcase, clock '
        'and white ceiling fan; dimensions and placement estimated'
    )


def main():
    """Manual Blender entry point; independent of house.py and its globals."""
    import bpy
    import bmesh

    # Match house.py's plan transform and finished-floor elevation.
    scale = 13.0 * 0.3048 / 207.0
    floor_z = .045 + .009
    wall_thickness = .115
    owner = 'H4690_furniture_script'
    root = bpy.data.collections.get('H4690_Furniture')
    if root is None:
        root = bpy.data.collections.new('H4690_Furniture')
    if root.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(root)

    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    # Migrate away from the previous house-owned furniture without duplicates.
    legacy = bpy.data.collections.get('H4690_Interior furniture')
    for ob in list(bpy.data.objects):
        old_family = (legacy is not None and ob.name in legacy.objects and
                      ob.name.startswith('Family photo '))
        if ob.get('furniture_owner') == owner or old_family:
            data = ob.data if ob.type == 'MESH' else None
            bpy.data.objects.remove(ob,do_unlink=True)
            if data is not None and data.users == 0:
                bpy.data.meshes.remove(data)

    def pt(p,z=0):
        return ((p[0]-710)*scale,(1080-p[1])*scale,z)

    def material(name,color,roughness=.6,noise=0):
        # Separate material namespace: never edit the house's materials.
        m = bpy.data.materials.get('H4690_Furniture_'+name)
        if m is None:
            m = bpy.data.materials.new('H4690_Furniture_'+name)
        m.diffuse_color = (*color,1)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        nodes.clear()
        output = nodes.new('ShaderNodeOutputMaterial')
        shader = nodes.new('ShaderNodeBsdfPrincipled')
        shader.inputs['Base Color'].default_value = (*color,1)
        shader.inputs['Roughness'].default_value = roughness
        m.node_tree.links.new(shader.outputs['BSDF'],output.inputs['Surface'])
        if noise:
            tex = nodes.new('ShaderNodeTexNoise')
            tex.inputs['Scale'].default_value = 95
            bump = nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value = .28
            bump.inputs['Distance'].default_value = noise
            m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
            m.node_tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
        return m

    def mesh(name,verts,faces,mat,group='Interior furniture'):
        data = bpy.data.meshes.new('H4690_Furniture_'+name)
        data.from_pydata(verts,[],faces)
        data.update()
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        ob = bpy.data.objects.new(name,data)
        root.objects.link(ob)
        ob['furniture_owner'] = owner
        if mat:
            data.materials.append(mat)
        return ob

    def box(name,center,size,mat,group='Interior furniture',angle=0):
        x,y,z = (s/2 for s in size)
        verts = [(a*x,b*y,c*z) for a,b,c in
                 [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                  (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        ob = mesh(name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),
                             (1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group)
        ob.location = center
        ob.rotation_euler.z = angle
        return ob

    def beam(name,a,b,width,mat,group='Interior furniture',depth=None):
        a,b = Vector(a),Vector(b)
        ob = box(name,(a+b)/2,(width,depth or width,(b-a).length),mat,group)
        ob.rotation_euler = (b-a).to_track_quat('Z','Y').to_euler()
        return ob

    ceramic = material('White porcelain',(.94,.94,.91),.20)
    dark = material('Appliance black',(.028,.033,.038),.25)
    build_family_furniture(material=material,box=box,mesh=mesh,beam=beam,
                           pt=pt,root=root,SCALE=scale,fz=floor_z,
                           thick=wall_thickness,ceramic=ceramic,dark=dark)
    build_pool_bedroom_furniture(material=material,box=box,mesh=mesh,
                                 beam=beam,pt=pt,root=root,SCALE=scale,
                                 fz=floor_z,dark=dark,ceramic=ceramic)
    print('Family-room and Bedroom 3 furniture rebuilt; house geometry unchanged.')


if __name__ == '__main__':
    main()
