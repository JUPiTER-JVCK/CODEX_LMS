# Outline: Hardware (for Gotti)

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

This file is an **outline only**. Gotti writes the chapter text in `chapters/ch_found_04_hardware.py`. Agents must not fill, merge or remove that placeholder. British spelling throughout.

Chapter identity (already fixed): ID `hardware`, title **Hardware**, subtitle **The physical parts of a computer.** Current `needs`: `#machine`. Position: between `#machine` and `#os-internals` (Part 5, Hardware and Operating Systems).

---

## Purpose of this chapter in the book

`#machine` builds a processor **as an idea** from NAND gates up to caches and an SSD model. `#os-internals` begins with “many programs share one machine” and explains scheduling, virtual memory and the kernel. The missing step is the **physical computer**: what you could touch in a desktop, laptop or rack, how parts connect, and how firmware hands control to the OS — without repeating gate-level design, sysctl tours, or attack narratives.

Success looks like a reader who can open a case (or a specifications sheet) and name what each major component does, how it relates to the abstractions in `#machine` and `#os-internals`, and where to read next for buses, security and radio hardware.

---

## Goals (proposed for Gotti to adopt or edit)

After this chapter the reader can:

- Name the main parts of a typical computer (board, processor package, RAM modules, storage, power, cooling, firmware store) and say what each contributes to running programs.
- Relate **physical** memory and **physical** cores to what `#machine` and `#os-internals` already model (addresses, caches, scheduling).
- Read a basic hardware specification (memory capacity, storage type, network interface) and connect it to performance bottlenecks the book already measures (latency ladder in `#computers/hardware`, load and memory pressure in `#os-internals`).
- Describe how power and thermals limit sustained performance, in plain language, without a soldering or purchasing guide.
- Point to the correct later chapters for boot security, USB/driver stacks, and pin-level buses — without teaching those topics here.

---

## Position in the book

| Item | Value |
| --- | --- |
| Part | 5, Hardware and Operating Systems (`found`) |
| Order | After `#machine` (ch 33), before `#os-internals` (ch 35) — already in `data/placements.json` |
| `needs` | Keep `#machine` minimum; Gotti may add one of `#computers` or `#system` if the opening assumes them |
| Next chapter | `#os-internals` (already linked from placeholder `next` section) |
| Later related | `#hw-embedded` (after this chapter, pin buses — **do not pre-empt**), `#hack-physical` (firmware/boot attacks), `#rfdev-stack` (USB enumeration) |

```text
machine → hardware → os-internals → …
              ↓
        (later) hw-embedded
```

---

## Prerequisites

Readers should have completed `#machine` (and its `needs`: `#computers`, `#py-basics`, `#py-data`). Optional early readers from Welcome are mentioned in `docs/restructure/PLAN.md` if the chapter needs no Python.

---

## Already covered elsewhere (link, do not repeat)

From `docs/restructure/PLAN.md`, “When Gotti fills the Hardware chapter”:

| Chapter | Topic already taught |
| --- | --- |
| `#computers/hardware` | First look at CPU, memory, storage; latency ladder; `sysctl` read-only snapshot |
| `#machine` | Gates, processor cycle, buses **as logic**, caches, DRAM/SSD/GPU **models**, interrupts/DMA conceptually |
| `#system` | Commands that show what is inside a Mac (`system_profiler`, power, storage) |
| `#hack-physical` | Firmware, Secure Boot, boot process **from a security angle** |
| `#rfdev-stack` | USB recognition and driver loading |

From `docs/expand/research/hw-embedded.md` — **reserve for `hw-embedded`**, not here:

- Pin voltage, UART/I²C/SPI/JTAG/SWD, logic analyser captures, `sigrok-cli`.
- GPIO detail beyond a single forward link to `#rfdev-nrf`.
- Do not edit the placeholder text to teach buses; the embedded chapter follows after `#hardware`.

---

## Suggested sections for Gotti

Section IDs are suggestions for when the chapter is shaped in Phase 4; Gotti may rename, merge or drop them.

### 1. Opening: from diagram to metal (`opening`)

- Bridge from `#machine`’s closing (“built a computer as an idea”) to a photograph or diagram of a real board.
- One paragraph: models in the last chapter; this chapter names the boxes they live in.

### 2. The chassis and the motherboard (`board`)

- Form factors (tower, laptop, SOM/rack unit) at overview level.
- Motherboard: CPU socket or package, RAM slots, storage connectors, expansion slots, firmware chip.
- **No** pinout tables.

### 3. Processor and memory modules (`cpu-ram`)

- CPU package, cores, threads versus `#os-internals` scheduling (link).
- RAM modules, capacity, channels; relation to `#machine/lab-dram` and cache — link, do not rederive DRAM.
- ECC mentioned in one sentence for servers.

### 4. Storage devices (`storage`)

- SSD versus hard drive physically; NVMe versus SATA as labels; link `#machine/ssd` for wear and FTL **model**.
- Apple Silicon unified memory / soldered storage note for Mac readers.

### 5. Power and cooling (`power`)

- PSU role, wattage headroom, 12 V rails at high level.
- Why laptops throttle: heat, fans, `#system` tools optional link (`pmset`, Activity Monitor) without duplicating `#system` tours.

### 6. Input, output and human interfaces (`io`)

