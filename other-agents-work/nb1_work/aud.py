import asyncio, edge_tts, os, subprocess, json
OUT='/workspace/college-hacker-game/docs/writing/audio/auditions_rough/'
V={ # char: (voice, rate, pitch, lines)
"jules":("en-US-BrianNeural","+4%","+0Hz",["Unhand the satchel, foul knave!","Order is restored. The bag is safe. The cafe may resume its latte.","Hades called. He says the line for you is short."]),
"mara_a":("en-US-AvaNeural","+8%","-2Hz",["Dramatic Bow. Nine out of ten. Fart: disqualified.","Thumbs up. Baseline. Five out of ten.","A salute? In my cafe? Permission granted."]),
"mara_b":("en-US-JennyNeural","-14%","-4Hz",["Fair.","That one, I like.","...Thanks for riding."]),
"theo":("en-US-EricNeural","-12%","-3Hz",["Respect. The couch respects you too.","That's the whole trick.","She's not mean. She's behind on her rent. What would you like to do?"]),
"izack":("en-IE-ConnorNeural","-12%","-5Hz",["Door's open. It always is. The hinge needs calibrating. I've given up.","That one's waiting for somebody.","Don't tell me what the program does. Tell me what it's for."]),
"gus":("en-US-ChristopherNeural","-16%","-10Hz",["I've logged every rider. Names, faces, snacks.","They call it the ghost bus. I call it the good bus.","The last bus doesn't leave. It sails."]),
"dean":("en-GB-ThomasNeural","-6%","-2Hz",["I have a sign. It says University. That's evidence enough.","The bus is empty. I've seen it. Once. From a car.","A zero, while people boarded. Then the machine isn't accurate. It's merely confident."]),
"court":("en-GB-SoniaNeural","-6%","-1Hz",["The court has run out of patience and biscuits. Recess.","By ancient custom, the defendant proposes a penalty.","The vote is tied. By ancient custom, a tie goes to the defendant. Tabled."]),
"ines":("en-GB-LibbyNeural","-4%","-2Hz",["I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again.","Back for the first half, are we? The ink went home to the gods. I'll send a runner.","Some people leave halfway through. They don't come back. I keep their bookmarks."]),
}
async def main():
    log={}
    for c,(v,r,p,ls) in V.items():
        for n,t in enumerate(ls,1):
            f=f"{OUT}{c}_{n}.mp3"
            await edge_tts.Communicate(t,v,rate=r,pitch=p).save(f)
            d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
            w=len(t.split())
            log[f"{c}_{n}"]=(v,r,p,round(d,2),w,round(w/d,2),t)
    json.dump(log,open('/workspace/nb1_work/aud_log.json','w'),indent=1)
    for k,v in log.items(): print(k,v[0],v[1],v[2],v[3],'s',v[4],'w',v[5],'w/s')
asyncio.run(main())
