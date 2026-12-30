# Pocket

The whole app on one page. You start in the library, open a lesson or a song to practise it, and Drum Hero, the coach and the kit open from there. A box with ⤢ opens a diagram of its own.

```mermaid
flowchart LR
  Welcome[First start] -.->|the first time| Library[Library]
  Library -->|on a phone| Phone[On a phone]
  Library -.->|on opening, or back after half an hour| Back[Welcome back bubble]
  Back -->|Carry on| Practice[Practice screen]
  Library -->|a lesson or a song| Practice
  Library -->|Drum Hero| Hero[Drum Hero]
  Practice -->|Learn with the coach| Coach[Learn with the coach]
  Hero -->|Learn it with the coach| Coach
  Practice -->|the kit button| Kit[Electronic kit]
  Hero -->|Connect kit| Kit
  Practice -->|the sliders| Settings[Settings sheet]
  Practice -.->|keeps| Saved[Kept on this device]
  Saved -.->|Carry on, your practice| Library
```

![Home, with Carry on and your practice](../pictures/home.jpg)
