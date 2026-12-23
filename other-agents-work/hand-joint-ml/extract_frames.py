import json, os, subprocess, glob
meta=json.load(open('videos/commons_meta.json'))
# file -> (sampling fps, category, use?)
PLAN={
 'Speed_typing_with_dvorak.webm':(6,'typing'),
 'Typing_example.ogv':(6,'typing'),
 'Fast_Typing_Example.webm':(6,'typing'),
 'Hunt_and_peck_typing_—_Monkeytype_benchmark.webm':(6,'typing'),
 'Touch_Typing_example._Monkeytype_160WPM+.webm':(6,'typing'),
 'Clavier_330_CPM_moyen.ogv':(6,'typing'),
 'Clavier_avec_disposition_BÉPO_(Française)_120_CPM_moyen.ogv':(4,'typing'),
 'Clavier_avec_disposition_dvorak_canadien_français_-_570_CPM_moyen.ogv':(6,'typing'),
 'Gesture_Pinch.ogv':(10,'gesture'),
 'Gesture_Unpinch.ogv':(10,'gesture'),
 'Gesture_Tap.ogv':(10,'gesture'),
 'Gesture_Scroll.ogv':(10,'gesture'),
 'Gesture_Two_Finger_Tap.ogv':(10,'gesture'),
 'Gesture_Pan.ogv':(10,'gesture'),
 'Gesture_Rotate.ogv':(10,'gesture'),
 'HandWaveExample.webm':(10,'wave'),
 'Single_hand_gestures_lesson_in_Bharatanatyam_dance_(2018).webm':(5,'mudra'),
 'Double_hand_gestures_lesson_in_Bharatanatyam_dance_(2019).webm':(5,'mudra'),
 'ASL_Video_Series-_What_You_Need_to_Know_About_Handwashing.webm':(5,'sign_language'),
 'ASL_Video_Series-_Managing_Stress_and_Anxiety.webm':(4,'sign_language'),
 'ASL_BOOK.ogv':(6,'sign_language'),
 'American_Sign_Language_demo_-_Travis_Dougherty.ogv':(5,'sign_language'),
 '20200303_-_SFGovTV_-_SFDPH_WASH_HANDS_ENGLISH.webm':(4,'handwashing'),
 'Clean_hands_short.webm':(5,'handwashing'),
 'Coronavirus_-_How_to_safely_clean_your_Smartphone_-_BBC_News.webm':(4,'phone'),
 'Finger-counting_in_Dutch.webm':(8,'counting'),
 'Woman_counting_on_fingers.webm':(8,'counting'),
 'Two-hand_manual.ogv':(8,'hand_motion'),
 'Snapping_fingers.ogv':(15,'snap'),
 'Hand_rubbing.webm':(15,'handwashing'),
 'Alt_Finger_Snap.ogv':(10,'snap'),
}
byfile={os.path.basename(v['file']):dict(v,title=t) for t,v in meta.items()}
os.makedirs('frames',exist_ok=True)
index=[]
for fn,(fps,cat) in PLAN.items():
    vid='videos/'+fn
    if not os.path.exists(vid): print('missing',fn); continue
    stem=os.path.splitext(fn)[0]
    outdir='frames/'+stem; os.makedirs(outdir,exist_ok=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',vid,'-vf',f'fps={fps}','-q:v','2',outdir+'/f_%05d.jpg'],check=True)
    fs=sorted(glob.glob(outdir+'/*.jpg'))
    m=byfile.get(fn,{})
    for i,f in enumerate(fs):
        index.append(dict(frame=f, video=fn, title=m.get('title'), category=cat, t=i/fps, license=m.get('license'), page=m.get('page')))
    print(len(fs), cat, fn)
json.dump(index,open('frames/index.json','w'),indent=0,ensure_ascii=False)
print('total frames',len(index))
