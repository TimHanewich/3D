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
    # East wall interior face: x=367 minus half its .115 m thickness.
    # Headboard back is 1.03 + .028 m from the bed center.
    bed_plan_x = 367-(.115/2+1.03+.028)/SCALE
    bed = Vector(pt((bed_plan_x,618),fz))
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

    # Little dollhouse-shaped bookcase near the north end of the west window.
    doll = Vector(pt((180,582),fz))
    def hq(x,y,z):
        return doll+Vector((-y,x,z))
    for x in (-.32,0,.32):
        soft('dollhouse upright',hq(x,0,.45),(.025,.26,.88),white,math.pi/2)
    for z in (.04,.34,.64,.91):
        soft('dollhouse shelf',hq(0,0,z),(.66,.27,.025),white,math.pi/2)
    soft('dollhouse back',hq(0,.13,.45),(.66,.02,.90),inset,math.pi/2)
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
        'flat-top armoire, open small bookcase and white ceiling fan; '
        'sizes/placement estimated; walls, closet, window and carpet unchanged'
    )


def build_master_furniture(*, material, box, mesh, beam, pt, root,
                           SCALE, fz, dark, ceramic):
    """Master suite furnishings from the two user photos; estimated sizes."""
    group = 'Interior furniture'
    ivory = material('Master ivory enamel',(.85,.82,.69),.46)
    panel = material('Master inset enamel',(.77,.74,.61),.52)
    cotton = material('Master white quilt cotton',(.91,.89,.82),.96,.001)
    stitch = material('Master quilt stitching',(.78,.77,.69),.96)
    green = material('Master gingham green',(.30,.43,.13),.93)
    pale = material('Master gingham light green',(.60,.68,.42),.93)
    shade = material('Master warm linen shade',(.96,.87,.65),.91)
    iron = material('Master green metal rack',(.10,.22,.16),.4)
    brass = material('Master antique brass',(.43,.33,.13),.29)
    brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .7
    blue = material('Master blue exercise mat',(.025,.12,.36),.9)
    flower = [material('Master flower print '+str(i),c,.95) for i,c in enumerate([
        (.64,.22,.32),(.32,.46,.15),(.16,.36,.52),(.75,.65,.23)])]

    def soft(label,p,size,mat=ivory,angle=0,r=.008):
        ob = box('Master photo '+label,p,size,mat,group,angle)
        mod = ob.modifiers.new('Soft furniture edges','BEVEL')
        mod.width = r
        mod.segments = 4
        return ob

    def turned(label,p,profile,mat=ivory,segments=32):
        base = Vector(p)
        vs,fs = [],[]
        for z,r in profile:
            for i in range(segments):
                t = i*2*math.pi/segments
                vs.append(tuple(base+Vector((r*math.cos(t),r*math.sin(t),z))))
        for row in range(len(profile)-1):
            for i in range(segments):
                a,b = row*segments+i,row*segments+(i+1)%segments
                fs.append((a,b,b+segments,a+segments))
        fs += [tuple(reversed(range(segments))),
               tuple(range((len(profile)-1)*segments,len(profile)*segments))]
        ob = mesh('Master photo '+label,vs,fs,mat,group)
        for face in ob.data.polygons:
            if len(face.vertices) == 4:
                face.use_smooth = True
        return ob

    # Head points east; place the back surface exactly on the exterior wall.
    head_depth = 1.07
    bed_x = 1257-(.22/2+head_depth+.035)/SCALE
    bed = Vector(pt((bed_x,612),fz))
    angle = -math.pi/2
    def q(x,y,z):
        return bed+Vector((y,-x,z))
    def piece(label,x,y,z,size,mat=ivory,r=.008):
        return soft(label,q(x,y,z),size,mat,angle,r)
    piece('king bed base',0,0,.30,(2.02,2.14,.30))
    piece('king mattress',0,0,.53,(1.93,2.04,.25),cotton,r=.07)
    for x in (-1.00,1.00):
        piece('headboard post',x,head_depth,.73,(.065,.065,1.46))
        piece('headboard finial',x,head_depth,1.48,(.085,.065,.075),r=.025)
    # Solid arched panel, not a freestanding arc hovering over the furniture.
    profile = [(-1.0,.28),(1.0,.28)]
    profile += [(math.cos(math.pi*i/48),1.24+.36*math.sin(math.pi*i/48))
                for i in range(49)]
    n = len(profile)
    vs = [tuple(q(x,head_depth+d,z)) for d in (-.035,.035) for x,z in profile]
    fs = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh('Master photo solid curved headboard',vs,fs,panel,group)
    for inset,zoff in ((0,0),(.045,-.075)):
        for i in range(48):
            a,b = math.pi*i/48,math.pi*(i+1)/48
            beam('Master photo headboard curved molding',
                 q((1-inset)*math.cos(a),head_depth-.042,1.24+zoff+.36*math.sin(a)),
                 q((1-inset)*math.cos(b),head_depth-.042,1.24+zoff+.36*math.sin(b)),
                 .027,ivory,group)
    # White skirt with subtle breaks and a quilt draping down three sides.
    for side in (-1,1):
        for i in range(32):
            piece('white skirt fold',side*1.01,-1.03+(i+.5)*2.06/32,.25,
                  (.024,2.06/32+.003,.40),cotton,r=.004)
    for i in range(32):
        piece('foot skirt fold',-1.0+(i+.5)*2/32,-1.045,.25,
              (2/32+.003,.025,.40),cotton,r=.004)
    def surface(x,y):
        drop = max(max(0,abs(x)-.96),max(0,-y-1.01))
        return q(x,y,.675-drop*1.12+.008*math.sin(x*13+y*11))
    nx,ny = 56,52
    vs,fs = [],[]
    for j in range(ny+1):
        for i in range(nx+1):
            vs.append(tuple(surface(-1.25+2.5*i/nx,-1.30+2.13*j/ny)))
    for j in range(ny):
        for i in range(nx):
            a = j*(nx+1)+i
            fs.append((a,a+1,a+nx+2,a+nx+1))
    quilt = mesh('Master photo draped ivory quilt',vs,fs,cotton,group)
    for face in quilt.data.polygons:
        face.use_smooth = True
    mod = quilt.modifiers.new('Quilt thickness','SOLIDIFY')
    mod.thickness = .007
    # Fine scalloped stitched circles, batched into one surface mesh.
    vs,fs = [],[]
    for row in range(13):
        for col in range(15):
            cx,cy = -1.15+col*.16,-1.18+row*.16
            for i in range(24):
                a,b = i*2*math.pi/24,(i+1)*2*math.pi/24
                start = len(vs)
                for t,r in ((a,.069),(b,.069),(b,.072),(a,.072)):
                    p = surface(cx+r*math.cos(t),cy+r*math.sin(t))
                    p.z += .005
                    vs.append(tuple(p))
                fs.append(tuple(range(start,start+4)))
    mesh('Master photo quilt scalloped stitching',vs,fs,stitch,group)
    for x in (-.49,.49):
        piece('large white pillow',x,.68,.78,(.86,.47,.20),cotton,r=.08)
        piece('white pillow sham',x,.46,.80,(.80,.43,.18),cotton,r=.075)
    # Checked upholstery helper: a single flat grid on each cushion top/front.
    def checks(label,origin,u,v,w,h,pitch=.065):
        origin,u,v = Vector(origin),Vector(u),Vector(v)
        vs,fs,ids = [],[],[]
        nx,ny = math.ceil(w/pitch),math.ceil(h/pitch)
        for j in range(ny):
            for i in range(nx):
                start = len(vs)
                vs.extend(tuple(origin+u*x+v*y) for x,y in
                          ((-w/2+i*w/nx,-h/2+j*h/ny),
                           (-w/2+(i+1)*w/nx,-h/2+j*h/ny),
                           (-w/2+(i+1)*w/nx,-h/2+(j+1)*h/ny),
                           (-w/2+i*w/nx,-h/2+(j+1)*h/ny)))
                fs.append(tuple(range(start,start+4)))
                ids.append(0 if i%2 and j%2 else (1 if (i+j)%2 else 2))
        ob = mesh('Master photo '+label,vs,fs,None,group)
        for mat in (green,pale,cotton):
            ob.data.materials.append(mat)
        for face,index in zip(ob.data.polygons,ids):
            face.material_index = index
    piece('gingham accent pillow',-.24,.28,.85,(.42,.18,.36),pale,r=.06)
    checks('accent pillow checks',q(-.24,.183,.85),(0,-1,0),(0,0,1),.34,.28)
    piece('ivory accent pillow',.27,.28,.85,(.43,.18,.34),cotton,r=.06)

    # Matching slender one-drawer bedside tables with sculpted lamps.
    for side in (-1,1):
        x = side*1.36
        piece('nightstand top',x,.78,.70,(.55,.45,.045))
        piece('nightstand drawer box',x,.78,.59,(.50,.40,.19))
        piece('nightstand drawer inset',x,.567,.59,(.43,.025,.13),panel)
        piece('nightstand knob',x,.541,.59,(.025,.028,.025),ivory,r=.012)
        for dx in (-.21,.21):
            for y in (.62,.94):
                turned('nightstand turned leg',q(x+dx,y,0),
                        [(0,.019),(.06,.028),(.40,.019),(.49,.032),(.55,.026)])
        lamp = q(x,.78,.723)
        turned('lamp turned base',lamp,[(0,.10),(.04,.10),(.07,.065),
                (.12,.052),(.21,.08),(.28,.052),(.40,.025)])
        turned('tapered lamp shade',lamp,[(.36,.22),(.72,.13),
                (.72,.124),(.363,.214)],shade,48)
        turned('lamp shade binding',lamp,[(.357,.222),(.369,.222)],cotton,48)

    # Two separate gingham footstools with curved cabriole-like legs.
    for x in (-.51,.51):
        piece('footstool frame',x,-1.48,.38,(.62,.46,.09))
        piece('footstool gingham cushion',x,-1.48,.46,(.64,.48,.12),pale,r=.06)
        checks('footstool checked top',q(x,-1.48,.522),(0,-1,0),(1,0,0),.55,.39)
        for dx in (-.24,.24):
            for dy in (-.16,.16):
                points = [q(x+dx*1.13,-1.48+dy*1.15,.025),
                          q(x+dx*1.25,-1.48+dy*1.25,.08),
                          q(x+dx*.86,-1.48+dy*.86,.22),
                          q(x+dx,-1.48+dy,.37)]
                for a,b in zip(points,points[1:]):
                    beam('Master photo footstool curved leg',a,b,.045,ivory,group)

    # Low dresser against the west partition, south of the French doors.
    dresser = Vector(pt((992,682),fz))
    def dq(x,y,z):
        return dresser+Vector((-y,x,z))
    soft('dresser body',dq(0,0,.48),(1.18,.53,.87),ivory,math.pi/2)
    soft('dresser top',dq(0,0,.94),(1.24,.58,.045),ivory,math.pi/2)
    for row in range(3):
        z = .25+row*.245
        for side in (-1,1):
            soft('dresser drawer',dq(side*.285,-.282,z),(.55,.035,.22),panel,math.pi/2)
            soft('dresser knob',dq(side*.285,-.311,z),(.025,.03,.025),ivory,r=.012)

    # Flat-topped paneled armoire at the south-east corner, beside bath route.
    cabinet = Vector(pt((1217,720),fz))
    def aq(x,y,z):
        return cabinet+Vector((x,y,z))
    soft('armoire body',aq(0,0,1.00),(1.0,.55,1.91))
    soft('armoire crown',aq(0,0,1.99),(1.10,.62,.075))
    for x in (-.245,.245):
        soft('armoire door',aq(x,.293,1.24),(.475,.035,1.30))
        soft('armoire inset panel',aq(x,.317,1.24),(.36,.012,1.14),panel)
        soft('armoire door knob',aq(x*.22,.341,1.18),(.025,.03,.025),ivory,r=.012)
        soft('armoire lower drawer',aq(x,.293,.40),(.475,.035,.26),panel)
        soft('armoire drawer knob',aq(x,.324,.40),(.025,.03,.025),ivory,r=.012)

    # Open metal TV/utility rack, set against west wall below the angled door.
    rack = Vector(pt((991,579),fz))
    def rq(x,y,z):
        return rack+Vector((-y,x,z))
    for x in (-.43,.43):
        for y in (-.17,.17):
            beam('Master photo TV rack upright',rq(x,y,0),rq(x,y,1.82),.018,iron,group)
    for z in (.12,.49,.92,1.37):
        soft('TV rack shelf',rq(0,0,z),(.89,.40,.023),brass,math.pi/2)
    for x in (-.43,.43):
        for z in (.25,.65,1.05):
            beam('Master photo rack diagonal scroll',rq(x,.17,z),rq(x,-.17,z+.21),.012,iron,group)
    soft('TV housing',rq(0,0,1.62),(.92,.075,.54),dark,math.pi/2)
    screen = material('Master TV screen',(.009,.019,.025),.18)
    soft('TV screen',rq(0,-.043,1.62),(.87,.008,.49),screen,math.pi/2,r=.003)
    soft('TV stand foot',rq(0,0,1.405),(.34,.24,.035),dark,math.pi/2)
    soft('rack media receiver',rq(0,0,.96),(.32,.23,.07),dark,math.pi/2)
    turned('rolled blue mat',rq(0,0,.56),[(0,.10),(.30,.10)],blue)

    # Window-corner upholstered chair, facing into the room.
    chair = Vector(pt((1197,477),fz))
    soft('sitting chair seat',chair+Vector((0,0,.46)),(.69,.68,.15),cotton,r=.075)
    soft('sitting chair back',chair+Vector((0,.27,.77)),(.69,.16,.62),cotton,r=.07)
    for x in (-.31,.31):
        soft('sitting chair rolled arm',chair+Vector((x,0,.65)),(.15,.65,.18),cotton,r=.065)
        for y in (-.25,.25):
            beam('Master photo sitting chair leg',chair+Vector((x,y,0)),
                 chair+Vector((x,y,.40)),.04,ivory,group)
    soft('chair gingham pillow',chair+Vector((0,.15,.78)),(.43,.13,.37),pale,r=.045)
    checks('chair pillow checks',chair+Vector((0,.078,.78)),(1,0,0),(0,0,1),.35,.29)

    # Six small botanical prints mounted on the wall above the headboard.
    wall_x = 1257-.22/(2*SCALE)
    for row in range(2):
        for col in range(3):
            x = (col-1)*.39
            z = 1.95+row*.42
            center = Vector(pt((wall_x,612+x/SCALE),fz+z))
            soft('botanical picture frame',center+Vector((-.015,0,0)),(.03,.29,.34))
            soft('botanical picture paper',center+Vector((-.033,0,0)),(.006,.255,.305),cotton,r=.002)
            beam('Master photo botanical stem',center+Vector((-.038,0,-.11)),
                 center+Vector((-.038,0,.06)),.005,green,group)
            for i in range(5):
                t = i*2*math.pi/5
                soft('botanical flower petal',center+Vector((-.04,.031*math.cos(t),.065+.031*math.sin(t))),
                     (.004,.035,.04),flower[(col+row)%len(flower)],r=.014)

    fan = Vector(pt((1137,610),0))
    turned('ceiling fan canopy',fan,[(3.08,.075),(3.17,.075)])
    beam('Master photo fan downrod',fan+Vector((0,0,2.88)),fan+Vector((0,0,3.12)),.033,ivory,group)
    turned('ceiling fan motor',fan,[(2.79,.10),(2.82,.14),(2.91,.14),(2.94,.08)])
    for i in range(5):
        t = i*2*math.pi/5
        soft('ceiling fan blade',fan+Vector((.38*math.cos(t),.38*math.sin(t),2.87)),
             (.56,.14,.022),ivory,t,r=.02)
    turned('ceiling fan light',fan,[(2.65,.065),(2.69,.09),(2.78,.06)],ceramic)
    # Leave all doors, window openings, flooring and architecture unchanged.
    assert 612+1.64/SCALE < 704  # Bedside table clear of bathroom approach.
    assert 1217-.55/SCALE > 1085  # Armoire east of the bath entrance.
    assert 720+.31/SCALE < 740  # Armoire stays inside bedroom.
    root['master_furniture_reference'] = (
        'Two user master-suite photos: curved ivory king bed, white quilt/skirt, '
        'green gingham pillows and twin footstools, bedside tables and lamps, '
        'dresser, paneled flat-top armoire, metal TV rack, sitting chair, '
        'six botanical prints and white fan; placement and dimensions estimated'
    )


