"""Tunnistaa kaupan tuotenimestä, mikä sivuston malli on kyseessä. Jos on epävarmaa, palauttaa None."""
import re
from collections import defaultdict

# ---------- Gripit ----------
GPOIS=re.compile(r'hansk|glove|handschuh|schuh|raingrip|opti.?grip|stormgrip|microgrip|lämpö|thermal grip|green gripper|ball pick|lisäpaino|weight|grip ?kit|13 ?kit|kit -|teippi|tape|neste|vaihtosarja|wipes|pesuri|training|trainer|koulutus|harjoittelu|junior|\bjr\b|\bkids|grip cap|ballaufnehmer|pallonnost|5-blade|travel cover|tees|crew|distance|putterit|neion|lahjakortti|open.?box|sippu|dfx ten|oikeakätiselle\)|limited|\ble\b|halloween|muertos|mardi|zombie|pencil|lämpö|solvent|nitrile',re.I)
MARV=re.compile(r'marvel|deadpool|wolverine|hulk|thor\b|iron ?man|spider|superhero',re.I)
def grippi(k,n,vihje):
    t=' '.join(n.split()).lower().replace('é','e'); v=vihje.lower()
    if GPOIS.search(t) and not (re.search('pp58 (grip cap|black)|ping pp58',t)): return None
    if re.search(r'hanskat|lippik|mallet putterit|tarvikkeet omni',v) and 'grip' not in v: return None
    t=re.sub(r'["”″’]','"',t); h=lambda r:re.search(r,t)
    brand=None
    # --- SuperStroke
    if MARV.search(t): return ('pg','SU','Zenergy Tour 2.0 Marvel')
    if h(r'revl|cross ?comfort'):
        if h('cross ?comfort'): return ('gr','SU','Cross Comfort')
        if h('360 4x'):return('gr','SU','REVL Player 360 4X')
        if h('element 4x'):return('gr','SU','REVL Element 4X')
        m=h('comfort|element|player'); return ('gr','SU','REVL '+m[0].capitalize()) if m else None
    if h(r'crossline 2\.?0'): return ('gr','SU','Crossline 2.0 Cord' if h('cord') else 'Crossline 2.0')
    if h('deep.?etched'):
        if 'lamkin' in t: return ('pg','LK','Deep Etched')
        return ('pg','SU','Deep Etched Cord' if h('cord') else 'Deep Etched')
    if h(r'traxion|legacy|slim|fatso|ss2r|belly lite|cc (flatso|pistol)|superstroke (3\.0|flatso 2\.0|flatso 3\.0 black|claw putter)'): 
        if k not in 'JK' or h('traxion|legacy|slim|fatso'): return None
    if k=='F' and t=='traxion 1.0': return ('pg','SU','Traxion 1.0')
    ss=h(r'^tlt|zenergy|zynergy|super ?stroke') or 'superstroke' in v or 'super stroke' in v
    if ss:
        if h('tlt'): return ('pg','SU','Zenergy TLT')
        if h(r'17'): return ('pg','SU','Zenergy Flatso 17"' if h('flatso') else 'Zenergy 17" 1.0P' if h(r'1\.?0 ?p|1[. -]?op') else 'Zenergy Tour 17"' if h('tour') else None) if h(r'flatso|1\.?0 ?p|1[. -]?op|tour') else None
        if h('pistol lock'): return ('pg','SU','Zenergy Pistol Lock')
        if h('wrist'): return ('pg','SU','Zenergy Wrist Lock')
        if h(r'\bpt\b|0pt|\bopt\b'): return ('pg','SU','Zenergy PT')
        if h(r'\bxl\b'): return ('pg','SU','Zenergy XL')
        if h('2[- ]?pc|2-piece'): return ('pg','SU','Zenergy Tour 2PC')
        if h('claw'): return ('pg','SU','Zenergy Claw')
        if h('flatso'): return ('pg','SU','Zenergy Flatso')
        if h('pistol'): return ('pg','SU','Zenergy Pistol')
        if h('tour') or k=='H': return ('pg','SU','Zenergy Tour')
        return None
    # --- Golf Pride
    gp=h('golf ?pride') or 'golf pride' in v
    if h('reverse'): return ('pg','GP','Reverse Taper')
    if h('zero.?taper'): return ('pg','GP','Zero Taper')
    if h('pro only'): return ('pg','GP','Pro Only Cord' if h('cord') else 'Pro Only')
    if h('honorary starter'): return ('pg','GP','Honorary Starter Pistol') if k=='A' else ('gr','GP','Honorary Starter')
    p4=h(r'plus ?-?4|\+ ?4')
    if h(r'\bmcc\b|multi ?-?compound|monikomponent'):
        if h('teams'): return ('gr','GP','MCC Teams')
        mx='align max' in t; al='align' in t
        return ('gr','GP','MCC'+(' Plus4' if p4 else '')+(' Align Max' if mx else ' Align' if al else ''))
    if h(r'cp3'): return ('gr','GP','CP3 Plus4')
    if h(r'\bcp plus ?4'): return ('gr','GP','CP Plus4')
    if h(r'cp2'): return ('gr','GP','CP2 Wrap') if h('wrap') else ('gr','GP','CP2 Pro') if h('pro') else ('gr','GP','CP2')
    if k=='D' and h('^cp pro'): return ('gr','GP','CP Pro')
    if k=='D' and h('^cp harmaa'): return ('gr','GP','CP')
    if h('snsr'): return ('pg','GP','Tour SNSR Straight')
    if h('pxg z5'): return ('gr','LK','PXG Z5')
    if h(r'\bcpx'): return ('gr','GP','CPx')
    if h('tour.?velvet'):
        s='Plus4' if p4 else 'Align' if 'align' in t else 'Cord' if h('cord') else '360' if '360' in t else ''
        return ('gr','GP',('Tour Velvet '+s).strip())
    if h('tour.?wrap|wrap 2g'): return ('gr','GP','Tour Wrap 2G')
    if h(r'z-?[ ]?grip|zcord'): return ('gr','GP','Z-Grip Cord Align' if 'align' in t else 'Z-Grip Cord')
    if gp and h('vdr|vyne'): return ('gr','GP','VDR' if 'vdr' in t else 'Vyne')
    # --- Lamkin
    if 'lamkin' in t or 'lamkin' in v or h('^sonar|sink ?fit|^crossline fc'):
        if h(r'pxg|paddle|jumbo putter|rel ace|r\.e\.l|perma|wrap-tech|x10'): return ('gr','LK','R.E.L. ACE') if h(r'rel ace|r\.e\.l\. ace') else None
        if h('sink'):
            m=h('pistol ?claw|squaretop|skinny pistol|straight|deep-v|pistol'); 
            return ('pg','LK','SinkFit '+{'pistolclaw':'Pistol Claw','squaretop':'Squaretop','skinny pistol':'Skinny Pistol','straight':'Straight','deep-v':'Deep-V','pistol':'Pistol'}[m[0].replace('pistol claw','pistolclaw')]) if m else None
        if h('sonar'): return ('gr','LK','Sonar+ Tour' if h('tour') else 'Sonar+ Wrap' if h('wrap') else 'Sonar+')
        if h(r'utx'): return ('gr','LK','UTx Wrap' if h('wrap') else 'UTx')
        if h(r'ut\+'): return ('gr','LK','UT+')
        if h(r'st ?\+2|st hybrid'): return ('gr','LK','ST+2 Hybrid')
        if h('crossline'): return ('gr','LK','Crossline Cord' if h('cord|fc') else 'Crossline 360' if '360' in t else None if h('plus') else 'Crossline')
        return None
    # --- Winn
    if h('^winn|dri.?tac|prox') or v.startswith('winn'):
        put=h('putt|pistol|medallist|prox|pro x|tour pistol') or 'putter' in v
        if h('dri.?tac'):
            if k=='K' and 'putter' in v or h('putt|pistol'): return ('pg','WN','Dri-Tac')
            return ('gr','WN','Dri-Tac LT' if h(r'\blt\b') else 'Dri-Tac Lite' if h('lite') else 'Dri-Tac Wrap' if h('wrap') else 'Dri-Tac AVS' if h('avs') else 'Dri-Tac 2.0' if h(r'2\.0') else 'Dri-Tac')
        if h('savior'): return ('pg','WN','Savior Pistol')
        if h('no ?taper'): return ('pg','WN','No Taper Pistol')
        if h('prox|pro ?x'): return ('pg','WN','ProX')
        if h('tour.*pistol'): return ('pg','WN','Tour Pistol')
        if h('excel'):
            if h('15"|21|belly|long'): return ('pg','WN','Excel Long')
            if h('soft') and not h('putt'): return ('gr','WN','Excel Soft')
            if put: return ('pg','WN','Excel')
        if h('duratech'): return ('gr','WN','DuraTech')
        if h('lite firm'): return ('gr','WN','Lite Firm')
        if h('winn 360'): return ('gr','WN','360')
        return None
    if h('ntp pistol'): return ('pg','WN','No Taper Pistol')
    if k=='D' and h('^excel'): return ('pg','WN','Excel')
    # --- JumboMax
    if h('jumbo ?max|^jmx|jumboflat') or 'jumbomax' in v:
        if h('pistol'): return ('pg','JM','JMX Pistol Armlock' if h('armlock') else 'JMX Pistol')
        if h('flat'): return ('pg','JM','JMX JumboFlat')
        if h(r'\bst\b'): return ('pg','JM','ST') if k!='A' else ('pg','JM','ST')
        if h('str8') and h('ul|ultra'): return ('gr','JM','STR8 Ultralite')
        if h('str8'): return ('gr','JM','STR8 Tech')
        if h('ultral'): return ('gr','JM','JMX Ultralite')
        if h('zen ?lite'): return ('gr','JM','JMX Zen Lite')
        if h('tour series'): return ('gr','JM','Tour Series')
        return None
    # --- muut
    if h('star grip') or h('^star sidew'):
        m=h('sidewinder|classic wrap|tour star|stx|putter')
        return {'sidewinder':('gr','ST','Sidewinder'),'classic wrap':('gr','ST','Classic Wrap'),'tour star':('gr','ST','Tour Star+'),'stx':('gr','ST','STX'),'putter':('pg','ST','Putterigrippi')}.get(m[0]) if m else None
    if h('odyssey|puttergrepp') or v.startswith(('odyssey','callaway')):
        if h('puttergriff'): return None
        m=h('jumbo.*light|jumbo|swirl|quilted|camo|dfx|funky|scotland')
        return ('pg','OD',{'jumbo':'Jumbo','swirl':'Swirl','quilted':'Quilted','camo':'Camo','dfx':'DFX Oversize','funky':'Funky','scotland':'Scotland'}.get(m[0],'Jumbo Light')) if m else None
    if h('scotty|pistolero|pistolini|matador') or 'scotty' in v:
        m=h('pistolero plus|pistolero|pistolini plus|pistolini|matador|full contact|dancing')
        return ('pg','SC',m[0].title()) if m else None
    if h('ping'):
        m=h('pp58|blackout|pld'); return ('pg','PI',{'pp58':'PP58','blackout':'Blackout','pld':'PLD'}[m[0]]) if m else None
    if h('tour ?dri'):
        if h('paddle'): return ('pg','MA','TourDri Paddle')
        if h('flat|^tourdri putter') or k=='A': return ('pg','MA','TourDri Flat')
        if h('pu putter'): return None
        return ('gr','MA','TourDri')
    if h('2 ?-?thumb'):
        m=h('snug ?²?2?|og lite|light|pistol 7e|original')
        if k=='A': return ('pg','2T','Snug')
        return ('pg','2T',{'snug':'Snug','og lite':'OG Lite','light':'Light','pistol 7e':'Pistol 7E','original':'Original'}[re.sub('[ ²2]+$','',m[0])]) if m else None
    if h('garsen') or (k=='D' and re.match(r'(react|reflex|vibe|touch|aware|quad|max)\b',t)):
        L=[('vibe tour max','Vibe Tour Max 14"'),('g-pro max|^max (?!tour)','G-Pro Max'),('max tour','Max Tour'),('edge','G-Pro Edge'),('quad','Quad Tour'),('ultimate','G-Pro Ultimate'),('react','React Tour'),('reflex','Reflex Tour'),('vibe','Vibe Tour'),('touch','Touch Tour Pro+'),('aware','Aware Tour')]
        for r,n2 in L:
            if h(r): return ('pg','GA',n2)
        return None
    if h('flat ?cat'): return ('pg','FC','Slim' if h('slim') else 'Standard')
    if h(r'\blab\b|l\.a\.b'):
        return ('pg','LB','Press Pistol' if h('pistol') else 'Press II' if h('ii') else 'Press.1') 
    if h('sweet ?rollz') or 'sweet rollz' in v: return ('pg','SR','Putterigrippi')
    if h('iomic|^sticky|^artros') or 'iomic' in v:
        if h('putter'): return ('pg','IO','Sticky Putter')
        if h('artros'): return None
        m=h(r'1\.8|2\.3|3\.5|midsize'); return ('gr','IO','Sticky '+m[0].capitalize()) if m else None
    if h('true temper'): return ('gr','TT','ICON Lite' if h('lite') else 'ICON')
    if h('tacki-mac tour|tacki-mac – tour'): return ('gr','TM','Tour Select')
    if h('sc59'):
        return ('gr','59','Classic 360') if h('classic') else ('pg','59','Flat' if h('flat') else 'Pistol')
    if h('karma'):
        if h('putter'): return ('pg','KA','Dual Touch' if h('dual') else 'Velvet Putter')
        m=h('velvet|revolution 360|360|softy|soft-trac|velour full cord|velour|v-cord|super light|sparkle|arthritic')
        return ('gr','KA',{'velvet':'Velvet','revolution 360':'Revolution 360','360':'360','softy':'Softy','soft-trac':'Soft-Trac','velour full cord':'Velour Cord','velour':'Velour','v-cord':'V-Cord','super light':'Super Light','sparkle':'Sparkle','arthritic':'Arthritic'}[m[0]]) if m else None
    if h('grip ?master'):
        if h('putter'): return ('pg','GM','Leather Putter')
        return ('gr','GM','Roo Sewn' if h('sewn') else 'Signature' if h('signature') else 'Tour Classic Wrap' if h('classic wrap') else 'Kangaroo Leather' if h('kangaroo') else 'Leather Swinger' if h('swinger') else None)
    if h('rosemark'):
        m=h('counterbalanced|lite mfs|thorn'); return ('pg','RO',{'counterbalanced':'Counterbalanced','lite mfs':'Lite MFS 1.38','thorn':'Thorn 1.25'}[m[0]]) if m else None
    if h('loudmouth'): return ('gr','LO','Swing') if h('swing') else ('pg','LO','Putterigrippi') if h('putter') else None
    if h('geotech'): return ('gr','GE','Geo Star 360') if h('star') else ('pg','GE','Midsize Pistol')
    if h('onuca'): return ('gr','ON','Air Cushion')
    if h('oncourse'): return ('gr','OC','MC')
    if h('chamois'): return ('gr','AV','Chamois')
    if h('fusion'): return ('pg','BW','Fusion') if k=='L' else None
    if h('^infinite'): return ('pg','WI','Infinite')
    return None

