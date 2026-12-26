from act import *
L=dict(
 kairo=("I was fixing the fence. That's three times this month.","You told me I tripped! What else did you leave out?","I'm not done!"),
 riala=("Riala. Prince of the Ninth House.","Who taught you to block? A scarecrow?","That's for my father!"),
 jiro=("I held on to the outside of a mail ship for two days. My hands won't open.","Was that your real punch? Do it again!","I've got a brother!"),
 karialia=("What you'd look like if anybody had ever loved you.","You're a tapeworm with a haircut. And even the haircut's stolen!","Oh, wow. I look incredible!"),
 oru=("You're late for training. Again.","You grabbed my finger. I've been retired ever since.","Don't stand there waiting for him. Go!"),
 grib=("It smells like a tree that's dying and being really quiet about it!","I bit him! I bit him!","Oh, this is awkward!"),
 syth=("I've buried four hundred and nine of you. I'd like to be done by supper.","It's been drinking this world for nine thousand years.","Oh. That's pain. I'd forgotten it."),
 sythabsolute=("Now we are whole. Now we are perfect.","I am eternal! I drank the tree of life!","Every world kneels to me!"),
 narrator=("Halden Reach. One road, one pond, four hundred and sixty-two people. Nothing ever happens here.","Except once. And nobody talks about that.","Kairo hit the dirt eleven times, and got up twelve."))
# seed, (calm Hz, hot Hz), throat, swing, pace, push dB, breath, fx, what I aimed for
O=dict(
 kairo=[(('lib',662),(158,262),1.05,1.15,1.04,5,0,'','Bright and hot-headed. A farm kid who never backs down.'),(('st',8),(142,228),1.03,1.15,1.02,4,0,'','Warm and easygoing, cracks into a real yell.'),(('lib',596),(132,215),1.0,1.1,.98,6,.06,'','Husky and a bit rough. Quiet until he snaps.'),(('ko',17),(172,285),1.10,1.2,1.08,4,0,'','Youngest and scrappiest. Voice still breaking.')],
 riala=[(('vc','p232'),(118,180),.98,1.25,.98,4,0,'','British prince. Dry, proud, bored of you.'),(('lib',842),(104,165),.94,1.15,.94,5,.05,'','Low and cold. Every word is a threat.'),(('vc','p258'),(132,205),1.0,1.35,1.06,5,0,'','Sharp and theatrical. Enjoys insulting you.'),(('lib',544),(112,185),.97,1.1,1.0,7,.08,'','Battle-worn and gravelly. Three years on the road.')],
 jiro=[(('lib',10),(275,380),1.07,1.15,1.06,3,0,'','Small and bouncy. All sunshine.'),(('st',1),(255,360),1.08,1.1,1.02,2,0,'','Sweet and a little shy.'),(('lib',312),(300,410),1.13,1.2,1.10,4,0,'','Tiny, loud and fearless.'),(('lib',372),(245,345),1.03,1.1,1.0,5,.05,'','Scruffy street kid with a rasp.')],
 karialia=[(('lib',136),(138,225),1.0,1.3,1.08,5,0,'two','Cocky showman. Both of them talking at once.'),(('lib',846),(155,250),1.02,1.3,1.12,5,0,'','Fast, bright and smug.'),(('vc','p360'),(120,200),.97,1.3,1.02,5,0,'two','Deep and dramatic, loves himself.'),(('st',7),(130,215),1.0,1.3,1.06,5,0,'','Smooth and sarcastic.')],
 oru=[(('st',9),(92,135),.95,1.0,.88,2,.10,'old','Old soldier. Gravel and patience.'),(('vc','p256'),(100,150),.99,1.1,.90,3,.08,'old','Grumpy British grandad.'),(('lib',800),(108,160),.98,1.1,.88,3,.14,'old','Thin, dry and tired. Kind underneath.'),(('lib',332),(88,135),.92,1.0,.86,4,.05,'old','Deep, slow and stern.')],
 grib=[(('lib',312),(330,440),1.28,1.3,1.12,4,0,'','Squeaky goblin at full speed.'),(('st',8),(240,340),1.22,1.35,1.10,5,.05,'','Scratchy little gremlin.'),(('lib',838),(215,310),1.16,1.4,1.14,7,.08,'','Nasal and frantic.'),(('ko',11),(290,400),1.24,1.3,1.06,4,0,'','Weird and wide-eyed.')],
 syth=[(('st',9),(88,120),.94,.85,.86,1,.10,'hall','Polite, ancient and very calm.'),(('vc','p254'),(96,130),.96,.9,.86,2,.06,'hall','Gentle British gentleman. That is the scary part.'),(('lib',186),(104,145),.97,.9,.86,1,.22,'hall','Almost a whisper.'),(('st',6),(80,115),.90,.85,.84,3,.05,'hall','Deep and heavy, like stone.')],
 sythabsolute=[(('st',6),(84,140),.88,1.1,.90,7,.05,'god','A god shouting from inside a cave.'),(('lib',842),(105,185),.92,1.25,.92,8,.05,'god','Furious and unhinged.'),(('vc','p254'),(92,150),.90,1.1,.88,6,.05,'choir','Many voices at once.'),(('st',9),(78,120),.86,.95,.84,4,.08,'god','Slow, crushing, never raises it.')],
 narrator=[(('st',7),(112,130),1.0,1.05,.94,1,0,'','Warm storyteller by a fire.'),(('st',2),(182,205),1.0,1.05,.95,1,0,'','Clear, gentle older sister.'),(('vc','p226'),(108,125),.98,1.1,.92,1,.04,'','Dry British humour.'),(('lib',332),(92,108),.95,1.0,.90,2,.05,'','Deep movie-trailer voice.')])