def build_living_furniture(*, material, box, mesh, beam, pt, root,
                          SCALE, fz, dark, ceramic):
    """Entry living room photo; preserve house-owned media built-in."""
    group = 'Interior furniture'
    linen = material('Living sectional ivory linen',(.85,.82,.73),.96,.001)
    cream = material('Living carved cream furniture',(.83,.75,.59),.48)
    navy = material('Living navy textile',(.035,.10,.19),.95)
    blue = material('Living turquoise pillows',(.025,.36,.52),.95)
    pale = material('Living pale blue checks',(.42,.51,.57),.96)
    wicker = material('Living wicker honey',(.40,.23,.08),.87,.001)
    gold = material('Living lamp antique brass',(.44,.32,.10),.28)
    gold.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .75
    glass = material('Living table clear glass',(.83,.94,.91),.08)
    shader = glass.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Transmission Weight'].default_value = 1.0
    shader.inputs['IOR'].default_value = 1.45
    shade = material('Living warm lampshade',(.96,.90,.76),.9)

    def soft(label,p,size,mat=cream,angle=0,r=.008):
        ob = box('Living photo '+label,p,size,mat,group,angle)
        mod = ob.modifiers.new('Soft furniture edges','BEVEL')
        mod.width = r
        mod.segments = 5 if r > .03 else 3
        return ob

    def turned(label,p,profile,mat=cream,segments=40):
        p = Vector(p)
        vs,fs = [],[]
        for z,r in profile:
            for i in range(segments):
                t = i*2*math.pi/segments
                vs.append(tuple(p+Vector((r*math.cos(t),r*math.sin(t),z))))
        for row in range(len(profile)-1):
            for i in range(segments):
                a,b = row*segments+i,row*segments+(i+1)%segments
                fs.append((a,b,b+segments,a+segments))
        fs += [tuple(reversed(range(segments))),
               tuple(range((len(profile)-1)*segments,len(profile)*segments))]
        ob = mesh('Living photo '+label,vs,fs,mat,group)
        for face in ob.data.polygons:
            if len(face.vertices) == 4:
                face.use_smooth = True
        return ob

    # Float the sofa away from the east partition to create a keyboard bay.
    # Move its tables equally west to preserve the seating arrangement.
    # Local +X is south, +Y east; chaise is at the entry/south end.
    seating_shift = .95  # Meters west; approximately 1.06 m behind sofa.
    sofa_plan_x = 938-seating_shift/SCALE
    base = Vector(pt((sofa_plan_x,650),fz))
    angle = -math.pi/2
    def q(x,y,z):
        return base+Vector((y,-x,z))
    def piece(label,x,y,z,size,mat=linen,r=.065):
        return soft(label,q(x,y,z),size,mat,angle,r)
    piece('sectional base',0,0,.25,(2.40,.94,.38))
    piece('sectional upholstered back',0,.36,.70,(2.40,.23,.72))
    for x in (-1.08,1.08):
        piece('sectional rolled arm',x,0,.62,(.24,.96,.28),r=.11)
    for i in range(3):
        x = -.72+i*.72
        piece('sectional seat cushion',x,-.08,.49,(.70,.70,.19))
        ob = piece('loose back cushion',x,.23,.80,(.73,.23,.55))
        ob.rotation_euler = (Matrix.Rotation(angle,4,'Z') @
                             Matrix.Rotation(-.10,4,'X')).to_euler()
        piece('sectional front skirt',x,-.466,.20,(.72,.027,.32),r=.008)
    # Chaise joins the sofa seat without an intersecting second backrest.
    piece('chaise extension base',.74,-.82,.25,(.89,.78,.38))
    piece('chaise long cushion',.74,-.69,.49,(.89,1.15,.19),r=.08)
    piece('chaise foot skirt',.74,-1.216,.20,(.88,.025,.32),r=.008)
    for x in (.30,1.18):
        piece('chaise side skirt',x,-.85,.20,(.025,.73,.32),r=.008)

    def checks(label,origin,u,v,w,h):
        origin,u,v = Vector(origin),Vector(u),Vector(v)
        vs,fs,ids = [],[],[]
        nx,ny = math.ceil(w/.045),math.ceil(h/.045)
        for j in range(ny):
            for i in range(nx):
                start = len(vs)
                for x,y in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                    vs.append(tuple(origin+u*(-w/2+x*w/nx)+v*(-h/2+y*h/ny)))
                fs.append(tuple(range(start,start+4)))
                ids.append(0 if i%2 and j%2 else (1 if (i+j)%2 else 2))
        ob = mesh('Living photo '+label,vs,fs,None,group)
        for mat in (navy,pale,linen):
            ob.data.materials.append(mat)
        for face,index in zip(ob.data.polygons,ids):
            face.material_index = index
    for x in (-.82,-.13,.83):
        piece('blue gingham pillow',x,.02,.79,(.39,.18,.40),pale,r=.06)
        checks('pillow checks',q(x,-.078,.79),(0,-1,0),(0,0,1),.31,.32)
    for x in (-.62,.10):
        piece('turquoise accent pillow',x,.02,.80,(.35,.19,.36),blue,r=.065)
    # Navy botanical pillow with small ivory leaves on its visible face.
    piece('navy botanical pillow',.38,.02,.80,(.35,.18,.36),navy,r=.06)
    for i in range(18):
        x = .25+(i%3)*.11
        z = .67+(i//3)*.05
        piece('pillow botanical leaf',x,-.077,z,(.048,.004,.019),linen,r=.006)
    for x in (-1.08,1.08):
        checks('checked arm cover',q(x,0,.765),(0,-1,0),(1,0,0),.20,.77)

    def table(label,p,w,d,h):
        center = Vector(pt(p,fz))
        def tq(x,y,z):
            return center+Vector((x,y,z))
        for x in (-w/2+.075,w/2-.075):
            for y in (-d/2+.075,d/2-.075):
                points = [tq(x*1.06,y*1.06,.025),tq(x*1.18,y*1.18,.08),
                          tq(x*.90,y*.90,h*.48),tq(x,y,h-.09)]
                for a,b in zip(points,points[1:]):
                    beam('Living photo '+label+' curved carved leg',a,b,.055,cream,group)
                soft(label+' knee carving',tq(x,y,h-.13),(.10,.10,.15),cream,r=.035)
        for y in (-d/2+.035,d/2-.035):
            soft(label+' carved apron',tq(0,y,h-.08),(w,.045,.12))
        for x in (-w/2+.035,w/2-.035):
            soft(label+' end apron',tq(x,0,h-.08),(.045,d,.12))
        # Open frame under a genuinely transparent glass top.
        for y in (-d/2+.028,d/2-.028):
            soft(label+' top frame',tq(0,y,h-.012),(w,.055,.035))
        for x in (-w/2+.028,w/2-.028):
            soft(label+' top frame',tq(x,0,h-.012),(.055,d,.035))
        soft(label+' glass top',tq(0,0,h+.014),(w+.025,d+.025,.025),glass,r=.005)
        return center

    coffee = table('coffee table',(841-seating_shift/SCALE,620),.78,1.00,.45)
    end = table('lamp end table',(929-seating_shift/SCALE,736),.70,.70,.62)
    # Basket beneath the lamp table, with batched woven-strip detail.
    basket = end+Vector((0,0,.20))
    soft('wicker basket body',basket,(.48,.48,.34),wicker,r=.025)
    soft('wicker basket lid',basket+Vector((0,0,.185)),(.50,.50,.035),wicker)
    vs,fs = [],[]
    for axis in (0,1):
        for side in (-1,1):
            for i in range(22):
                u = -.23+i*.022
                for row in range(8):
                    z = -.14+row*.038
                    start = len(vs)
                    for du,dz in ((0,0),(.015,0),(.015,.026),(0,.026)):
                        offset = (u+du,side*.243,z+dz) if axis == 0 else (side*.243,u+du,z+dz)
                        vs.append(tuple(basket+Vector(offset)))
                    fs.append(tuple(range(start,start+4)))
    mesh('Living photo basket woven strips',vs,fs,cream,group)

    lamp = end+Vector((0,0,.65))
    turned('lamp brass foot',lamp,[(0,.115),(.03,.115),(.06,.085)],gold)
    turned('blue white porcelain lamp',lamp,[(.06,.08),(.10,.11),(.18,.13),
            (.34,.12),(.42,.07),(.46,.045)],ceramic)
    # Blue ceramic motifs distributed around the curved porcelain body.
    for row in range(6):
        z = .14+row*.045
        radius = .125 if row < 4 else .105
        for i in range(18):
            t = i*2*math.pi/18+row*.12
            soft('lamp blue ceramic motif',lamp+Vector((radius*math.cos(t),radius*math.sin(t),z)),
                 (.025,.012,.035),navy,t+math.pi/2,r=.009)
    turned('lamp neck',lamp,[(.46,.045),(.53,.023)],gold)
    turned('flared ivory shade',lamp,[(.48,.31),(.54,.285),(.68,.225),(.83,.185),
            (.92,.18),(.92,.173),(.83,.178),(.68,.218),(.54,.278),(.48,.303)],shade,64)
    for i in range(8):
        t = i*2*math.pi/8
        beam('Living photo lampshade seam',lamp+Vector((.307*math.cos(t),.307*math.sin(t),.485)),
             lamp+Vector((.18*math.cos(t),.18*math.sin(t),.92)),.003,linen,group)

    # Three ivory candlesticks and a small decorative tray on coffee table.
    for dx,dy,h in ((-.20,-.28,.31),(.19,.22,.23),(-.05,.07,.17)):
        b = coffee+Vector((dx,dy,.48))
        turned('coffee candlestick',b,[(0,.055),(.03,.055),(.06,.03),
                (h-.05,.018),(h,.04)],cream)
        turned('coffee pillar candle',b,[(h,.026),(h+.105,.026)],ceramic)
    soft('coffee tray',coffee+Vector((.10,-.10,.49)),(.23,.28,.025),cream)

    # Keyboard against the east wall, centered in the bay behind the sofa.
    # Keys face west toward the bench; back edge leaves 2 cm wall clearance.
    wall_face_x = 972-.115/(2*SCALE)
    piano_plan_x = wall_face_x-(.19+.02)/SCALE
    piano = Vector(pt((piano_plan_x,650),fz))
    soft('keyboard body',piano+Vector((0,0,.79)),(.38,1.05,.075),dark)
    for i in range(30):
        soft('keyboard ivory key',piano+Vector((-.07,-.49+i*.033,.833)),
             (.18,.030,.018),ceramic,r=.001)
        if i%7 not in (2,6):
            soft('keyboard black key',piano+Vector((-.018,-.474+i*.033,.85)),
                 (.10,.014,.025),dark,r=.001)
    for side in (-1,1):
        beam('Living photo keyboard X stand',piano+Vector((-.16,side*.39,.04)),
             piano+Vector((.16,-side*.39,.75)),.026,dark,group)
    soft('keyboard music rest',piano+Vector((.13,0,.99)),(.035,.53,.29),dark,r=.004)
    # Padded bench faces east toward the keys, entirely behind the sofa.
    bench = piano+Vector((-.58,0,0))
    soft('keyboard bench padded seat',bench+Vector((0,0,.48)),
         (.33,.65,.075),dark,r=.025)
    soft('keyboard bench frame',bench+Vector((0,0,.425)),
         (.29,.60,.04),dark)
    for x in (-.12,.12):
        for y in (-.25,.25):
            beam('Living photo keyboard bench leg',bench+Vector((x,y,0)),
                 bench+Vector((x,y,.42)),.028,dark,group)
    # Existing house.py built-in and French door framing are deliberately
    # not duplicated; photo ceiling/curtains are outside this furniture pass.
    sofa_back_x = base.x+.48
    assert bench.x-.165 > sofa_back_x+.05
    assert bench.x+.165 < piano.x-.19
    assert sofa_plan_x+.48/SCALE < wall_face_x
    assert 736+.365/SCALE < 788  # End table clear of entry/gallery threshold.
    assert 841-(seating_shift+.41)/SCALE > 680+.60/SCALE
    root['living_keyboard_bay_gap_m'] = (wall_face_x-sofa_plan_x)*SCALE-.48
    root['living_furniture_reference'] = (
        'User entry-living-room photo: cream sectional with south chaise, '
        'turquoise/navy/gingham pillows, carved glass-top coffee and end '
        'tables, woven basket, blue-white porcelain lamp, candles and keyboard; '
        'estimated dimensions; house built-in, doors and architecture unchanged'
    )


def build_dining_furniture(*, material, box, mesh, beam, pt, root,
                          SCALE, fz, ceramic):
    """Entry-left dining room; furniture and decorative photo estimates."""
    group = 'Interior furniture'
    wood = material('Dining polished walnut',(.22,.10,.038),.28,.001)
    panel = material('Dining walnut raised panels',(.30,.15,.055),.38)
    ivory = material('Dining ivory textile',(.87,.84,.73),.95)
    yellow = material('Dining yellow checks',(.78,.65,.28),.95)
    pale = material('Dining pale yellow checks',(.87,.79,.52),.95)
    blue = material('Dining floral navy',(.025,.12,.24),.94)
    leaf = material('Dining floral blue',(.16,.34,.43),.94)
    brass = material('Dining chandelier brass',(.49,.35,.12),.24)
    brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .8
    shade = material('Dining chandelier ivory shades',(.96,.89,.70),.88)
    glass = material('Dining cabinet clear glass',(.92,.96,.94),.08)
    glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value = 1
    mirror = material('Dining silver mirror',(.83,.86,.85),.025)
    mirror.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = 1

    def soft(label,p,size,mat=wood,angle=0,r=.006):
        ob = box('Dining photo '+label,p,size,mat,group,angle)
        mod = ob.modifiers.new('Furniture edge softness','BEVEL')
        mod.width = r
        mod.segments = 3
        return ob

    def oval(label,center,rx,ry,z0,z1,mat):
        center = Vector(center)
        n = 64
        vs = [tuple(center+Vector((rx*math.cos(i*2*math.pi/n),
                                   ry*math.sin(i*2*math.pi/n),z)))
              for z in (z0,z1) for i in range(n)]
        fs = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh('Dining photo '+label,vs,fs,mat,group)

    center = Vector(pt((619,893),fz))
    def q(x,y,z):
        return center+Vector((x,y,z))
    # Oval tabletop, long axis toward the front arched window.
    oval('oval walnut tabletop',center,.53,.98,.755,.80,wood)
    oval('table apron',center,.48,.91,.64,.755,panel)
    for x in (-.35,.35):
        for y in (-.68,.68):
            points = [q(x*1.13,y*1.10,.02),q(x*1.20,y*1.05,.10),
                      q(x*.86,y*.95,.37),q(x,y,.70)]
            for a,b in zip(points,points[1:]):
                beam('Dining photo table cabriole leg',a,b,.065,wood,group)
            soft('table carved knee',q(x,y,.64),(.11,.11,.17),panel,r=.025)

    def chair(x,y,angle,arms=False):
        base = q(x,y,0)
        def cq(u,v,z):
            return base+Vector((u*math.cos(angle)-v*math.sin(angle),
                                u*math.sin(angle)+v*math.cos(angle),z))
        def part(label,u,v,z,size,mat=wood,r=.006):
            return soft('chair '+label,cq(u,v,z),size,mat,angle,r)
        part('seat frame',0,0,.43,(.48,.47,.09))
        part('padded seat',0,0,.49,(.45,.43,.09),ivory,r=.03)
        # Yellow-and-white gingham cushion top, batched per chair.
        vs,fs,ids = [],[],[]
        for j in range(7):
            for i in range(8):
                start = len(vs)
                vs.extend(tuple(cq(-.21+a*.42/8,-.20+b*.40/7,.538))
                          for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)))
                fs.append(tuple(range(start,start+4)))
                ids.append(0 if i%2 and j%2 else (1 if (i+j)%2 else 2))
        ob = mesh('Dining photo chair checked upholstery',vs,fs,None,group)
        for mat in (yellow,pale,ivory):
            ob.data.materials.append(mat)
        for face,index in zip(ob.data.polygons,ids):
            face.material_index = index
        for u in (-.19,.19):
            for v in (-.18,.18):
                beam('Dining photo chair tapered leg',cq(u*1.12,v*1.10,0),
                     cq(u,v,.44),.037,wood,group)
            # Open shaped back frame, not a solid rectangular back.
            path = [(u,.18,.43),(u*1.18,.22,.78),(u*1.15,.23,1.09),
                    (u*.75,.23,1.17),(0,.23,1.18)]
            for a,b in zip(path,path[1:]):
                beam('Dining photo chair curved back rail',cq(*a),cq(*b),.035,wood,group)
        # Vase-shaped central splat extruded in the chair's local frame.
        profile = [(-.04,.50),(-.075,.65),(-.042,.80),(-.067,.98),
                   (-.045,1.13),(.045,1.13),(.067,.98),(.042,.80),
                   (.075,.65),(.04,.50)]
        n = len(profile)
        vs = [tuple(cq(u,v,z)) for v in (.205,.235) for u,z in profile]
        fs = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh('Dining photo chair carved vase splat',vs,fs,panel,group)
        if arms:
            for u in (-.25,.25):
                beam('Dining photo captain chair arm',cq(u,-.15,.69),cq(u,.22,.75),.038,wood,group)
                beam('Dining photo captain arm support',cq(u,-.12,.47),cq(u,-.12,.69),.026,wood,group)
    for x,angle in ((-.80,math.pi/2),(.80,-math.pi/2)):
        for y in (-.42,.42):
            chair(x,y,angle)
    chair(0,1.22,0)
    chair(0,-1.22,math.pi,True)

    # Blue-bordered rug and narrow floral runner share batched floral motifs.
    rug = q(0,0,.007)
    soft('rug navy border',rug,(2.65,3.08,.010),blue,r=.004)
    soft('rug ivory field',rug+Vector((0,0,.006)),(2.48,2.91,.005),ivory,r=.002)
    soft('floral table runner',q(0,0,.806),(.36,1.95,.009),ivory,r=.002)
    def floral_field(label,w,d,z,columns,rows):
        vs,fs,ids = [],[],[]
        def polygon(points,index):
            start = len(vs)
            vs.extend(tuple(q(x,y,z)) for x,y in points)
            fs.append(tuple(range(start,start+len(points))))
            ids.append(index)
        for row in range(rows):
            for col in range(columns):
                x = -w/2+(col+.5)*w/columns
                y = -d/2+(row+.5)*d/rows
                radius = min(w/columns,d/rows)*.19
                for k in range(7):
                    t = k*2*math.pi/7
                    cx,cy = x+radius*.6*math.cos(t),y+radius*.6*math.sin(t)
                    polygon([(cx+radius*.65*math.cos(a*2*math.pi/12),
                              cy+radius*.45*math.sin(a*2*math.pi/12))
                             for a in range(12)],0)
                for side in (-1,1):
                    polygon([(x,y),(x+side*radius*2,y+radius*.5),
                             (x+side*radius*2.6,y),(x+side*radius*1.8,y-radius*.5)],1)
        ob = mesh('Dining photo '+label,vs,fs,None,group)
        for mat in (blue,leaf):
            ob.data.materials.append(mat)
        for face,index in zip(ob.data.polygons,ids):
            face.material_index = index
    floral_field('rug blue botanical clusters',2.40,2.83,.020,5,7)
    floral_field('runner blue botanical print',.33,1.88,.813,2,12)

    # China cabinet on the opposite/east side near the window end.
    # Rotate the entire local assembly so its doors face west into the room.
    cabinet = Vector(pt((689,947),fz))
    def cq(u,v,z):
        return cabinet+Vector((v,-u,z))
    angle = -math.pi/2
    for z,w,d,h in ((.08,.86,.47,.12),(.82,.90,.49,.055),
                    (2.08,.91,.50,.06),(2.15,.98,.55,.07)):
        soft('china cabinet molding',cq(0,0,z),(w,d,h),wood,angle)
    soft('china lower cabinet',cq(0,0,.43),(.82,.43,.68),wood,angle)
    for u in (-.20,.20):
        soft('china lower paneled door',cq(u,-.23,.43),(.38,.03,.59),panel,angle)
        soft('china cabinet knob',cq(u*.25,-.255,.48),(.025,.03,.025),brass,r=.01)
    soft('china cabinet upper backing',cq(0,.20,1.46),(.82,.025,1.18),panel,angle)
    for u in (-.40,.40):
        soft('china upper side',cq(u,0,1.46),(.035,.43,1.18),wood,angle)
    for z in (.88,1.23,1.62,2.02):
        soft('china display shelf',cq(0,0,z),(.79,.42,.022),panel,angle)
    soft('china glass door',cq(0,-.215,1.46),(.73,.010,1.15),glass,angle)
    for u in (-.38,.38):
        beam('Dining photo china door stile',cq(u,-.24,.88),cq(u,-.24,2.04),.035,wood,group)
    for z in (.88,2.04):
        beam('Dining photo china door rail',cq(-.38,-.24,z),cq(.38,-.24,z),.035,wood,group)
    for u in (-.22,0,.22):
        for z in (.91,1.26,1.65):
            oval('display porcelain bowl',cq(u,0,0),.065,.065,z,z+.035,ceramic)

    # Photo-inspired framed mirror on the west wall, clear of cabinet.
    mirror_center = Vector(pt((524+.115/(2*SCALE)+1,857),1.75))
    soft('ivory mirror frame',mirror_center,(.035,1.30,.72),ivory)
    soft('mirror reflective inset',mirror_center+Vector((.022,0,0)),(.008,1.20,.62),mirror,r=.002)

    # Five-arm brass chandelier over the table; shades, no scene lights.
    lamp = q(0,0,0)
    beam('Dining photo chandelier chain',lamp+Vector((0,0,2.38)),
         lamp+Vector((0,0,3.10-fz)),.013,brass,group)
    oval('chandelier canopy',lamp,.07,.07,3.10-fz,3.17-fz,brass)
    oval('chandelier central body',lamp,.07,.07,2.12,2.38,brass)
    for i in range(5):
        t = i*2*math.pi/5
        direction = Vector((math.cos(t),math.sin(t),0))
        path = [lamp+Vector((0,0,2.21)),lamp+direction*.20+Vector((0,0,2.06)),
                lamp+direction*.38+Vector((0,0,2.12)),lamp+direction*.40+Vector((0,0,2.29))]
        for a,b in zip(path,path[1:]):
            beam('Dining photo chandelier curved arm',a,b,.018,brass,group)
        base = lamp+direction*.40
        oval('chandelier candle cup',base,.05,.05,2.27,2.29,brass)
        oval('chandelier ivory candle',base,.023,.023,2.29,2.43,ceramic)
        # Hollow tapered lampshade.
        n = 32
        vs,fs = [],[]
        for z,r in ((2.37,.095),(2.58,.061),(2.58,.056),(2.37,.090)):
            vs.extend(tuple(base+Vector((r*math.cos(j*2*math.pi/n),
                                         r*math.sin(j*2*math.pi/n),z))) for j in range(n))
        for row in range(3):
            for j in range(n):
                a,b = row*n+j,row*n+(j+1)%n
                fs.append((a,b,b+n,a+n))
        mesh('Dining photo chandelier tapered shade',vs,fs,shade,group)
    assert 619-1.34/SCALE > 524+.115/(2*SCALE)
    assert 893+1.54/SCALE < 990
    assert 893-1.54/SCALE > 788
    root['dining_furniture_reference'] = (
        'User dining photo: oval walnut table, six vase-splat chairs with '
        'yellow gingham seats, china cabinet, blue botanical rug/runner, '
        'framed mirror and five-arm brass chandelier; estimated dimensions; '
        'architecture, openings and other rooms unchanged'
    )