KB = {'SU': 'ZS', 'SC': 'I', 'PI': 'P', '59': 'SC', 'WI': 'W', 'OD': 'C', 'GA': 'GN'}
P2 = {'React Tour', 'Reflex Tour', 'Touch Tour Pro+', 'Aware Tour', 'Vibe Tour', 'Vibe Tour Max 14"'}
# ---------- Kengät ----------
BRA=[('FootJoy','FJ',r'foo[ty]joy|\bfj\b'),('adidas','AD',r'adidas'),('ECCO','EC',r'\becco\b'),('Nike','NK',r'nike'),('Puma','PM',r'puma'),('Under Armour','UA',r'under armour|\bua\b'),('Skechers','SX',r'skechers'),('New Balance','NB',r'new ?balance'),('G/FORE','GF',r'g/?-?fore'),('J.Lindeberg','JL',r'j\.? ?lindeberg|lindeberg|^jl\b'),('Duca del Cosma','DC',r'duca del cosma'),('Mizuno','M',r'mizuno'),('PAYNTR','PY',r'payntr'),('TravisMathew','TV',r'travis ?mathew'),('Callaway','C',r'callaway'),('Cuater','CU',r'cuater'),('Reebok','RE',r'reebok'),('Jordan','JO',r'jordan'),('Wilson','W',r'wilson'),('Ralph Lauren','RL',r'ralph|rlx'),('Hugo Boss','BO',r'\bboss\b'),('Asics','AS',r'asics'),('Inesis','IN',r'inesis'),('True Linkswear','TL',r'true link'),('Peak Performance','PK',r'peak perf'),('Stuburt','SB',r'stuburt'),('Cobra','O',r'cobra'),('Etonic','ET',r'etonic'),('Sketchers','SX',r'sketcher')]
VAR=r'black|white|whi|blk|wht|navy|grey|gray|blue|red|green|silver|gold|pink|purple|lilac|beige|brown|sand|taupe|ivory|bone|cream|yellow|orange|lime|volt|aqua|mint|coral|rose|charcoal|slate|steel|concrete|sky|cloud|core|ftwwht|cblack|cwhite|svart|vit|gr[aå]|musta\w*|valko\w*|valkoinen|harmaa\w*|sini\w*|sininen|laivastonsin\w*|punai\w*|vihre\w*|ruskea\w*|keltai\w*|hopea\w*|kulta\w*|kulla\w*|vaalean\w*|tumman\w*|tumma\w*|vaalea\w*|oranssi\w*|violetti\w*|liila\w*|monivär\w*|weiß|weiss|schwarz|grau|blau|rot|grün|rosa|lila|braun|silber|dunkel\w*|hell\w*|dark|light|lt|metallic|multi|clear|marine|onyx|snow|twilight|khaki|olive|off|team|royal|university|photon|dust|smoke|platinum|pure|phantom black|anthracite|iron|wolf|cool|summit|sail|royal'
BRA+=[('Goatlane','GL',r'goatlane'),('Lacoste','LC',r'lacoste'),('Oakley','OK',r'oakley')]
KPOIS=re.compile(r'bag\b|nauha|laces|spikes?\b(?! *less)|piikit|ruusuk|wipes|junior|juniori|\bjr\b|\bjnr|kinder|\bkids|lasten|nuorten|bootbag|shoe ?(tree|brush|care|horn|polish|dryer)|socks|sukat|kenkäpussi|kenkälesti|hoitoaine|maali|travel kit|scorpion|stinger|pulsar|slides|sandal|sandaal|insole|pohjallis|freshner|freshener|\bdeo|putter|handschuh|crew|lopro casual|\b2g sl\b|glove|hansk|trolley|kärry|cart\b|sneaker balls|myjoys|used|open box|laukku|vents? shoe|toddler|\bgirls|\bboys|flip|wrench|brush|cleaner|protect',re.I)
KCAP={'gs-x':'GS-X','gs-fast':'GS-Fast','gs.one':'GS.One','st':'ST','s-casual':'S-Casual','s-three':'S-Three','nrg':'NRG','og':'OG','prem':'Premium','dpr':'DPR','fb':'FB','b':'B','sc':'SC','ptc':'PTC','sl':'SL','slx':'SLX','gtx':'GTX','boa':'BOA','wp':'WP','s2g':'S2G','mc70':'MC70','mc80':'MC80','zg':'ZG','zg23':'ZG23','lt1':'LT1','c4':'C4','c5':'C5','h4':'H4','h5':'H5','h5.2':'H5.2','g/lock':'G/LOCK','tpu':'TPU','gs':'GS','se':'SE','sc':'SC','rs':'RS','le':'LE','o2':'O2','mg4+':'MG4+','mg4x2':'MG4X2','gf':'GF','ii':'II','lx':'LX','xp':'XP','xt':'XT','g':'G','nn':'NN','adg':'ADG','tour360':'Tour360','r2c':'R2C','ld':'LD','sl2':'SL2','v2':'v2','v3':'v3','gt':'GT','mid':'Mid','hd':'HD','tx':'TX','ggnc':'GGNC','proadapt':'ProAdapt'}
def brand(t):
    for n,c,r in BRA:
        if re.search(r,t,re.I):return c,r
    return None,None
