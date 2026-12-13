# RSSC clean-the-room contest rules

Dec 12, 2026 · @Brian Erickson

Gathered from rssc.org (home page and the Clean the Room rules page), the RSSC meeting transcripts through Nov 14, 2026, and rssc-list mail. The Dec 12, 2026 meeting isn't captured yet.

## Date

Saturday, March 13, 2027, at the regular RSSC meeting at CSULB. rssc.org lists it as the next contest. It's a rematch of the Nov 14, 2026 contest; Feb 13 was floated in November before it moved.

## Rules

- **Task:** the robot autonomously finds three soda cans (red, green, blue) and tosses, pushes or drags each into the trash target. Any type of autonomous robot is allowed.
- **Arena:** a 6 ft x 6 ft square marked with black electrical tape on the gray hallway tile outside the meeting room, with a 2 ft clear perimeter (10 ft overall). The robot may leave the box if its routine or turning radius needs it.
- **Cans:** placed about a foot apart near the center by a non-contestant, collected in any order. RSSC supplies painted cans; bringing your own is recommended. In Nov 2026 painted cans scored the same as stock cans, and contestants could arrange the cans to suit their robot.
- **Trash target:** an 8.5 x 11 in outline on white paper in one corner, or your own real trash can (you may add reflectors, colors or QR codes to it). Lifting isn't required but earns a bonus.
- **Start:** anywhere in the room at least 2 ft from the first can; in practice robots started in the center. Positions are fixed for all entrants.
- **Time limit:** 5 minutes, or until the judges see no progress.
- **Autonomy:** must run on its own, but the brains may be off-board (desktop, cloud LLM). Bring your own hotspot or router, since CSULB guest Wi-Fi is poor. A kill switch is recommended.
- **Tape:** yellow tape was allowed in 2026 because line sensors couldn't see black tape on the gray floor. Ben proposed an all-black 6 ft square with one white sheet in a corner as the trash zone; not confirmed as the official arena.
- **Not specified:** size or weight limits, and the number of runs. In Nov 2026 at least one entrant got a retry; the Feb 2026 can-do contest allowed three tries.
- **Good faith wins:** if you're honestly attempting the rules, it'll probably count (Apr 12, 2026 meeting).

## Scoring

| Item | Website | As applied Nov 14, 2026 |
| --- | --- | --- |
| Each can in the trash | 20 | 20 |
| Signaling can colors | 10 per can | 10 flat (LED is fine, voice optional) |
| Stop and signal task complete | 10 | 10 |
| Real trash can (cans dropped in) | 20 | 20 (awarded even with one can scored) |
| Tiebreaker | fastest time | time breaks ties |

Maximum as applied in November: 100. Carl kept score on Nov 14; no scorekeeper is named for March.

## Nov 14, 2026 results

| Place | Entrant | Robot | Points |
| --- | --- | --- | --- |
| 1 | Alex | Mecanum chassis, Raspberry Pi 5 + Hailo, custom YOLO trained on cans and his basket | 80 |
| 2 | Bob | Pixy camera robot, speech chip calls colors | 70 |
| 3 | Jim | Big Orange: OAK-D, NanoOWL on Jetson Orin Nano, 5-DOF arm, GPT-4o agent | 60 |
| - | Alan | Alfie humanoid | never reached a can |
| - | Ben | Claw robot with RGB LED color sense | floor sensor confused |

## Lessons

- Lighting was the biggest problem for color cameras; Bob's Pixy confused green and blue.
- IR floor sensors struggled with the blotchy gray tile and black tape.
- Simple wheeled robots with a strong detector beat arms and humanoids in November.
- Alex trained his own YOLO on his own cans and basket; off-the-shelf models weren't precise enough.
- Alex skipped color and end-signal points; with them he'd have scored 100. Those are cheap points.