- Display pipeline, keyboard, trackpad, network interface card or Wi‑Fi module as **components**, not protocols (networking starts in `#networks`).
- GPU as accelerator: link `#machine/gpu`.

### 7. Firmware and the first instructions (`firmware`)

- UEFI/BIOS, ESP, handoff to bootloader — **conceptual**.
- Link `#hack-physical` for security; do not teach attacks.

### 8. Expansion and buses at the back panel (`expansion`)

- PCIe slots, USB ports, Thunderbolt as “fast tunnel for PCIe/display” — one paragraph each.
- **Stop before** UART/SPI teaching (`#hw-embedded`).

### 9. Reading a specification sheet (`specs`)

- Worked example: laptop or mini-PC spec → map lines to sections above.
- Optional terminal: read-only commands already in `#computers` / `#system` (link cards).

### 10. Common mistakes (`common-mistakes`)

- Confusing RAM with storage; cores with programs; marketing GHz with wall-clock on real workloads.

### 11. Practice (`practice`)

Gotti or a later pass may add exercises; placeholder targets for expand practice culture:

| Proposed ID | Kind | Idea |
| --- | --- | --- |
| `hw-ex-spec` | Exercise (think) | Match spec lines to components |
| `hw-ex-bottleneck` | Exercise (think) | Given RAM size and workload, guess binding resource |
| `hw-check` | Checkpoint | CPU vs RAM vs disk roles |

Verify IDs against baseline before use (`hw-ex-*` not heavily used elsewhere).

### 12. See it for real (`real`)

- Safe actions only: `system_profiler SPHardwareDataType`, `SPMemoryDataType`, `SPStorageDataType` — link `#system` for full tour.

### 13. Key terms and what comes next (`glossary-and-next-steps`)

- Terms: motherboard, DIMM, NVMe, UEFI, thermal throttling, expansion slot.
- Next: `#os-internals` (already in placeholder).

---

## Labs (optional proposals)

Gotti decides whether labs fit. If included, prefer **in-page** widgets or photos with labels, not new Apex duplicates of `#machine` labs.

| Proposed lab ID | Idea |
| --- | --- |
| `lab-hw-board` | Label diagram: drag names to CPU, RAM, SSD, PCIe |
| `lab-hw-spec` | Interactive spec sheet with hover explanations |

Do not register labs that repeat `#computers/lab-latencyladder` or `#machine/lab-dram`.

---

## Practice

Until Gotti writes prose, practice is **proposed** only:

- At least three items if the chapter measures ≥45 minutes with formula.
- Prefer thinking exercises and checkpoint over Python (chapter may have no runnable code).

---

## Time and level

- **Level:** `core` (already set on placeholder).
- **Time:** Gotti sets measured minutes. If text exceeds **180 minutes**, `docs/restructure/PLAN.md` asks for a split proposal (Part 5 has room for more chapters).
- If the chapter needs **no Python**, Welcome may recommend it early after Part 2 (per restructure plan).

---

## Sources (for Gotti and later editors)

- Apple Silicon overview materials and `system_profiler` output structure (verify on current macOS).
- [PC Guides / reputable teardown articles](https://en.wikipedia.org/wiki/Motherboard) — only for terminology cross-check; prefer primary photos Gotti supplies.
- `#machine`, `#computers/hardware`, `#system` — internal consistency.
- OSTEP “Operating Systems” hardware context chapter (optional bibliography link).

---

## Overlap and coordination

| Risk | Mitigation |
| --- | --- |
| Re-teaching CPU/cache/SSD | Link `#machine` sections by name |
| Re-teaching `sysctl` / profiler | Link `#computers`, `#system` |
| Embedded buses | Defer to `#hw-embedded`; one sentence “pins and serial buses” → link |
| Boot attacks | Defer to `#hack-physical` |
| USB driver stack | Defer to `#rfdev-stack` |
| Placeholder | Do not replace “This chapter is being written” until Gotti’s text is ready |

---

## Open questions for Gotti

1. **Audience photo:** Apple Silicon laptop only, or also generic PC board for comparison?
2. **Labs:** Any appetite for Apex/widgets, or prose + `#system` “See it for real” only?
3. **Practice IDs:** Approve `hw-ex-spec`, `hw-ex-bottleneck`, `hw-check` or prefer different prefix?
4. **Split:** If firmware + storage + board each grow large, split into `hardware` + a second Part 5 chapter?
5. **Opening picture:** Commission diagram that bridges `#machine` art style to physical photo?

---

## Proposed new IDs (practice and labs only; chapter ID exists)

| ID | Status |
| --- | --- |
| `hardware` | Chapter — exists (placeholder) |
| `hw-ex-spec` | Exercise — proposed |
| `hw-ex-bottleneck` | Exercise — proposed |
| `hw-check` | Checkpoint — proposed |
| `lab-hw-board` | Lab — proposed, optional |
| `lab-hw-spec` | Lab — proposed, optional |

Section IDs proposed: `opening`, `board`, `cpu-ram`, `storage`, `power`, `io`, `firmware`, `expansion`, `specs`, `common-mistakes`, `practice`, `real`, `glossary-and-next-steps` (note: placeholder currently uses `next` — lead may add redirect if Gotti keeps `glossary-and-next-steps` pattern from STYLE.md).