def kenka(k,n,c):
    if KPOIS.search(n) or 'juni' in c.lower():return None
    if k=='D':c='naisten' if 'Naisten Keng' in n else 'miesten'
    if k=='D':n=n.split(' § ')[0];n=re.sub(r' - (Miesten|Naisten) Kengät.*','',n)
    b,r=brand(n)
    if not b:return None
    w=bool(re.search(r"naisten|naisille|naiset|women|wmns?|damen|ladies|\blady\b|\bw\b|\bwn\b|\bdam\b",n,re.I)) or 'naisten' in c.lower() or 'naiset' in c.lower() or 'women' in c.lower() or 'ladies' in c.lower() or 'naiset' in c
    if re.search(r'unisex|miesten|herren|\bmen|\bm\b',n,re.I) and not re.search(r'naisten|women|damen|ladies',n,re.I) or 'Miesten' in c and 'Naisten' in c:w=False
    t=n.replace('´',"'").replace('’',"'").replace('–','-').replace('™','').replace('®','')
    t=re.split(r'(?i)golf[ -]?shoes?\b|golfschuh\w*|golfshuh|, ',t)[0] if k in'UH' else t
    if k in'EBRGAJY':t=t.split(',')[0]
    if k=='N':t=t.split(' - ')[0] if not t.startswith('FootJoy Premiere') else t
    t=re.sub(r,' ',t,flags=re.I).lower()
    t=re.sub(r"\(.*?\)|'s\b|´s|\"",' ',t)
    t=t.replace('pure','purre').replace('Pure','purre').replace('PURE','purre') if b=='SX' else t
    t=re.sub(r'\b('+VAR+r')(/('+VAR+r'))+\b',' ',t)
    for a,x in [(r'\blt ?1\b','lt1'),(r'^\W*(miehet|naiset)\b',' '),(r'\bkolme\b','three'),(r'-sarja',''),(r'm003','003'),(r'kevyet',' '),(r'boa pro ?lite','pro lite boa'),(r'vent 500 kn\b','vent 500 knitted'),(r'heritage 1982','1982'),(r'blutcher','blucher'),(r'spikeless blucher|sl blucher','blucher sl'),(r"'(8\d|24)",'\\1'),(r'1 86 og g\b','1 86 og'),(r'max 95g','max 95 g'),(r'\bprm\b','premium'),(r'\bspk\b','spiked'),(r'pegasus 1\b(?! ?g)','pegasus 1 g'),(r'tempo\b(?! g)','tempo g'),(r'roshe g nn','roshe g next nature'),(r'\b9\d{4}\b',' '),(r'fuel sport 2023','fuel sport'),(r's2g-sl','s2g sl'),(r'xt-sl','xt sl'),(r'g5 magnet.*','g5'),(r'dtripe','stripe'),(r'ebossed','embossed'),(r'perf\.','perforated'),(r'hybrid hybrid','hybrid'),(r"t'?s?\b(?=\s*$)(?<=skull & t)|(?<=skull) ?[&/] ?tees",' tees'),(r'pro ?[/|] ?slx','pro slx'),(r'pro ?[/|] ?sl','pro sl'),(r'pro ?lite','pro lite'),(r'hyper ?fle?x','hyperflex'),(r'premiere ?series','premiere'),(r'spike-?less|piikittömä\w*|piikkittömä\w*|ilman piikkejä','sl'),(r'gore[ -]?tex','gtx'),(r'adi ?power','adipower'),(r'(adipower) sl 26','\\1 26 sl'),(r'adipower 26 ?sl','adipower 26 sl'),(r'tour ?360','tour360'),(r'code ?chaos','codechaos'),(r'biom[ -]*h5[ .-]2','biom h5.2'),(r'rain[. ]rdy','rain.rdy'),(r'retrocross gripmore','retrocross'),(r'textile|tekstiili|tekstiiliä|\btext\b','tex'),(r'leather|nahka\w*|leatherette','leather'),(r'slip[ -]?ins?|\bsi\b','slip-ins'),(r'gallivanter|gallivant3r','gallivanter'),(r'gallivan2e?r|galavant2r','gallivan2r'),(r'mg4 ?\+|mg4 plus|mg4(?= o2)','mg4+'),(r'g\.? ?112|g-112','g.112'),(r'g\.? ?18|g-18','g.18'),(r'g[/-]?lock','g/lock'),(r't\.p\.u\.','tpu'),(r'air max 90 ?g','air max 90 g'),(r'pegasus 1 ?g\b','pegasus 1 g'),(r"infinity g[ ']*(24|'24)",'infinity g 24'),(r'nitro ?\+','nitro+'),(r'fusion smash ?\+','fusion smash+'),(r'fresh foam( x)? ',' '),(r'contend v ?(\d)','contend v\\1'),(r'pace xt|pacesl','pace xt'),(r'greens v ?2','greens v2'),(r'\bgreens?\b(?= v2)','greens'),(r'next ?% tour','next% tour'),(r'flow twist-?fit sl|flow sl twist-?fit','flow sl twist-fit'),(r'go ?golf',' '),(r'golf originals',' '),(r'arch ?fit|relaxed fit',' '),(r'extra[ -]?wide|x-wide|\bwide\b|\bwd\b|leveä\w*|medium|regular|normal|lesti\w*|-lesti',' '),(r'vedenpitävä\w*|waterproof',' ')]:t=re.sub(a,x,t)
    t=re.sub(r"\b(golf ?(kengät|kenkä|shoes?|sneakers?)|golfkeng\w*|golfkenkä|kengät|kenkä|miesten|naisten|miehille|naisille|miehet|naiset|men|mens|women|womens|wmns|wn|ladies|lady|w|m|herren|damen|herr|dam|unisex|golf|uusi|new|schuhe?|shoes?|sneakers?|eu|s)\b",' ',t)
    t=re.sub(r'\b('+'|'.join(x for x,_ in [(r'tr',0)])+r')\b',' ',t)
    keep={'AD':r'','GL':r''}
    t=re.sub(r'(?<![\w+%./])('+VAR.replace('|sand|','|').replace('|core','').replace('|tour','')+r'|mono|uusi|ash|halo gray)(?![\w+%.])',' ',t) if not(b=='EC' and ' core' in t) else re.sub(r'\b(black|white|musta|blue|concrete|boa musta)\b',' ',t)
    t=re.sub(r'\s[-/&|+:]+(?=\s|$)|[-/:|]+$|^\W+',' ',t);t=' '.join(x.strip('-/:|;') for x in t.split()).strip()
    if b=='AD':t=re.sub(r'\b(s2g) (2\d) sl\b','\\1 sl \\2',t)
    if b=='PM':t=re.sub(r'avant 2$','avant 2.0',t)
    if b=='EC':t=re.sub(r'^(s-)?(casual|three)','s-\\2',t)
    t=t.replace('purre','pure').replace('driver fade','drive fade').replace('del cosma ','').replace('skull t','skull tees').replace('teesees','tees')
    t=re.sub(r'dirve winter|driver winter','drive winter',t);t=re.sub(r'(the )?daily pro (hybrid plus|plus hybrid|plus)','the daily pro plus hybrid',t);t=re.sub(r'^slip-ins (?=\w.*(slip-ins|flight|prestige))','',t);t=t.replace('gf-slip-ins','slip-ins gf')
    t=re.sub(r'\b(\w+) \1\b','\\1',t)
    t=re.sub(r'\b2[56]$','',t).strip() if b=='FJ' and not t.startswith('pro sl') else t
    return b,w,t
