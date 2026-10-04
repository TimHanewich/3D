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


def build_bedroom_2_furniture(*, material, box, mesh, beam, pt, root,
                              SCALE, fz, ceramic):
    """Pink-and-white bedroom opposite the shared bath; photo estimates."""
    group = 'Interior furniture'
    white = material('Bedroom 2 ivory enamel',(.89,.88,.81),.42)
    inset = material('Bedroom 2 recessed ivory panels',(.78,.79,.73),.52)
    pink = material('Bedroom 2 dusty pink',(.72,.43,.49),.85,.001)
    cloth = material('Bedroom 2 ivory floral cotton',(.89,.84,.78),.96,.001)
    rose = material('Bedroom 2 rose print',(.67,.37,.43),.96)
    leaf = material('Bedroom 2 print sage',(.48,.57,.42),.96)
    cork = material('Bedroom 2 corkboard',(.39,.25,.12),.95,.002)
    pages = material('Bedroom 2 book pages',(.76,.73,.62),.95)
    rng = random.Random(46902633)

    def soft(label,p,size,mat=white,angle=0,r=.008):
        ob = box('Bedroom 2 photo '+label,p,size,mat,group,angle)
        mod = ob.modifiers.new('Gentle furniture edges','BEVEL')
        mod.width = r
        mod.segments = 4
        return ob

    # Local head is +Y, pointing east; foot faces the west window.
    bed = Vector(pt((281,618),fz))
    angle = -math.pi/2
    def q(x,y,z):
        return bed+Vector((y,-x,z))
    def piece(label,x,y,z,size,mat=white,r=.008):
        return soft(label,q(x,y,z),size,mat,angle,r)
    piece('bed platform',0,0,.32,(1.40,2.08,.14))
    for x in (-.68,.68):
        piece('bed side rail',x,0,.38,(.055,2.08,.20))
        for y in (-1.03,1.03):
            top = 1.34 if y > 0 else .72
            piece('bed post',x,y,top/2,(.055,.055,top))
            piece('post collar',x,y,top-.03,(.09,.09,.045))
            piece('post finial',x,y,top+.035,(.065,.065,.085),r=.025)
    # Arched paneled headboard built as an extruded curved outline.
    def curved_end(label,y,low,shoulder,rise):
        profile = [(-.66,low),(.66,low)]
        profile += [(.66*math.cos(math.pi*i/32),
                     shoulder+rise*math.sin(math.pi*i/32)) for i in range(33)]
        n = len(profile)
        verts = [tuple(q(x,y+d,z)) for d in (-.028,.028) for x,z in profile]
        faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh('Bedroom 2 photo '+label,verts,faces,inset,group)
        for i in range(32):
            t0,t1 = math.pi*i/32,math.pi*(i+1)/32
            beam('Bedroom 2 photo curved crest',
                 q(.66*math.cos(t0),y,shoulder+rise*math.sin(t0)),
                 q(.66*math.cos(t1),y,shoulder+rise*math.sin(t1)),.045,white,group)
    curved_end('arched headboard',1.03,.32,1.20,.23)
    curved_end('low curved footboard',-1.03,.29,.58,.15)
    piece('mattress',0,0,.52,(1.33,2.00,.24),cloth,r=.065)
    # Pleated pink dust ruffle, stopping just above the carpet.
    for side in (-1,1):
        for i in range(38):
            piece('pink skirt pleat',side*.69,-1.0+(i+.5)*2/38,.27,
                  (.025,2/38+.004,.42),pink,r=.004)
    for i in range(25):
        piece('foot skirt pleat',-.68+(i+.5)*1.36/25,-1.015,.27,
              (1.36/25+.004,.025,.42),pink,r=.004)
    # Tessellated duvet with rounded side drape and gentle fabric ripples.
    verts,faces = [],[]
    nx,ny = 44,58
    def duvet(x,y):
        drop = max(max(0,abs(x)-.64),max(0,-y-.98))
        return q(x,y,.665-drop*1.20+.009*math.sin(x*17+y*9))
    for j in range(ny+1):
        for i in range(nx+1):
            verts.append(tuple(duvet(-.85+1.70*i/nx,-1.14+1.94*j/ny)))
    for j in range(ny):
        for i in range(nx):
            a = j*(nx+1)+i
            faces.append((a,a+1,a+nx+2,a+nx+1))
    ob = mesh('Bedroom 2 photo draped floral duvet',verts,faces,cloth,group)
    for face in ob.data.polygons:
        face.use_smooth = True
    mod = ob.modifiers.new('Cotton quilt thickness','SOLIDIFY')
    mod.thickness = .006
    # Small rose clusters follow the duvet surface, in a single print mesh.
    vs,fs,ids = [],[],[]
    for j in range(16):
        for i in range(11):
            x = -.78+i*.15+rng.uniform(-.025,.025)
            y = -1.08+j*.115+rng.uniform(-.02,.02)
            for k in range(6):
                t = k*2*math.pi/6
                cx,cy = x+.013*math.cos(t),y+.013*math.sin(t)
                start = len(vs)
                for a in range(8):
                    u = a*2*math.pi/8
                    p = duvet(cx+.010*math.cos(u),cy+.012*math.sin(u))
                    p.z += .005
                    vs.append(tuple(p))
                fs.append(tuple(range(start,start+8)))
                ids.append(0)
            for side in (-1,1):
                start = len(vs)
                for dx,dy in ((0,0),(.018,.008),(.030,0),(.018,-.008)):
                    p = duvet(x+side*(.018+dx),y+.018+dy)
                    p.z += .005
                    vs.append(tuple(p))
                fs.append(tuple(range(start,start+4)))
                ids.append(1)
    ob = mesh('Bedroom 2 photo scattered rose and leaf print',vs,fs,None,group)
    for mat in (rose,leaf):
        ob.data.materials.append(mat)
    for face,index in zip(ob.data.polygons,ids):
        face.material_index = index
    for x in (-.34,.34):
        piece('pink pillow',x,.68,.74,(.59,.44,.15),pink,r=.065)
        piece('ivory ruffled pillow',x,.47,.78,(.51,.37,.16),cloth,r=.065)
        for side in (-1,1):
            piece('pillow ruffle',x+side*.26,.47,.79,(.035,.38,.08),cloth,r=.015)
    # Small plush teddy sitting amongst the pillows.
    piece('teddy body',0,.50,.94,(.19,.15,.25),cloth,r=.065)
    piece('teddy head',0,.51,1.11,(.18,.15,.17),cloth,r=.065)
    for side in (-1,1):
        piece('teddy ear',side*.082,.51,1.18,(.065,.045,.065),cloth,r=.02)
        piece('teddy paw',side*.11,.43,.88,(.08,.12,.09),cloth,r=.03)

    # Desk/hutch on the south wall, east of the existing wardrobe opening.
    desk = Vector(pt((337,710),fz))
    def dq(x,y,z):
        return desk+Vector((x,y,z))
    soft('desk top',dq(0,0,.76),(.88,.52,.045))
    for x in (-.40,.40):
        soft('desk side',dq(x,0,.39),(.04,.46,.72))
    soft('desk pencil drawer',dq(0,.235,.68),(.76,.035,.11))
    soft('desk drawer knob',dq(0,.267,.68),(.025,.03,.025),pink,r=.01)
    # Hutch faces north (+world Y); open center with cork backing.
    soft('hutch corkboard',dq(0,-.19,1.25),(.48,.025,.76),cork)
    for x in (-.42,-.27,.27,.42):
        soft('hutch upright',dq(x,-.10,1.25),(.025,.26,.95))
    for x in (-.345,.345):
        for z in (.84,1.11,1.40):
            soft('hutch cubby shelf',dq(x,-.10,z),(.15,.26,.02))
    soft('hutch cornice',dq(0,-.10,1.74),(.94,.31,.05))
    # Desk chair tucked in, with a pink padded seat.
    chair = desk+Vector((0,.46,0))
    soft('desk chair seat',chair+Vector((0,0,.44)),(.38,.38,.065),pink,r=.025)
    for x in (-.15,.15):
        for y in (-.15,.15):
            beam('Bedroom 2 photo chair leg',chair+Vector((x,y,0)),
                 chair+Vector((x,y,.42)),.027,white,group)
        beam('Bedroom 2 photo chair back post',chair+Vector((x,.16,.40)),
             chair+Vector((x,.16,.86)),.027,white,group)
    soft('chair back panel',chair+Vector((0,.16,.74)),(.32,.035,.22))
    # Decorative letter M made from four straight strokes on the hutch.
    letter = dq(-.25,-.08,1.77)
    for a,b in [((-.07,0),(-.07,.23)),((-.07,.23),(0,.08)),
                ((0,.08),(.07,.23)),((.07,.23),(.07,0))]:
        beam('Bedroom 2 photo decorative M',letter+Vector((a[0],0,a[1])),
             letter+Vector((b[0],0,b[1])),.023,white,group)

    # White armoire west of the closet, clear of the west window at y=633.
    cabinet = Vector(pt((187,694),fz))
    def aq(x,y,z):
        return cabinet+Vector((-y,x,z))
    soft('armoire body',aq(0,0,1.00),(.85,.53,1.86),white,math.pi/2)
    for x in (-.37,.37):
        for y in (-.20,.20):
            soft('armoire foot',aq(x,y,.065),(.06,.06,.13))
    for x in (-.205,.205):
        soft('armoire door',aq(x,-.28,1.03),(.397,.035,1.77),white,math.pi/2)
        soft('armoire inset panel',aq(x,-.304,1.03),(.31,.012,1.57),inset,math.pi/2)
        soft('armoire knob',aq(x*.18,-.325,1.0),(.025,.03,.025),pink,r=.01)
    for i in range(32):
        t0,t1 = math.pi*i/32,math.pi*(i+1)/32
        beam('Bedroom 2 photo armoire arched crown',
             aq(.46*math.cos(t0),0,1.95+.19*math.sin(t0)),
             aq(.46*math.cos(t1),0,1.95+.19*math.sin(t1)),.055,white,group)

    # Little dollhouse-shaped bookcase near the north end of the west window.
    doll = Vector(pt((180,582),fz))
    def hq(x,y,z):
        return doll+Vector((-y,x,z))
    for x in (-.32,0,.32):
        soft('dollhouse upright',hq(x,0,.45),(.025,.26,.88),white,math.pi/2)
    for z in (.04,.34,.64,.91):
        soft('dollhouse shelf',hq(0,0,z),(.66,.27,.025),white,math.pi/2)
    soft('dollhouse back',hq(0,.13,.45),(.66,.02,.90),inset,math.pi/2)
    for side in (-1,1):
        beam('Bedroom 2 photo dollhouse pink roof',hq(side*.38,0,.92),
             hq(0,0,1.18),.045,pink,group,depth=.31)
    for i in range(6):
        soft('dollhouse book pages',hq(-.25+i*.045,-.025,.77),(.035,.16,.20),pages,math.pi/2,r=.001)
        soft('dollhouse book spine',hq(-.25+i*.045,-.112,.77),(.038,.012,.21),
             pink if i%2 else leaf,math.pi/2,r=.001)
    # Small pink display shelf on the east wall, away from the entry opening.
    shelf = Vector(pt((362,680),1.52))
    soft('pink wall display shelf',shelf,(.18,.49,.03),pink)
    for y in (-.18,.18):
        beam('Bedroom 2 photo wall shelf bracket',shelf+Vector((.07,y,-.12)),
             shelf+Vector((-.07,y,-.015)),.025,white,group)

    fan = Vector(pt((260,637),0))
    soft('fan canopy',fan+Vector((0,0,3.135)),(.16,.16,.07),white,r=.035)
    beam('Bedroom 2 photo fan downrod',fan+Vector((0,0,2.89)),
         fan+Vector((0,0,3.12)),.033,white,group)
    soft('fan motor',fan+Vector((0,0,2.87)),(.26,.26,.12),white,r=.06)
    for i in range(5):
        t = i*2*math.pi/5
        soft('fan blade',fan+Vector((.37*math.cos(t),.37*math.sin(t),2.89)),
             (.54,.14,.022),white,t,r=.025)
    for i in range(3):
        t = i*2*math.pi/3
        soft('fan frosted shade',fan+Vector((.10*math.cos(t),.10*math.sin(t),2.74)),
             (.12,.12,.14),ceramic,r=.045)
    assert 618-.72/SCALE > 548  # Bed clear of north entrance.
    assert 337-.47/SCALE > 300  # Desk beyond the closet footprint.
    assert 710+.27/SCALE < 730  # Desk clear of south wall.
    root['bedroom_2_furniture_reference'] = (
        'User mint-bedroom photo: curved white bed, pink skirt and floral '
        'duvet, ruffled pillows and teddy, ivory desk/hutch, M ornament, '
        'arched armoire, pink-roof dollhouse bookcase and white ceiling fan; '
        'sizes/placement estimated; walls, closet, window and carpet unchanged'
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
    build_bedroom_2_furniture(material=material,box=box,mesh=mesh,
                              beam=beam,pt=pt,root=root,SCALE=scale,
                              fz=floor_z,ceramic=ceramic)
    print('Family-room and both bedroom furnishings rebuilt; house geometry unchanged.')


if __name__ == '__main__':
    main()