def build_pool_patio_furniture(*, material, box, mesh, beam, pt, root,
                              SCALE):
    """Outdoor dining table and six sling chairs on the covered lanai."""
    group = 'Outdoor furniture'
    white = material('Pool patio white enamel',(.88,.90,.85),.36)
    sling = material('Pool patio slate blue sling',(.22,.32,.39),.94,.001)
    glass = material('Pool patio textured glass',(.76,.86,.84),.17,.0005)
    glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value = .85
    glass.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value = 1.45
    # Living French doors are at plan y=540. North is positive world Y.
    # Keep the complete set on the existing lanai (y=410..540), rather
    # than creating or guessing additional pool/deck geometry.
    center = Vector(pt((850,467),.025))
    def q(x,y,z):
        return center+Vector((x,y,z))
    def soft(label,p,size,mat=white,r=.008):
        ob = box('Pool patio '+label,p,size,mat,group)
        mod = ob.modifiers.new('Rounded outdoor edges','BEVEL')
        mod.width = r
        mod.segments = 3
        return ob
    def tube(label,points,radius=.018):
        # Round-section aluminum tubing, one continuous mesh per rail.
        points = [Vector(p) for p in points]
        vs,fs = [],[]
        segments = 12
        for i,p in enumerate(points):
            tangent = (points[min(i+1,len(points)-1)]-
                       points[max(0,i-1)]).normalized()
            axis = tangent.cross(Vector((0,0,1)))
            if axis.length < .01:
                axis = tangent.cross(Vector((0,1,0)))
            axis.normalize()
            other = tangent.cross(axis).normalized()
            for j in range(segments):
                t = j*2*math.pi/segments
                vs.append(tuple(p+radius*(axis*math.cos(t)+other*math.sin(t))))
        for i in range(len(points)-1):
            for j in range(segments):
                a,b = i*segments+j,i*segments+(j+1)%segments
                fs.append((a,b,b+segments,a+segments))
        fs += [tuple(reversed(range(segments))),
               tuple(range((len(points)-1)*segments,len(points)*segments))]
        ob = mesh('Pool patio '+label,vs,fs,white,group)
        for face in ob.data.polygons:
            if len(face.vertices) == 4:
                face.use_smooth = True
        return ob
    # Oval glass dining table, long axis parallel to the French-door wall.
    rx,ry = .94,.45
    n = 64
    vs = [tuple(q(rx*math.cos(i*2*math.pi/n),ry*math.sin(i*2*math.pi/n),z))
          for z in (.728,.746) for i in range(n)]
    fs = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh('Pool patio oval glass tabletop',vs,fs,glass,group)
    tube('oval tabletop rim',[q(rx*math.cos(i*2*math.pi/n),
                                 ry*math.sin(i*2*math.pi/n),.735)
                             for i in range(n+1)],.025)
    for x in (-.66,.66):
        for y in (-.30,.30):
            tube('table splayed leg',[q(x*1.10,y*1.12,.02),q(x,y,.70)],.023)
    tube('table lower cross brace',[q(-.66,0,.25),q(.66,0,.25)],.018)
    for x in (-.66,.66):
        tube('table end brace',[q(x,-.30,.25),q(x,.30,.25)],.018)

    def chair(x,y,angle,index):
        base = q(x,y,0)
        def cq(u,v,z):
            return base+Vector((u*math.cos(angle)-v*math.sin(angle),
                                u*math.sin(angle)+v*math.cos(angle),z))
        # Local front is -Y. White tubular armchair with blue sling panels.
        for u in (-.255,.255):
            tube('chair %d side frame' % index,[cq(u,-.30,.025),
                 cq(u,-.22,.44),cq(u,.20,.43),cq(u,.34,.97)],.019)
            tube('chair %d rear leg' % index,[cq(u,.31,.025),cq(u,.20,.43)],.019)
            tube('chair %d curved arm' % index,[cq(u,-.23,.43),
                 cq(u,-.29,.59),cq(u,-.22,.64),cq(u,.22,.64),cq(u,.25,.71)],.020)
        tube('chair %d seat front rail' % index,[cq(-.255,-.22,.44),cq(.255,-.22,.44)])
        tube('chair %d back top rail' % index,[cq(-.255,.34,.97),cq(.255,.34,.97)])
        # Slight seat sag and bowed back, tessellated for textile depth.
        for label,rows in [('seat',[(-.22,.445),(-.10,.425),(.08,.425),(.20,.44)]),
                           ('back',[(.20,.45),(.23,.61),(.28,.80),(.34,.965)])]:
            vs,fs = [],[]
            for v,z in rows:
                for i in range(13):
                    u = -.225+i*.45/12
                    sag = .012*(1-(u/.225)**2)
                    vs.append(tuple(cq(u,v+sag if label == 'back' else v,
                                       z-sag if label == 'seat' else z)))
            for j in range(len(rows)-1):
                for i in range(12):
                    a = j*13+i
                    fs.append((a,a+1,a+14,a+13))
            ob = mesh('Pool patio chair %d blue sling %s' % (index,label),vs,fs,sling,group)
            mod = ob.modifiers.new('Sling fabric thickness','SOLIDIFY')
            mod.thickness = .004
            for face in ob.data.polygons:
                face.use_smooth = True
    for i,(x,y,angle) in enumerate([
            (-.46,.74,0),(.46,.74,0),
            (-.46,-.74,math.pi),(.46,-.74,math.pi),
            (-1.22,0,math.pi/2),(1.22,0,-math.pi/2)],1):
        chair(x,y,angle,i)
    # Keep all chair backs inside the lanai; door-side clearance is .31 m.
    assert (540-467)*SCALE-(.74+.34) > .30
    assert (467-410)*SCALE > .74+.34
    root['pool_patio_furniture_reference'] = (
        'User pool photo red box: outdoor oval glass table and six '
        'white aluminum/slate-blue sling armchairs; centered outside living '
        'French doors on existing lanai at plan (850,467), deck z=.025; '
        'dimensions and placement estimated; no pool or enclosure generated'
    )