def kenkanimi(t):return ' '.join(KCAP.get(x,x if x[:1].isdigit() else x[:1].upper()+x[1:]) for x in t.split())

# ---------- Kärryt ----------
TPOIS=re.compile(r'holder|cover|bag\b|cooler|seat|wheel(?!ed| golf| pull| trolley)|anti-tip|umbrella(?!.*trall)|drink|pouch|station|pack\b|cradle|webbing|straps?\b|bottle|net\b|junior|juniori|brush(?! manual| dhc)|eye to ai|teline|pidike|verkko|suojus|lisävar|varaosa|jousi|lenks|vaijeri|harja|clip|upgrade|hook|jarru|akku|battery$|pyyhe|tasche|halter|adapter|aschen|hood|zeising|bänder|hülle|bremse|ersatz|fernbed|ladeger|ladest|bereif|gummi|zähl|flasche|sand\b|tube|kori|magnet|spine|^titleist|^callaway|^taylor|^ogio|^sun mountain f|penguin|under armour|^srixon|^wilson|yardage|rucksack|hardcase|caddy shirt|polo|shoe|keng|distance|tees|used|champagne|basketball|scorecard holder$|desk|cart 14|pete|rain star|stormmaster|kit\b|raincover|towel|mitt',re.I)
KARRYT=[ # (kuvio, ryhmä, merkki, malli)
(r'big ?max.*blade ip ?2','tk','BM','Blade IP 2'),(r'big ?max.*blade trio','tk','BM','Blade Trio'),(r'blade quattro','tk','BM','Blade Quattro'),(r'big ?max.*iq ?(²|2) ?360','tk','BM','IQ² 360'),(r'big ?max.*iq ?(²|2)','tk','BM','IQ²'),(r'big ?max.*iq ?\+','tk','BM','IQ+'),(r'big max iq 360','tk','BM','IQ 360'),(r'auto ?fold x-?2','tk','BM','Autofold X2'),(r'auto ?fold x','tk','BM','Autofold X'),(r'big ?max.*ti ?-?two','tk','BM','Ti Two'),(r'big ?max.*ti-lite','tk','BM','Ti Lite'),(r'big ?max.*basic','tk','BM','Basic'),(r'e-?ti\b','sk','BM','e-Ti'),(r'e-?lite 4','sk','BM','e-Lite 4'),(r'e-?lite 3','sk','BM','e-Lite 3'),
(r'rv1c|rovic','tk','RV','RV1C 2.0'),(r'clicgear.*4\.5|^4\.5','tk','CG','4.5'),(r'clicgear.*(4\.0|m4)','tk','CG','4.0'),
(r'e-?boost','sk','MG','E-Boost'),(r'mgi.*navigator halo \+ eye','sk','MG','Ai Navigator Halo + Eye'),(r'mgi.*(navigator (ai )?halo)','sk','MG','Ai Navigator Halo'),(r'mgi.*(ai navigator gps|navigator ai gps|sähkökärry navigator gps)','sk','MG','Ai Navigator GPS+'),(r'mgi.*ai ?500','sk','MG','Ai 500'),(r'mgi.*(zip navigator|navigator at|x7 navigator)','sk','MG','Zip Navigator'),(r'mgi.*(zip )?x ?1','sk','MG','Zip X1'),(r'mgi.*(zip )?x ?4','sk','MG','Zip X4 Special Edition'),(r'mgi.*(zip )?x ?5','sk','MG','Zip X5'),
(r'motocaddy.*qb2','tk','MO','QB2'),(r'motocaddy.*cube','tk','MO','Cube'),(r'^cube cart 3','tk','CB','Cart 3.0'),(r'motocaddy.*m7 gps','sk','MO','M7 GPS Remote'),(r'motocaddy.*m7','sk','MO','M7 Remote'),(r'motocaddy.*m5 gps.*dhc|motocaddy.*m5 gps ultra','sk','MO','M5 GPS DHC'),(r'motocaddy.*m5','sk','MO','M5 GPS'),(r'motocaddy.*m1.*dhc','sk','MO','M1 DHC'),(r'motocaddy.*m1','sk','MO','M1'),(r'motocaddy.*\bse\b','sk','MO','SE'),(r'motocaddy.*s1 dhc','sk','MO','S1 DHC'),(r'motocaddy.*s1','sk','MO','S1'),(r'motocaddy.*m-?tech','sk','MO','M-Tech GPS'),(r'motocaddy.*me remote','sk','MO','ME Remote'),
(r'powakaddy.*micra','tk','PK','Micra'),(r'powakaddy.*dlx','tk','PK','DLX Lite FF'),(r'powakaddy.*twinline','tk','PK','Twinline 5 Lite'),(r'powakaddy.*fx1','sk','PK','FX1'),(r'powakaddy.*ct6','sk','PK','CT6 GPS EBS'),(r'powakaddy.*ct10','sk','PK','CT10 GPS EBS'),(r'powakaddy.*rx10','sk','PK','RX10 Remote GPS'),
(r'wishbone.*cube two','tk','WB','Cube Two'),(r'wishbone.*cube three','tk','WB','Cube Three'),(r'wishbone one','tk','WB','One'),(r'wishbone.*eon','sk','WB','EON'),
(r'fast ?fold.*(square)','tk','FF','Square'),(r'fast ?fold.*mission','tk','FF','Mission 5.0'),(r'fast ?fold.*scout','tk','FF','Scout'),(r'fast ?fold.*6000','tk','FF','Comp 6000'),(r'fast ?fold.*slim','tk','FF','Slim'),(r'fast ?fold smart','tk','FF','Smart'),(r'fast ?fold compact','tk','FF','Compact+'),
(r'icart comb?p?act evo|icart compact evo','tk','IC','Compact Evo'),(r'caddytek.*15\.3','tk','CK','15.3 V2'),(r'caddytek.*caddylite','tk','CK','CaddyLite Compact'),(r'caddytek.*ez.?tour','tk','CK','EZ Tour'),(r'caddytek.*explorer','tk','CK','Explorer V8'),
(r'bag ?boy.*c3','tk','BB','C3 Compact'),(r'bag ?boy.*slimfold','tk','BB','Slimfold'),(r'bag ?boy.*nitron','tk','BB','Nitron'),(r'bag ?boy.*volt','sk','BB','Volt Remote'),
(r'score ind.*px3','tk','SI','PX3'),(r'score ind.*px2','tk','SI','PX2'),(r'score ind.*ex2','sk','SI','EX2'),(r'score ind.*ex3','sk','SI','EX3'),
(r'masters.*5.?-?.?s[ae]r\w+.*2|masters.*5 series compact 2','tk','MA','5 Series Compact (2-pyöräinen)'),(r'masters.*5.?-?.?s[ae]r','tk','MA','5 Series'),(r'masters.*3.?-?.?s[ae]r\w+.*2','tk','MA','3 Series (2-pyöräinen)'),(r'masters 3 series 3','tk','MA','3 Series (3-pyöräinen)'),(r'masters 1 series','tk','MA','1 Series (2-pyöräinen)'),
(r'eze ?glide compact','tk','EZ','Compact+'),(r'eze ?glide cruiser','tk','EZ','Cruiser'),(r'ezeglide smart','tk','EZ','Smart Fold'),(r'ezeglide bolt','tk','EZ','Bolt 2'),(r'axglo.*t-flash','tk','AX','TriLite T-Flash'),(r'axglo trilite','tk','AX','TriLite'),(r'axglo tri-360','tk','AX','Tri-360 V2'),(r'axglo v1','tk','AX','V1'),
(r'skymax trimaster','tk','SK','Trimaster'),(r'sniper','tk','SN','Shot 2.0'),(r'longridge','tk','LR','Alu Lite'),(r'davies.*elegant','tk','DV','Elegant'),(r'davies caddy premium ([lms])','sk','DV','Premium {1}'),
(r'cryo','sk','CY','V3 Alpha'),(r'ben sayers electric','sk','BN','Electric Trolley'),(r'flat cat.*ahead','sk','FK','Ahead 3.0'),(r'flat cat.*touch','sk','FK','Touch 3.0'),(r'flat cat.*gear','sk','FK','Gear 3.0'),(r'flat cat.*go plus','sk','FK','Go Plus'),(r'flat cat.*go 3','sk','FK','Go 3.0'),(r'navee','sk','NV','Birdie 3'),
(r'leisure.*ikarus curve','sk','LE','Ikarus Curve 2.0'),(r'leisure.*ikarus','sk','LE','Ikarus 2.0'),(r'leisure.*taurus curve','sk','LE','Taurus Curve Travel'),(r'leisure.*taurus travel','sk','LE','Taurus Travel'),(r'leisure.*taurus fold','sk','LE','Taurus Fold'),(r'leisure.*x-flat base','sk','LE','X-Flat Base Remote'),(r'leisure.*x-flat pro','sk','LE','X-Flat Pro Remote'),(r'leisure.*spirit','sk','LE','Spirit 2.0'),
(r'ticad.*(liberty pro|goldfinger|liberty|tango|voyage|\bten\b)','sk','TC','{1}'),(r'ticad.*(canto|andante|star|pro)\b','tk','TC','{1}'),
(r'justar.*titan classic','sk','JS','Titan Classic 1.0'),(r'justar.*carbon','sk','JS','Carbon'),(r'justar (silver|black|white).*(manu|handtr)','tk','JS','{1}'),(r'justar [23]-pyör','tk','JS','Silver'),(r'justar.*(silver|black|white)','sk','JS','{1}'),
(r'jucad.*carbon shadow','tk','JC','Carbon Shadow'),(r'jucad.*carbon.*shine','tk','JC','Carbon Shine'),(r'jucad trolley edition s','tk','JC','Edition S'),(r'jucad trolley titan|jucad ghost titan manual','tk','JC','Titan'),(r'jucad.*phantom titan (ex|rosé ex) 3','sk','JC','Phantom Titan eX 3.0'),(r'jucad.*phantom titan.*3\.0','sk','JC','Phantom Titan 3.0'),(r'jucad.*phantom titan 2','sk','JC','Phantom Titan 2.0'),(r'jucad.*ghost titan 3','sk','JC','Ghost Titan 3.0'),(r'jucad.*drive sl.*travel ex 3','sk','JC','Drive SL Titan Travel eX 3.0'),(r'jucad.*drive sl.*travel (2|3)\.0','sk','JC','Drive SL Titan Travel {1}.0'),(r'jucad.*drive sl.*classic (2|3)\.0','sk','JC','Drive SL Titan Classic {1}.0'),(r'jucad.*drive sl.*(master)','sk','JC','Drive SL Titan Master'),(r'jucad.*silence','sk','JC','Drive SL Titan Silence 2.0'),(r'jucad.*carbon drive.*3\.0','sk','JC','Carbon Drive Classic 3.0'),(r'jucad.*carbon travel.*(2|3)\.0','sk','JC','Carbon Travel {1}.0'),(r'jucad.*(stainless|ruostumat).*(2|3)\.0','sk','JC','Drive Stainless Steel {2}.0'),(r'jucad.*drive s 2\.0','sk','JC','Drive S 2.0'),
]

