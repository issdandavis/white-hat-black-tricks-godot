# Real growth references vs our simulation: proportion and thickness notes

Sheet: renders/real_refs_vs_simulation.png (real references on top, simulation on the BodyParts3D skeleton below).
Sources and licences: real_refs/LICENSES.md.

## Measured on our real-skeleton stages
Head is measured from the bottom of the mandible to the top of the skull; leg is measured from the top of the femur to the sole.

| stage | height | head / height | leg / height |
|---|---|---|---|
| fetus ~5 mo | 0.41 m | 0.229 | 0.305 |
| newborn | 0.50 m | 0.222 | 0.313 |
| ~9 mo | 0.67 m | 0.197 | 0.330 |
| toddler | 0.79 m | 0.183 | 0.345 |
| 4 y | 1.00 m | 0.161 | 0.384 |
| 8 y | 1.24 m | 0.139 | 0.424 |
| 13 y | 1.53 m | 0.126 | 0.463 |
| 18 y | 1.71 m | 0.118 | 0.483 |

Typical real values (standard growth references, approximate): head about 1/4 of length at birth (0.25) and about 1/7.5 to 1/8 in adults (0.125-0.133); legs (hip to sole) about 0.30 of length at birth and about 0.48 in adults.

## Where our stages differ from real growth
1. **Head size in infants.** Our newborn head is about 0.22 of height; real newborns are about 0.25. The head is a bit small, so the baby stages look slightly more adult than the museum fetal and newborn skeletons, which have very large skulls.
2. **Skull shape.** The stages use the adult skull, only scaled. Real fetal and newborn skulls have a taller, rounder braincase, a small face, no teeth, open fontanelles and separate skull bones joined by sutures. None of that is modelled.
3. **Infant pose.** Real fetal and newborn skeletons are curled, with bent knees and flexed arms. Ours stands straight with arms down at every age, because the adult mesh keeps its standing pose.
4. **Leg proportion.** The leg fraction (0.31 newborn to 0.48 adult) matches typical values well.
5. **Ribcage and pelvis.** These are the adult shapes scaled. In real infants the ribcage is more circular and barrel-shaped, and the pelvis is narrower and mostly cartilage (the hip bone is three separate parts until the teens).
6. **Bone thickness.** In the normal run, bones thicken roughly with body size. The disuse run gives visibly thinner limb bones and ribs from about 4 years on, while height stays almost the same (for example 1.71 m in both at 18). This matches the direction of real disuse and immobilisation effects (thinner cortex, less bone mass), but the amount is not calibrated to clinical data.
7. **Growth plates and ossification.** Blue markers show cartilage at long-bone ends while the simulation's cartilage fraction is high. Real infants also have unossified wrist and ankle bones, cartilaginous kneecaps, and separate epiphyses that appear and fuse on an age schedule for each bone. Ours only tints the ends of the adult bones.
8. **Old block figures.** The earlier flat figures (growth/renders/growth_stages_normal.png, growth_normal_vs_disuse.png) are kept for the plots only. The real-skeleton sheets are growth_stages_real_skeleton.png and growth_normal_vs_disuse_real_skeleton.png.
