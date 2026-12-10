# Harbor End look diagrams (original)

These diagrams are ours. They do not copy layouts or art from other games. Read them with `next_gen_look_reference.md`.

## Color roles

What each color is *for*. Accents stay loud. Walls, grass, and roads stay quieter so the town feels grounded instead of like a cartoon sitcom.

```mermaid
flowchart TD
  subgraph bases [Quiet bases]
    Walls["Walls and trim: dusty white, muted brick, siding, plaster"]
    Ground["Roads, sidewalks, grass: darker, worn, not candy-bright"]
  end
  subgraph accents [Loud accents]
    Coral["Coral #FF3D6B: rails, copings, climbable edges"]
    Gold["Gold #FFCC40: ledge ends, hero trim, some signs"]
    Neon["Neon pink / cyan / lime: shop signs and night glow only"]
  end
  subgraph light [Light]
    Day["Day: warm sun, blue sky, crisp shadows"]
    Dusk["Sunset: coral-pink sun, still cheerful"]
    Night["Night: warm windows on the street, soft moonlight, neon on signs"]
  end
  Walls --> Coral
  Ground --> Coral
  Coral --> Gold
  Neon --> Night
  Day --> Walls
  Dusk --> Coral
  Night --> Neon
```

## How a skateable edge should read

A player should be able to spot a rail or ledge from down the block, the way a runner spots a useful pipe, without turning the whole town red.

```mermaid
flowchart LR
  A["Surface: concrete, brick, or metal with wear"] --> B["Coping or rail painted coral"]
  B --> C["Gold end caps on ledges"]
  C --> D["Slight sheen: a bit shinier than the wall"]
  D --> E["Optional HarborNet glow when V is held"]
```

## Day, sunset, and night

Times follow the current clock in `godot_slice/scripts/day_night.gd`: sunrise around 6:00, full day by 7:00, sunset centered near 20:48, night after 22:00. Those are game-clock hours, not a claim about Seattle weather.

```mermaid
flowchart LR
  subgraph dayBlock [Day]
    D1["Sun color #FFF7E6"]
    D2["Sky top #4099FF"]
    D3["Fog starts far, about 140 m"]
    D4["Asphalt stays matte"]
  end
  subgraph duskBlock [Sunset]
    S1["Sun color #FF8C99"]
    S2["Horizon #FF808C"]
    S3["Keep it fun, not muddy brown"]
  end
  subgraph nightBlock [Night]
    N1["Moon #9EADFF at low energy"]
    N2["Windows #FFCC85 spill onto the sidewalk"]
    N3["Asphalt gets wetter and shinier"]
    N4["Signs and coral rails glow; street is not a purple cave"]
  end
  dayBlock --> duskBlock --> nightBlock
```