# ---------- Mailat, pallot ja laitteet ----------
MERKKI = dict(T='taylor ?made', C='callaway|odyssey', I='titleist|scotty cameron|vokey', P='ping', O='cobra', M='mizuno', S='srixon', V='cleveland', W='wilson( staff)?', X='pxg', GA='garmin', BU='bushnell', SS='shot ?scope', BT='blue ?tees', NI='nikon', RA='rapsodo', SQ='square golf', VC='voice ?caddie', ZO='zoom', MI='mileseey', GB='golf ?buddy', PP='precision pro', FS='flightscope', BS='bridgestone', VI='vice', VO='volvik', PI='pinnacle', CD='caddy ?talk')
LAJI = [  # järjestys ratkaisee
    ('ke', r'golfkeng|keng[äa]t|kenk[äa]\b|golf ?shoes?\b|golfschuh|golfkenkä'),
    ('tk', r'\btrolleys?\b|k[äa]rryt?\b|push ?cart|golf cart\b'),
    ('gr', r'grippi|\bgripit?\b|\bgrips?\b|griffe?\b|kahva\b'),
    ('lm', r'launch ?monitor|ly[öo]ntitutka|approach r\d|mevo|mlm2|skytrak'),
    ('em', r'rangefinder|et[äa]isyysmittari|entfernungsmesser'),
    ('gp', r'golfkello|golfälykello|gps.?(watch|kello|handheld|laite)|approach s\d|golfuhr'),
    ('we', r'wedget?\b'), ('pu', r'putteri?t?\b'),
    ('di', r'utility.?(iron|rauta)|driving.?iron|driving ironi'),
    ('hy', r'hybri'), ('fw', r'fairway|v[äa]yl[äa]puu|puumaila|\bholz\b'), ('dr', r'draiver|\bdriver\b'),
    ('ir', r'rautas|rautamail|raudat|iron ?set|\birons\b|eisens?atz|rauta-?setti'),
    ('pa', r'pallo|golf ?balls?\b|golfbälle|tusina|dozen|dusin'),
]
HYLKY = re.compile(r'used|käytet|demo|outlet-|junior|\bjr\b|kids|gebraucht|headcover|huppu|bägi|\bbag\b|suojus|varsi\b|varret|shaft|glove|hansk|handschuh|kaapeli|cable|adapter|akku|battery|laturi|charger|ranneke|strap|\bband\b|enclosure|package|pakett|setti|\bkit\b|customfit|räätälöi|tilaustuote|logo|refurb|renewed|open.?box|lahjakortti|shirt|paita|housu|shorts|pants|polo|jacket|takki|\bcap\b|lippis|towel|pyyhe|umbrella|sateenvarjo|sukat|socks|belt\b|vyö|\btees?\b(?! )|mount\b|holder|teline|anturi|sensor|screen|simulat|harjoitus|training|practice|special order|pre-?order|ennakko', re.I)
MONTA = re.compile(r'\b[2-9] ?-?(pack|kpl|pcs|tusinaa|dz|dozen|dusin)|kaksi tusinaa|kolme tusinaa|tuubi|sleeve|\b(24|36|48|15|16|3|4|6|9) ?(balls?|palloa|bälle|er\b|kpl)|järvipallo|lake ball|\b4 pack|multi ?pack|double dozen|mix\b', re.I)
TURHA = set(('golf the with for and by w left right lh rh mlh mrh oikea vasen oikeakätinen vasenkätinen oikeakätiselle vasenkätiselle kätinen hand handed rechts links rechtshand linkshand miesten naisten miehet naiset men mens women womens wmns ladies lady damen herren unisex new uusi uutuus tarjous sale '
    'driver draiveri drivers fairway wood woods fairwaywood väyläpuu puu holz hybrid hybridi rescue utility iron irons rauta raudat rautasetti rautamailat rautamaila eisen eisensatz set wedge wedget putter putteri putterit rangefinder laser etäisyysmittari golfkello watch gps kello kiikari launch monitor '
    'ball balls golfball golfballs golfpallo golfpallot pallo pallot tusina dozen dz 12 pack kpl golfbälle white black blue red yellow green orange pink grey gray silver gold navy matte matt valkoinen musta sininen punainen keltainen vihreä oranssi pinkki harmaa hopea kulta weiß schwarz gelb grau '
    'graphite grafiitti steel teräs stahl stiff regular senior x-stiff r s a l x r2 sr lite ladies flex shaft std standard fw hy rw grips').split()) - {'x', '12', 'pack'}
