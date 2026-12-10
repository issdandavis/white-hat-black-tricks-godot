# Diagrams for the real vs VR reference

Original diagrams only. These are ours, for *White Hat, Black Tricks*. They do not copy maps or names from *Project Zomboid*, *Sword Art Online*, *Code Lyoko*, or *Ready Player One*.

Companion to [`../real_vs_vr_world_reference.md`](../real_vs_vr_world_reference.md).

## World layout (how the places connect)

Harbor End is the nestled college town we already have. Northshore is the later skyscraper city across the water. The ferry is the first road between them.

```mermaid
flowchart LR
  subgraph town ["Harbor End (already designed)"]
    CR[Cafe Row<br/>Pixel Arcade, laundry, last bus]
    OMS[Old Mill Square]
    CH[College Hill<br/>Harbor State, Rec Center]
    LH[Larkspur Heights]
    Y[Cedar Spur Yards]
    FL[Ferry Landing<br/>Tide Clock, skyline view]
  end

  subgraph city ["Northshore (later)"]
    WF[Waterfront market]
    DT[Glass downtown<br/>parkour streets]
    TC[Tech rim / campus edge]
  end

  CR --- OMS --- CH
  OMS --- FL
  CH --- LH
  LH --- Y --- FL
  FL -->|Harbor ferry| WF
  WF --- DT --- TC
```

## How a player day should feel

The real clock keeps running during a dive. A match is a fun burst, not a second campaign that erases class, clubs, or the last bus.

```mermaid
flowchart TD
  A[Wake up in Harbor End] --> B[Class, club, job, or skate the town]
  B --> C{Want a match?}
  C -->|Quick| D[Pixel Arcade cabinet<br/>short Sightline game]
  C -->|Longer| E[Campus VR pod or apartment rig<br/>Jam or story dive]
  C -->|No| F[Stay in the real town or take the ferry]
  D --> G[Log out: credits, rank, a story flag]
  E --> G
  G --> H{Still time before 23:45?}
  H -->|Yes| B
  H -->|No| I[Last bus, night streets, sleep]
  F --> H
```

## How Sightline ties back to the hacker story

Virtual wins should matter on campus without copying “die in the game, die in real life,” and without any real-world exploit.

```mermaid
flowchart LR
  subgraph real [Real world]
    Arcade[Pixel Arcade / VR lab]
    Club[Campus club standing]
    Story[Sandbox HarborNet plot]
  end

  subgraph vr [Sightline]
    Match[Team match or Jam]
    Node[Optional node-hack objective]
  end

  Arcade --> Match
  Match -->|credits, cosmetics, rivals| Club
  Node -->|sandbox intel only| Story
  Story -->|a reason to dive| Arcade
```