def build_den_furniture(*, material, box, mesh, beam, pt, root,
                       SCALE, fz, dark, ceramic):
    """Study immediately right of entry; furnishings from the office photo."""
    import bpy
    den_before = set(root.all_objects)
    group = 'Interior furniture'
    oak = material('Den pale oak',(.55,.38,.19),.46,.001)
    ivory = material('Den cream console',(.84,.82,.71),.52)
    leather = material('Den black chair leather',(.026,.031,.029),.48,.001)
    steel = material('Den satin metal',(.36,.40,.40),.27)
    steel.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .75
    screen = material('Den dark monitor screen',(.009,.025,.030),.17)
    rugmat = material('Den sand rug',(.52,.47,.34),.97,.001)
    border = material('Den rug border',(.39,.35,.25),.97)
    wicker = material('Den printer basket',(.35,.19,.08),.91,.001)
    blue = material('Den chair blue cushion',(.22,.38,.40),.96)
    shade = material('Den ivory lamp shade',(.96,.89,.71),.9)

    def soft(label,p,size,mat=oak,angle=0,r=.008):
        ob = box('Den photo '+label,p,size,mat,group,angle)
        mod = ob.modifiers.new('Soft office furniture edges','BEVEL')
        mod.width = r
        mod.segments = 4
        return ob

    def round_part(label,p,rx,ry,h,mat,angle=0):
        p = Vector(p)
        n = 40
        vs = [tuple(p+Vector((rx*math.cos(t)*math.cos(angle)-ry*math.sin(t)*math.sin(angle),
                               rx*math.cos(t)*math.sin(angle)+ry*math.sin(t)*math.cos(angle),z)))
              for z in (-h/2,h/2) for t in [i*2*math.pi/n for i in range(n)]]
        fs = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        ob = mesh('Den photo '+label,vs,fs,mat,group)
        for face in ob.data.polygons:
            if len(face.vertices) == 4:
                face.use_smooth = True
        return ob

    # Main desk on east wall, north of the study/bath connecting doorway.
    desk = Vector(pt((1006,896),fz))
    angle = math.pi/2
    def dq(u,v,z):
        return desk+Vector((-v,u,z))
    soft('oak main desktop',dq(0,0,.77),(1.40,.76,.065),oak,angle)
    soft('main desk modesty panel',dq(0,.30,.40),(1.32,.035,.67),oak,angle)
    for u in (-.49,.49):
        soft('desk drawer pedestal',dq(u,0,.38),(.36,.66,.70),oak,angle)
        for row in range(3):
            z = .17+row*.21
            soft('desk drawer face',dq(u,-.345,z),(.32,.03,.18),oak,angle)
            beam('Den photo desk drawer pull',dq(u-.055,-.374,z),
                 dq(u+.055,-.374,z),.014,steel,group)

    # Black padded executive chair faces east toward the main desk.
    chair = Vector(pt((960,896),fz))
    ca = -math.pi/2
    def cq(u,v,z):
        return chair+Vector((v,-u,z))
    soft('executive chair padded seat',cq(0,0,.49),(.54,.53,.12),leather,ca,r=.06)
    soft('executive chair back shell',cq(0,.235,.83),(.54,.13,.69),leather,ca,r=.075)
    for z,h in ((.71,.27),(.98,.25)):
        soft('chair back padded section',cq(0,.158,z),(.45,.07,h),leather,ca,r=.045)
    for u in (-.32,.32):
        beam('Den photo chair arm support',cq(u,.15,.48),cq(u,.15,.69),.035,steel,group)
        soft('chair black arm pad',cq(u,0,.71),(.08,.43,.065),leather,ca,r=.025)
    beam('Den photo chair gas lift',cq(0,0,.12),cq(0,0,.43),.055,steel,group)
    for i in range(5):
        t = i*2*math.pi/5
        end = cq(.33*math.cos(t),.33*math.sin(t),.09)
        beam('Den photo rolling chair spoke',cq(0,0,.16),end,.035,steel,group)
        round_part('chair caster',end-Vector((0,0,.045)),.04,.04,.06,dark)

    # Cream bowed computer console along the west wall, south of entry.
    # Shift north (left when facing this wall) clear of bath y=954..998.
    console = Vector(pt((853,909),fz))
    a = math.pi/2
    def wq(u,v,z):
        return console+Vector((-v,u,z))
    round_part('bowed cream console top',wq(0,0,.76),.70,.28,.045,ivory,a)
    for u in (-.59,.59):
        for v in (-.17,.17):
            beam('Den photo cream console tapered leg',wq(u,v,0),wq(u,v,.72),.035,ivory,group)
    soft('cream console apron',wq(0,-.18,.65),(1.25,.035,.16),ivory,a)

    def monitor(label,p,angle,width=.55):
        p = Vector(p)
        def mq(u,v,z):
            return p+Vector((u*math.cos(angle)-v*math.sin(angle),
                              u*math.sin(angle)+v*math.cos(angle),z))
        soft(label+' foot',mq(0,0,.015),(.25,.19,.03),dark,angle)
        soft(label+' stem',mq(0,.025,.12),(.055,.05,.20),dark,angle)
        soft(label+' housing',mq(0,.025,.31),(width,.065,.35),dark,angle,r=.012)
        soft(label+' screen',mq(0,-.011,.31),(width-.035,.006,.31),screen,angle,r=.003)
    monitor('main console monitor',wq(.14,0,.79),a)
    soft('console keyboard',wq(.14,-.14,.805),(.49,.15,.025),dark,a)
    for i in range(12):
        soft('keyboard key strip',wq(-.08+i*.038,-.14,.822),(.025,.12,.006),steel,a,r=.001)
    for u in (-.22,.49):
        soft('computer speaker',wq(u,.025,.90),(.065,.075,.22),dark,a)
    soft('desktop tower',wq(.52,0,.23),(.19,.37,.46),dark,a)
    soft('tower front inset',wq(.52,-.19,.25),(.15,.008,.38),leather,a)

    def printer(label,p,angle):
        p = Vector(p)
        def pq(u,v,z):
            return p+Vector((u*math.cos(angle)-v*math.sin(angle),
                              u*math.sin(angle)+v*math.cos(angle),z))
        soft(label+' body',pq(0,0,.105),(.38,.30,.21),dark,angle,r=.025)
        soft(label+' scanner lid',pq(0,.015,.221),(.35,.27,.025),leather,angle)
        soft(label+' output tray',pq(0,-.205,.025),(.30,.19,.025),dark,angle)
        soft(label+' paper sheet',pq(0,-.18,.045),(.21,.18,.003),ceramic,angle,r=.001)
    printer('console inkjet',wq(-.49,0,.79),a)

    # Second compact workstation between the console and entrance.
    workstation = Vector(pt((855,850),fz))
    def sq(u,v,z):
        return workstation+Vector((-v,u,z))
    soft('second workstation oak top',sq(0,0,.74),(.80,.47,.035),oak,a)
    soft('second workstation lower shelf',sq(0,0,.18),(.72,.40,.02),steel,a)
    for u in (-.35,.35):
        for v in (-.18,.18):
            beam('Den photo workstation metal leg',sq(u,v,0),sq(u,v,.72),.024,steel,group)
    monitor('second workstation monitor',sq(0,0,.765),a,.49)
    soft('second keyboard',sq(0,-.15,.785),(.43,.13,.022),dark,a)
    soft('printer wicker basket',sq(.03,-.05,.12),(.39,.35,.24),wicker,a)
    printer('second laser printer',sq(.03,-.05,.25),a)

    # Low filing cabinets flank the front window at plan x=923,y=1020.
    for x in (866,986):
        cabinet = Vector(pt((x,1001),fz))
        soft('oak filing cabinet',cabinet+Vector((0,0,.40)),(.72,.45,.79))
        soft('file cabinet top',cabinet+Vector((0,0,.82)),(.76,.49,.045))
        for z in (.23,.59):
            soft('file drawer face',cabinet+Vector((0,.242,z)),(.65,.028,.31))
            for side in (-1,1):
                soft('file drawer handle mount',cabinet+Vector((side*.10,.267,z)),(.022,.026,.035),steel)
            beam('Den photo file drawer pull',cabinet+Vector((-.10,.285,z)),
                 cabinet+Vector((.10,.285,z)),.015,steel,group)
        # Small decorative globe, modeled as latitude rings and a base.
        globe = cabinet+Vector((0,0,1.03))
        round_part('globe stand foot',cabinet+Vector((0,0,.865)),.07,.07,.025,oak)
        beam('Den photo globe stem',cabinet+Vector((0,0,.88)),globe,.019,steel,group)
        for row in range(13):
            t = -math.pi/2+(row+.5)*math.pi/13
            radius = .115*math.cos(t)
            round_part('decorative globe latitude',globe+Vector((0,0,.115*math.sin(t))),
                       radius,radius,.023,blue if x == 866 else oak)

    # Wooden spindle chair centered below the window, facing into the office.
    visitor = Vector(pt((923,1000),fz))
    soft('visitor wood seat',visitor+Vector((0,0,.43)),(.46,.43,.06),oak)
    soft('visitor blue seat cushion',visitor+Vector((0,0,.485)),(.43,.39,.065),blue,r=.025)
    for x in (-.18,.18):
        for y in (-.16,.16):
            beam('Den photo visitor chair leg',visitor+Vector((x,y,0)),
                 visitor+Vector((x,y,.41)),.03,oak,group)
    for i in range(7):
        x = -.20+i*.40/6
        beam('Den photo visitor back spindle',visitor+Vector((x,-.18,.44)),
             visitor+Vector((x,-.21,.96)),.016,oak,group)
    beam('Den photo visitor chair crest',visitor+Vector((-.25,-.21,.97)),
         visitor+Vector((.25,-.21,.97)),.04,oak,group)

    soft('sand rug border',pt((945,940),fz+.008),(2.45,2.25,.012),border)
    soft('sand rug center',pt((945,940),fz+.016),(2.24,2.04,.004),rugmat,r=.003)
    lamp = dq(.39,.05,.81)
    round_part('desk lamp foot',lamp,.09,.09,.025,ivory)
    beam('Den photo desk lamp stem',lamp+Vector((0,0,.02)),lamp+Vector((0,0,.40)),.029,ivory,group)
    round_part('desk lamp collar',lamp+Vector((0,0,.38)),.055,.055,.04,ivory)
    # Hollow tapered lampshade.
    vs,fs = [],[]
    n = 40
    for z,r in ((.37,.22),(.66,.13),(.66,.124),(.37,.214)):
        vs.extend(tuple(lamp+Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),z)))
                  for i in range(n))
    for row in range(3):
        for i in range(n):
            a,b = row*n+i,row*n+(i+1)%n
            fs.append((a,b,b+n,a+n))
    mesh('Den photo tapered desk lamp shade',vs,fs,shade,group)

    fan = Vector(pt((945,917),0))
    round_part('ceiling canopy',fan+Vector((0,0,3.13)),.075,.075,.08,ivory)
    beam('Den photo fan downrod',fan+Vector((0,0,2.89)),fan+Vector((0,0,3.10)),.03,ivory,group)
    round_part('fan motor',fan+Vector((0,0,2.85)),.13,.13,.12,ivory)
    for i in range(5):
        t = i*2*math.pi/5
        soft('fan blade',fan+Vector((.36*math.cos(t),.36*math.sin(t),2.88)),
             (.52,.14,.023),ivory,t,r=.02)
    round_part('fan frosted light',fan+Vector((0,0,2.73)),.08,.08,.12,ceramic)
    assert 896+.72/SCALE < 954  # Desk stops before bath doorway.
    assert 1006+.38/SCALE < 1032-.115/(2*SCALE)
    assert 909+.70/SCALE < 954-3  # Console stops before bathroom casing.
    assert 850+.40/SCALE < 909-.70/SCALE  # Stations do not overlap.
    assert 850-.40/SCALE > 827  # Workstation clear of closet front.
    # Swap east/west furniture across the study centerline (x=836..1032).
    # Reflect complete assemblies, including equipment and lamp, without
    # moving any house geometry or reversing the north/south arrangement.
    import bmesh
    bpy.context.view_layer.update()
    mirror_x = pt(((836+1032)/2,0))[0]
    reflection = (Matrix.Translation((mirror_x,0,0)) @
                  Matrix.Diagonal((-1,1,1,1)) @
                  Matrix.Translation((-mirror_x,0,0)))
    for ob in set(root.all_objects)-den_before:
        if ob.type != 'MESH':
            continue
        local_transform = ob.matrix_world.inverted() @ reflection @ ob.matrix_world
        ob.data.transform(local_transform)
        # Reflection reverses winding; recalculate baked mesh normals.
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    root['den_layout'] = 'East/west furnishings mirrored across plan x=934'
    root['den_furniture_reference'] = (
        'User den photo: pale oak desk, black rolling executive chair, bowed '
        'cream computer console, secondary workstation, monitors/printers/tower, '
        'two filing cabinets and globes, spindle chair, sand rug, lamp and fan; '
        'sizes and placement estimated; wallpaper and architecture unchanged'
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
    build_master_furniture(material=material,box=box,mesh=mesh,
                           beam=beam,pt=pt,root=root,SCALE=scale,
                           fz=floor_z,dark=dark,ceramic=ceramic)
    build_living_furniture(material=material,box=box,mesh=mesh,
                          beam=beam,pt=pt,root=root,SCALE=scale,
                          fz=floor_z,dark=dark,ceramic=ceramic)
    build_dining_furniture(material=material,box=box,mesh=mesh,
                          beam=beam,pt=pt,root=root,SCALE=scale,
                          fz=floor_z,ceramic=ceramic)
    build_pool_patio_furniture(material=material,box=box,mesh=mesh,
                              beam=beam,pt=pt,root=root,SCALE=scale)
    build_den_furniture(material=material,box=box,mesh=mesh,
                        beam=beam,pt=pt,root=root,SCALE=scale,
                        fz=floor_z,dark=dark,ceramic=ceramic)
    print('Interior furnishings, den and pool patio set rebuilt; house geometry unchanged.')


if __name__ == '__main__':
    main()