VARI = {'white', 'black', 'blue', 'chrome', 'silver'}


def laji(nimi, vihje=''):
    for t in (nimi, vihje):
        for c, r in LAJI:
            if re.search(r, t, re.I): return c


def sanat(n, b, c, pida=()):
    t = n.lower().replace('²', '2').replace('·', ' ').replace('®', '').replace('™', '').replace('´', "'").replace('’', "'")
    t = re.sub(r"\bwomen's|\bmen's|\bladies'", ' ', t); t = re.sub(r'scotty cameron|odyssey|vokey( design)?|' + MERKKI.get(b, 'zzz'), ' ', t)
    for a, x in [(r'square ?2 ?square|square to square', 's2s'), (r'\bcb ?12\b', 'cb12'), (r'snakebite ?-?x\b', 'snakebitex'), (r'king ?-?x\b', 'kingx'), (r'ai[- ]?dual', 'aidual'), (r'ai[- ]?one', 'aione'), (r'tri[- ]?hot', 'trihot'), (r'milled grind (\d)', r'mg\1'), (r'\bmg (\d)', r'mg\1'), (r'#(\d)', r'nro\1'), (r'double bend|\bdb\b', 'db'), (r'single bend|\bsb\b', 'sb'), (r'l-?neck|plumber', 'lneck'), (r'\b7\b', 'seven'), (r'pro ?v1 ?x', 'prov1x'), (r'pro ?v1', 'prov1'), (r'true? ?feel', 'trufeel'), (r'super ?soft', 'supersoft'), (r'chrome ?soft', 'chromesoft'), (r'chrome ?tour', 'chrometour'), (r'z-?star', 'zstar'), (r'q-?star', 'qstar'), (r'triple diamond|\btd\b', 'td'), (r'gts ?(\d)', r'gts\1'), (r'\bgt ?(\d)', r'gt\1'), (r'max-?([dk])\b', r'max\1'), (r'\bmax ([dk])\b', r'max\1'), (r'(\d),(\d)', r'\1.\2')]: t = re.sub(a, x, t)
    t = re.sub(r'\b\d{1,2}([.]\d)?\s?°|\b\d{1,2}([.]\d)?\s?(deg|astetta)|\b3[3-8]\s?("|″|”|tuum\w*|inch)|\(.*?\)|["″”]', ' ', t)
    t = re.sub(r'\b(3|4|5|6|7)\s?-\s?(pw|p|sw|aw|gw|9)\b.*', ' ', t)
    osat = [x.strip('.-/') for x in re.findall(r"[a-zäöå0-9.+/½-]+", t)]
    return frozenset(x for x in osat if x and (x not in TURHA or x in pida) and not (c == 'pa' and x in ('12', 'pack', 'x')) and not re.fullmatch(r'20(2\d|1\d)', x))