CALM="Listen to me for a second. I never asked for any of this, and neither did you. So sit down, and I'll tell you how it really happened."
HOT="Get away from him! I said get back! You think I'm scared of you? Then come on! Hit me! Hit me again!"
if __name__=='__main__':
    i,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('a',exist_ok=True)
    J=[(c,k) for c in O for k in range(4)]
    for c,k in J[i::n]:
        sd,(hc,hh),fm,rg,rt,ti,br,fx,_=O[c][k]
        if all(os.path.exists(f'a/{c}{k}_{j}.wav') for j in range(3)):continue
        r0=world(seed(*sd,CALM,rt),hc,rg,fm,ti*.25,br);r1=world(seed(*sd,HOT,rt*1.04),hh,rg*1.05,fm*1.02,ti,br);sf.write(f'a/{c}{k}_ref0.wav',norm(r0),SR);sf.write(f'a/{c}{k}_ref1.wav',norm(r1),SR)
        for j,l in enumerate(L[c]):
            hot=j>0 and c in('kairo','riala','jiro','karialia','grib','sythabsolute') or (c=='oru' and j==2);hot=hot or (c in('sythabsolute','grib'))
            tgt=hh if hot else hc;best=None
            for tk in range(3):
                x=pocketsay(norm(r1 if hot else r0)[:SR*9],l.replace('Riala','Ree-ahla').replace('Halden','Holden').replace('Kairo','Kyro'),.75,tk)
                if len(x)<4000:continue
                x=tail(x);m=match(l,heard(x));p=med(x);sc=m*3-abs(np.log2(max(p,40)/tgt))*1.2-(max(0,len(x)/SR-len(l)*.095)*.5)
                if best is None or sc>best[0]:best=(sc,x,m,p,len(x)/SR)
                if m>.9 and abs(np.log2(max(p,40)/tgt))<.12:break
            sf.write(f'a/{c}{k}_{j}.wav',best[1],SR);print(c,k,j,'hear %.2f pitch %.0f want %d %.1fs'%(best[2],best[3],tgt,best[4]),flush=True)
