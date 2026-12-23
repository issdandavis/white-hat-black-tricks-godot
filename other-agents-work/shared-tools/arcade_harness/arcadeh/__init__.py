"""arcade_harness: headless, seeded test harness for White Hat, Black Tricks arcade cabinets.

Bot ladder (action model) + paused-frame capture + V1-V5 vision rubric + P0-P5 promotion-gate tuning reports,
per studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md section 3. MIT licensed, 100% original.
"""
__version__ = "0.1.0"
SIM_PROTOCOL = "arcade-sim/1"
FRAMES_SCHEMA = "arcade-frames/1"
REPORT_SCHEMA = "arcade-report/1"
TICK_HZ = 60
DT = 1.0 / TICK_HZ