class Mallisto:
    """rivit = sivun hintarivit (rivit.js). Tunnistaa vain täsmälleen yhden mallin."""
    def __init__(self, rivit):
        self.on, self.hinnat, self.h = {}, defaultdict(list), defaultdict(set)
        for x in rivit:
            k = (x['c'], x['b'], x['n']); self.on[k] = x.get('w', 0)
            if x['v'] != 0: self.hinnat[k].append(x['p'])
            if x['c'] not in ('ke', 'gr', 'pg', 'tk', 'sk'):
                n = re.sub(r"\((20\d\d|grafiitti|teräs)\)|\bwomen's", ' ', x['n'], flags=re.I); self.h[(x['c'], x['b'], bool(x.get('w')), sanat(n, x['b'], x['c'], VARI))].add(x['n'])

    def tunnista(self, k, nimi, vihje='', c=None):
        """-> (ryhmä, merkki, malli, käsi) tai (ryhmä, None, None, käsi), jos ryhmä on selvä mutta malli uusi tai epävarma"""
        c = c or laji(nimi, vihje); kasi = 'L' if re.search(r'\b(vasen\w*|left|lh|mlh|links\w*|vasuri)\b', nimi, re.I) and not re.search(r'left dash', nimi, re.I) or re.search(r'left handed|vasenk', vihje, re.I) else 'R'
        if not c and re.search(r'golf pride|super ?stroke|lamkin|jumbo ?max|\bwinn\b', nimi, re.I): c = 'gr'
        if not c or re.search(r'demo|käytet|kaytet|\bused\b|outlet-maila', vihje, re.I): return None
        ei = (c, None, None, kasi)
        if c in ('gr', 'pg'):
            if MONTA.search(nimi): return None
            m = grippi(k, nimi, vihje)
            if not m or not m[2]: return None if GPOIS.search(nimi) else ei
            b = 'P2G' if m[2] in P2 and m[1] == 'GA' else KB.get(m[1], m[1]); n = {'SC': 'Scotty Cameron ', 'OD': 'Odyssey '}.get(m[1], '') + m[2]
            return (m[0], b, n, 'R') if (m[0], b, n) in self.on else (m[0], None, None, 'R')
        if c == 'ke':
            if KPOIS.search(nimi) or re.search(r'käytet|used|outlet demo', nimi, re.I): return None
            m = kenka(k, nimi, vihje)
            if not re.search(r'naisten|naiset|miesten|miehet|women|wmns|\bmen|ladies|\blady\b|herren|damen|unisex|\b[wm]\b', nimi + ' ' + vihje, re.I): return ei  # miesten vai naisten malli?
            if not m or not m[2]: return ei
            n = kenkanimi(m[2]) + (" Women's" if m[1] else ''); return ('ke', m[0], n, 'R') if ('ke', m[0], n) in self.on else ('ke', None, None, 'R')
        if c in ('tk', 'sk'):
            t = ' '.join(nimi.split(', mukana')[0].split()).lower().replace('–', '')
            if TPOIS.search(t): return None
            for rx, cc, b, n in KARRYT:
                m = re.search(rx, t)
                if m:
                    for i, g in enumerate(m.groups(), 1): n = n.replace('{%d}' % i, {'ten': 'TEN', 'pro': 'Pro'}.get(g, (g or '').upper()) if len(g or '') < 4 else (g or '').title())
                    return (cc, b, n, 'R') if (cc, b, n) in self.on else (cc, None, None, 'R')
            return ei
        if HYLKY.search(nimi) or c == 'pa' and MONTA.search(nimi): return None
        bb = [b for b, r in MERKKI.items() if re.search(r'\b(' + r + r')\b', nimi, re.I)]
        if len(bb) != 1: return ei if bb else None
        b = bb[0]; w = bool(re.search(r"naisten|\bnaiset|women|ladies|\blady\b|damen|\bwmns", nimi + ' ' + (vihje if 'miesten' not in vihje.lower() else ''), re.I))
        if c == 'pa': kasi = 'R'; w = False
        loyt = set()
        for pida in (VARI, ()):
            s = sanat(nimi, b, c, pida)
            if s: loyt |= self.h.get((c, b, w, s), set())
            if loyt: break
        if len(loyt) != 1 or re.search(r'grafi|graph', nimi, re.I) and c in ('ir', 'we'): return ei
        n = loyt.pop()
        # Saman nimen eri vuosimallit, esim. T350 (2023) ja T350 (2025): epävarma
        if re.search(r'\(', n) or sum(1 for q in self.on if q[0] == c and q[1] == b and re.sub(r' \(.*', '', q[2]) == n) > 1: return ei
        return c, b, n, kasi
