import json, os, time, sys
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from multiprocessing import Pool

MODEL='models/hand_landmarker.task'
_lm=None
def init():
    global _lm
    opts=vision.HandLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=MODEL),
        running_mode=vision.RunningMode.IMAGE, num_hands=2,
        min_hand_detection_confidence=0.5, min_hand_presence_confidence=0.5)
    _lm=vision.HandLandmarker.create_from_options(opts)

def run(entry):
    img=cv2.imread(entry['frame'])
    if img is None: return []
    h,w=img.shape[:2]
    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    res=_lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    out=[]
    for i,lms in enumerate(res.hand_landmarks):
        cat=res.handedness[i][0]
        wl=res.hand_world_landmarks[i]
        out.append(dict(frame=entry['frame'], video=entry['video'], category=entry['category'], t=entry['t'],
            w=w, h=h, handedness=cat.category_name, score=float(cat.score),
            lm=[[p.x,p.y,p.z] for p in lms], world=[[p.x,p.y,p.z] for p in wl]))
    return out

if __name__=='__main__':
    idx=json.load(open('frames/index.json'))
    t0=time.time()
    res=[]
    with Pool(6, initializer=init) as p:
        for k,o in enumerate(p.imap(run, idx, chunksize=8)):
            res.extend(o)
            if k%500==0: print(k, len(res), round(time.time()-t0), flush=True)
    os.makedirs('tracking',exist_ok=True)
    json.dump(res, open('tracking/detections_raw.json','w'))
    print('frames',len(idx),'detections',len(res),'secs',round(time.time()-t0))
