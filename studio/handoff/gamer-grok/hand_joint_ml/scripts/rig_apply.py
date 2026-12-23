"""Blender module: map anatomical hand angles (deg) to local bone rotations on Jules/Mara rigs."""
import bpy, math, json
from mathutils import Vector, Quaternion, Euler

FG=['index','middle','ring','pinky']

class RigMap:
    def __init__(self, arm):
        self.arm=arm
        self.B=arm.data.bones
        self.rest={}
        for side in 'lr':
            self.rest[side]=self.measure(side, posed=False)
        self.spread_sign={}
        self.thumb_J={}
        for side in 'lr':
            for f in FG:
                base=self.measure(side, posed=True)[f]['spread']
                self.set_local(f'{f}_01_{side}', 0, 0, 10)
                new=self.measure(side, posed=True)[f]['spread']
                self.reset()
                self.spread_sign[(f,side)]=1.0 if (new-base)>0 else -1.0
            self.thumb_J[side]=self.calib_thumb(side)

    def reset(self):
        for b in self.arm.pose.bones:
            b.rotation_mode='QUATERNION'; b.rotation_quaternion=Quaternion()
        bpy.context.view_layer.update()

    def set_local(self, name, rx, ry, rz):
        pb=self.arm.pose.bones[name]; pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_quaternion()
        bpy.context.view_layer.update()

    def _pts(self, names, posed):
        if posed:
            pb=self.arm.pose.bones
            return [pb[n].head.copy() for n in names]+[pb[names[-1]].tail.copy()]
        B=self.B
        return [B[n].head_local.copy() for n in names]+[B[names[-1]].tail_local.copy()]

    def measure(self, side, posed=True):
        P=lambda n: (self.arm.pose.bones[n].head.copy() if posed else self.B[n].head_local.copy())
        wrist=P(f'hand_{side}')
        y=(P(f'middle_01_{side}')-wrist).normalized()
        x=P(f'index_01_{side}')-P(f'pinky_01_{side}'); x=(x-x.dot(y)*y).normalized()
        z=x.cross(y); zp=z*(1 if (P(f'thumb_01_{side}')-wrist).dot(z)>0 else -1)
        out={}
        def flex(ref,v):
            n=ref.cross(zp)
            if n.length<1e-6: return 0.0
            n.normalize(); v2=(v-v.dot(n)*n).normalized()
            return math.degrees(math.atan2(v2.dot(zp), v2.dot(ref)))
        for f in FG:
            names=[f'{f}_0{j}_{side}' for j in (1,2,3)]
            pts=self._pts(names, posed)
            meta=(pts[0]-wrist).normalized()
            segs=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
            pp=segs[0]-segs[0].dot(zp)*zp
            spread=math.degrees(math.atan2(pp.normalized().dot(x), pp.normalized().dot(y)))
            out[f]=dict(flex=[flex(meta,segs[0]), flex(segs[0],segs[1]), flex(segs[1],segs[2])], spread=spread)
        names=[f'thumb_0{j}_{side}' for j in (1,2,3)]
        pts=self._pts(names, posed)
        segs=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
        mt=segs[0]
        out['thumb']=dict(mcp=math.degrees(segs[0].angle(segs[1])), ip=math.degrees(segs[1].angle(segs[2])),
                          palmar=math.degrees(math.asin(max(-1,min(1,mt.dot(zp))))), across=math.degrees(math.atan2(mt.dot(x), mt.dot(y))))
        return out

    def calib_thumb(self, side):
        self.reset(); base=self.measure(side)['thumb']
        J={}
        for j in (1,2,3):
            for ax in 'xz':
                self.reset(); self.set_local(f'thumb_0{j}_{side}', *( (10,0,0) if ax=='x' else (0,0,10) ))
                m=self.measure(side)['thumb']
                J[(j,ax)]={k:(m[k]-base[k])/10.0 for k in base}
        self.reset()
        return J

    def fp_dip(self, side, f):
        pb=self.arm.pose.bones
        names=[f'{f}_0{j}_{side}' for j in (1,2,3)]
        pts=[pb[n].head.copy() for n in names]+[pb[names[-1]].tail.copy()]
        s1=(pts[2]-pts[1]).normalized(); s2=(pts[3]-pts[2]).normalized()
        x3=pb[names[2]].matrix.to_3x3().col[0].normalized()
        return math.degrees(math.atan2(s1.cross(s2).dot(x3), s1.dot(s2)))

    def solve_finger(self, side, f, target_flex, target_spread):
        rots=[[0.0,0.0,0.0] for _ in range(3)]
        names=[f'{f}_0{j}_{side}' for j in (1,2,3)]
        for it in range(6):
            for j in range(3):
                self.set_local(names[j], *rots[j])
            m=self.measure(side)[f]
            for j in range(3):
                err=target_flex[j]-m['flex'][j]
                rots[j][0]+=err
                self.set_local(names[j], *rots[j])
                m=self.measure(side)[f]
            if target_spread is not None:
                err=target_spread-m['spread']
                rots[0][2]+=self.spread_sign[(f,side)]*err
                rots[0][2]=max(-35.0, min(35.0, rots[0][2]))
        # DIP: palm-plane measurement is unreliable once MCP/PIP are bent; drive the distal joint
        # directly on its local X axis using the finger-plane bend (changes 1:1 with local X).
        for j in range(3):
            self.set_local(names[j], *rots[j])
        for it in range(3):
            err=target_flex[2]-self.fp_dip(side, f)
            rots[2][0]+=err
            rots[2][0]=max(-15.0, min(90.0, rots[2][0]))
            self.set_local(names[2], *rots[2])
        return rots

    def reset_thumb(self, side):
        for j in (1,2,3):
            pb=self.arm.pose.bones[f'thumb_0{j}_{side}']; pb.rotation_quaternion=Quaternion()
        bpy.context.view_layer.update()

    def solve_thumb(self, side, tgt):
        import numpy as np
        J=self.thumb_J[side]
        A=np.array([[J[(1,'x')]['palmar'], J[(1,'z')]['palmar']],[J[(1,'x')]['across'], J[(1,'z')]['across']]])
        t1=[0.0,0.0]; t2=0.0; t3=0.0
        ax2='z' if abs(J[(2,'z')]['mcp'])>abs(J[(2,'x')]['mcp']) else 'x'
        ax3='x' if abs(J[(3,'x')]['ip'])>abs(J[(3,'z')]['ip']) else 'z'
        def put():
            self.reset_thumb(side)
            self.set_local(f'thumb_01_{side}', t1[0], 0, t1[1])
            self.set_local(f'thumb_02_{side}', *( (t2,0,0) if ax2=='x' else (0,0,t2) ))
            self.set_local(f'thumb_03_{side}', *( (t3,0,0) if ax3=='x' else (0,0,t3) ))
        for it in range(5):
            put()
            m=self.measure(side)['thumb']
            d=np.linalg.solve(A, np.array([tgt['palmar']-m['palmar'], tgt['across']-m['across']]))
            t1=[t1[0]+d[0], t1[1]+d[1]]
            t2+= (tgt['mcp']-m['mcp'])/J[(2,ax2)]['mcp']
            t3+= (tgt['ip']-m['ip'])/J[(3,ax3)]['ip']
        put()
        return dict(t1=t1, t2=t2, t3=t3, ax2=ax2, ax3=ax3)

    def apply_anatomical(self, pose, spread_mode='target'):
        self.reset()
        report={}
        for side in 'lr':
            for f in FG:
                tf=[pose[f'{f}_mcp_flex'], pose[f'{f}_pip_flex'], pose[f'{f}_dip_flex']]
                ts=pose.get(f'{f}_spread') if spread_mode=='target' else None
                self.solve_finger(side, f, tf, ts)
            self.solve_thumb(side, dict(mcp=pose['thumb_mcp_flex'], ip=pose['thumb_ip_flex'], palmar=pose['thumb_cmc_palmar'], across=pose['thumb_cmc_across']))
            report[side]=self.measure(side)
        return report

    def bone_rotations(self):
        out={}
        for side in 'lr':
            for f in FG+['thumb']:
                for j in (1,2,3):
                    n=f'{f}_0{j}_{side}'
                    pb=self.arm.pose.bones[n]
                    q=pb.rotation_quaternion
                    e=q.to_euler('XYZ')
                    out[n]=dict(quat_xyzw=[round(q.x,6), round(q.y,6), round(q.z,6), round(q.w,6)],
                                euler_xyz_deg=[round(math.degrees(e.x),2), round(math.degrees(e.y),2), round(math.degrees(e.z),2)])
        return out
