# Build plan: Docker in Depth

This plan is for chapter `docker`. It is a build plan, not chapter prose. Gotti approved it on 26 December 2026, with the changes in that approval. The chapter may now be built from this plan.

Brief: `docs/expand/research/docker.md`. Checks: `docs/expand/research/docker-checks.py`. The brief is unverified. Every claim below was rechecked against a source, a repository file, or a run that this plan names. Commands that were not run are marked **NOT RUN**. Do not invent command output.

The plan uses British spelling. Code, commands, product names and interface labels stay as they are.

## Identity

| Item | Value |
| --- | --- |
| ID | `docker` |
| Title | Docker in Depth |
| Part | Servers and Cloud (`srv`) |
| Place | After `#containers`, before `#cloud` |
| Kind | New chapter |
| Proposed file number | `0775`, between `0770` (`containers`) and `0780` (`cloud`). The lead chooses the number when placing the chapter. |
| Level | intermediate |
| Planned time | 175 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 90 minutes, stated on the project. Not in the 170. |

`needs`, at most three: `#containers`, `#servers`, `#files`. Decided in the brief.

`#ports` and `#http` are links, not `needs` slots.

The command card already named `docker` keeps the card ID `cmd-docker`. The chapter ID `docker` is new. No existing chapter, heading, lab, exercise, checkpoint or project ID is reused. A search of the checkout on 26 December 2026 found no ID `docker` and no ID beginning `dock-` or `lab-dock`.

The lead updates the Next link of `#containers`, which now names `#cloud`, so that it names `#docker`. The chapter’s own Next link names `#cloud`. The opening of `#cloud` currently starts from `#containers`. In the same change, that opening names `#docker` as the chapter just read, and still links `#containers` for the first image.

Current curriculum numbers, from `dist/toc.json` on this checkout: `#containers` is 081, `#cloud` is 082. The brief’s “currently chapter 079” and “080” are out of date. The live number of `docker` is chosen by the lead when the chapter is placed.

## What the reader can do

- Read an image name as registry, repository and tag, and pin a digest when the bytes must not change.
- Choose a base: full, slim, Alpine, distroless, or a hardened image, and say what each costs in size, C library, wheels and a missing shell.
- Write a Dockerfile a careful colleague would accept: trusted base, `.dockerignore`, cache-friendly order, non-root user, exec-form start command, no secrets in layers, in `ARG`, or in `ENV`.
- Say why `docker stop` can still take about ten seconds after the start command is in exec form: PID 1 ignores `SIGTERM` unless the program handles it, or an init such as `--init` receives the signal.
- Predict which layers rebuild after a change, and say why a later `RUN rm` does not remove a secret from an earlier layer.
- Split a build into stages so the shipped image holds the artefact and not the compiler.
- Say that a `linux/amd64` image on Apple silicon always needs emulation, including a script, because the interpreter in that image is itself amd64.
- Choose a named volume, a bind mount or a tmpfs, and say what each does on a Mac where the engine lives in a Linux virtual machine.
- Put two services on a user-defined network, reach them by name, and publish a port only on `127.0.0.1` when that is what is meant.
- Write a Compose file with `docker compose` that waits for health, keeps data in a volume, and never puts a password in the image.
- Run a local registry as `registry:3` on host port 5001, because TCP 5000 on macOS is AirPlay.
- Install Trivy from the official Homebrew formula, or from a pinned release with checksum and sigstore check, scan only an image the reader built or the book shipped, and say why a clean scan is not a configuration review.
- Run with less privilege: treat the Docker socket as root on the engine, and use `--cap-drop`, `--read-only` and `no-new-privileges`.
- See disk use with `docker system df`, say what each prune deletes, and choose a restart policy.
- Debug a stopped or unreachable container with `ps`, `logs`, `inspect`, `exec`, `history` and `stats`.

The taught path in the page needs no Docker. See it for real assumes a runtime. The project has a full offline route.

## What this chapter does not do

- `#containers` stays the home of namespaces, cgroups, Kubernetes and Apple `container`. Link those sections. Do not reteach them. At most two sentences and a link.
- Do not blame the ten-second stop of `labapi` on shell form. `#containers` already uses exec form, `CMD ["python", "api_server.py"]`, and already says the wait happens because `api_server.py` does not handle the stop signal. This chapter explains PID 1. It does not retell the wait as a missing pair of brackets.
- Not a cloud chapter. No paid account and no deploy. `#cloud` keeps the deploy step.
- Not Ethical Hacking. Scanning stays on images the reader builds or the book ships.
- Do not mount the Docker socket into a container, and do not copy the run reference’s read-only example that mounts the socket.
- Do not teach host networking. Do not teach the old `docker-compose` binary. Do not ship image tarballs.
- Do not install, or tell the reader to install, Trivy 0.69.4, 0.69.5 or 0.69.6, or an unpinned `latest` from a channel the reader cannot identify.
- Do not rewrite `labs/containers/hello`. Reuse `hello:1` as the known-good image. `hello/app.py` already handles `SIGTERM`. `labapi` does not.
- Do not edit `#cloud`, `#containers` or `#hack-rules` while this plan is waiting. Those edits belong in the same change that adds the chapter.

## Sections

Heading IDs are proposed. They stay as written only after Gotti approves this plan. Shared IDs such as `practice`, `reference`, `real` and `glossary-and-next-steps` are the book’s usual section IDs, scoped by the chapter.

| Section ID | Heading | Labs | Words | Code lines | Runnables | Labs n | Minutes |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `opening` | A crate that is large, slow and still running as root | | 400 | 0 | 0 | 0 | 2.000 |
| `names` | Image names, tags and digests | `lab-dock-digest` | 850 | 8 | 1 | 1 | 11.083 |
| `dockerfiles` | Dockerfiles, stop signals and ARG | `lab-dock-order`, `lab-dock-stop` | 1,500 | 16 | 1 | 2 | 20.667 |
| `bases` | Choosing a base image | | 850 | 6 | 0 | 0 | 5.250 |
| `layers` | Layers and the build cache | `lab-dock-cache` | 750 | 10 | 1 | 1 | 10.917 |
| `stages` | Multi-stage builds and platforms | `lab-dock-stage` | 750 | 12 | 0 | 1 | 10.750 |
| `volumes` | Volumes, bind mounts and tmpfs | `lab-dock-volume` | 650 | 6 | 0 | 1 | 9.250 |
| `networks` | Names and published ports | `lab-dock-net` | 750 | 6 | 1 | 1 | 10.250 |
| `compose` | Compose with docker compose | `lab-dock-compose` | 650 | 10 | 0 | 1 | 9.917 |
| `registries` | Registries | | 550 | 4 | 0 | 0 | 3.417 |
| `scanning` | Scanning an image you built | `lab-dock-scan` | 950 | 4 | 0 | 1 | 10.417 |
| `privilege` | Running with less privilege | | 650 | 6 | 0 | 0 | 4.250 |
| `debug` | Debugging a container | | 450 | 4 | 0 | 0 | 2.917 |
| `upkeep` | Disk, prune and restart | | 450 | 4 | 0 | 0 | 2.917 |
| `mistakes` | Common mistakes, In short, See it for real, terms | | 350 | 0 | 0 | 0 | 1.750 |
| `practice` | Practice | | 450 | 0 | 0 | 0 | 2.250 |
| Practice items | Two Python, five thinking, eight questions | | | | | | 57.000 |
| **Sum** | | **9 labs** | **11,000** | **96** | **4** | **9** | **175.002** |

The 0.002 is rounding of the repeating sixths. The unrounded formula total is 175. The ninth lab is `lab-dock-stop`.

Chapter shape: title, subtitle, time, level. After this chapter you can. Before this chapter. Opening situation. Sections. Common mistakes. In short. Practice. Command reference. See it for real. Key terms and what comes next. The last paragraph links to `#cloud`. Sources and “read on” dates sit in one place at the end of the chapter.

Command cards, pictures and the project count 0. The 96 lines do not include command cards.

The brief’s mix was 170 with eight labs. Moving the stop scenarios into `lab-dock-stop` adds 5 minutes, so the plan is 175. Recount after the text exists. If the finished chapter leaves 160–180, propose a split. Do not buy minutes with a second cache exercise.

## Time arithmetic

Formula in `tools/restructure.py`: minutes = words / 200 + code lines / 6 + 0.5 per runnable + 12 per Python or JavaScript exercise + 5 per terminal or thinking exercise + 1 per checkpoint question + 5 per lab. Command cards, pictures and the project count 0. `poster` counts 1. This chapter has no poster.

| Item | Count | Arithmetic | Minutes |
| --- | ---: | --- | ---: |
| Prose | 11,000 words | 11,000 / 200 | 55 |
| Code | 96 lines | 96 / 6 | 16 |
| Runnable examples | 4 | 4 × 0.5 | 2 |
| Labs | 9 | 9 × 5 | 45 |
| Python exercises | 2 | 2 × 12 | 24 |
| Terminal or thinking | 5 | 5 × 5 | 25 |
| Checkpoint questions | 8 | 8 × 1 | 8 |
| Command cards, pictures, project | | | 0 |
| **Total** | | **55 + 16 + 2 + 45 + 24 + 25 + 8** | **175** |

Word check: 400+850+1500+850+750+750+650+750+650+550+950+650+450+450+350+450 = 11,000.

Line check: 8+16+6+10+12+6+6+10+4+4+6+4+4 = 96.

`study_times` rounds to the nearest five. 175 is already a multiple of five.

The cache rule is taught in `layers`, practised in `lab-dock-cache` and in the runnable model, and tested once, in `dock-ex-rebuilds`. It is not a checkpoint question and not a terminal exercise. Do not add a second cache lab. `#containers` already has the OverlayFS lab, a Python cache model, and a checkpoint on copying `requirements.txt` first. Link that. Do not set leftover secrets as a fresh exercise.

## Practice

| ID | Kind |
| --- | --- |
| `dock-ex-rebuilds` | Python: `rebuilds` across stages |
| `dock-ex-publish` | Python: `who_can_reach` |
| `dock-ex-stop` | Thinking: why the stop still waits |
| `dock-ex-debug` | Thinking: logs or ports |
| `dock-ex-base` | Thinking: which base |
| `dock-ex-socket` | Thinking: socket and read-only |
| `dock-ex-prune` | Thinking: what prune deletes |
| `dock-check` | Checkpoint, eight questions |
| `dock-project` | Project: Why is this image huge, slow to build and running as root? |

Each exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

### Python exercise A — `dock-ex-rebuilds`

Keep the brief’s task and checks. An instruction is `("RUN", text)` or `("COPYFROM", stage_name)`. `rebuilds(stages, stage_index, instr_index, copied_changed)` returns the pairs that run on the second build.

- Inside the changed stage, the changed instruction and every later instruction run.
- A later stage that never copies from the changed stage adds nothing.
- A later stage that copies from the changed stage keeps every instruction before the first such `COPYFROM`.
- If `copied_changed` is true, that `COPYFROM` and every later instruction in that stage run.
- If `copied_changed` is false, the exercise treats the `COPYFROM` as cached.

The starter that dirties a whole later stage fails. The starter that returns only the earlier suffix fails. `docker-checks.py` already proves those three cases. The chapter’s `blocks.py` run must do the same.

This exercise is a teaching model. The 26 December 2026 fetch of the cache-invalidation page says `COPY` is keyed on file metadata, and that modification time is ignored. It does not print the brief’s `COPY --from` rule. The chapter must not print CACHED or RUN lines from a multi-stage rebuild until the capture in this plan has recorded them.

### Python exercise B — `dock-ex-publish`

`who_can_reach(publish)` returns `"nobody outside the container network"`, `"this Mac only"`, or `"any host that can route to this Mac"` for `None`, `"8080:80"`, or `"127.0.0.1:8080:80"`. The starter that returns `"this Mac only"` for every non-`None` string fails. Source: the port-publishing page, fetched 26 December 2026: `-p 8080:80` maps to any address on the host; `127.0.0.1` keeps the publish on the Docker host.

### Thinking exercises

Keep the brief’s five tasks and answers.

1. `dock-ex-stop`. `labapi` uses exec form and still waits. PID 1 ignores `SIGTERM` unless the program handles it. Two repairs: a handler in the server, or `--init`. Handling the signal is the repair that can also finish work cleanly. Accepted answers name PID 1 or process 1, and either “does not handle SIGTERM” or “ignores the stop signal”. A reply that says the wait happens because the command was written without brackets is wrong. The wrong-answer message says: look at the Dockerfile in `#containers`; the brackets are already there.
2. `dock-ex-debug`. `docker ps` shows the container up, but `curl http://127.0.0.1:8080` fails. Two commands: `docker logs`, and `docker inspect` of the port bindings, or the PORTS column of `docker ps`. Accept `logs` and `inspect`, and accept “ports column”. The commands themselves stay **NOT RUN** until the capture.
3. `dock-ex-base`. A package with manylinux wheels and no musl wheel. Alpine uses musl. `python:3.13-slim` is the better first correction. Accept `slim` and `python:3.13-slim`. Distroless may be named as a later final stage.
4. `dock-ex-socket`. Read-only does not make a socket mount safe. Safer flags include `--cap-drop ALL` and `--security-opt no-new-privileges=true`, plus a non-root user. Accept `cap-drop` and `no-new-privileges` without the leading dashes.
5. `dock-ex-prune`. `docker system prune` removes the stopped container and the dangling image. The unused named volume stays. The unused tagged image stays unless `-a` is added. Named unused volumes need `docker volume prune --all`. Accept “named volume stays” and “tagged image stays”.

### Checkpoint `dock-check`

Eight questions, the brief’s questions, with these planned answers:

1. Pull by digest. Tags move.
2. `RUN` runs at build time.
3. `docker stop` sends `SIGTERM`, waits the grace period, then sends `SIGKILL`. Exec form did not make the stop prompt, because PID 1 ignores a signal it does not handle. This is the `labapi` case. A wrong choice that blames missing brackets is refused.
4. The token is not safe. It can appear in `docker history`, and in max-mode provenance. Use a secret mount.
5. Inside `web`, `localhost:5432` goes to `web`. Link `#containers`.
6. `ports: ["5432:5432"]` can be tried by any host that can reach this Mac, unless a firewall stops them.
7. On a Mac, publish a local registry as `5001:5000` because TCP 5000 is AirPlay. The registry still listens on 5000 inside the container.
8. No. A scan is a package snapshot. The socket is control of the engine.

No checkpoint question is the cache rule.

## Labs

Nine labs. Each works offline in the page. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value. Each shows the evidence and hides only the answer. Text outside a lab stays visible. The Check result sits directly under the button and is on screen after Check. A wrong answer says which box is wrong and where to look. Letter case is ignored unless a box is a path or a digest that the evidence itself prints in one case. Common names and paths are accepted as listed. Keyboard, one column near 390 px, light and dark, state not by colour alone, step buttons when motion is reduced. Each lab shows once that it is a simplified model. In-page labs do not talk to a daemon. Teaching units, short digest labels and stop results are the documented rule or the brief’s model, not a timed run.

`python3.12 docs/expand/research/docker-checks.py` proves the brief’s rules. It does not test a finished widget. After the chapter exists, `test/docker.py` proves the nine labs in the page. No lab box is answered by copying a line already on screen.

### Lab 1 — `lab-dock-digest` — Name, tag and digest

- **Evidence the reader sees.** Two columns: what was asked, and what was got. A host selector, `arm64` or `amd64`. A pull by tag or by digest. A toggle “the publisher moved the tag”. `hello:1` is digest `D1` on arm64 before the move, and `D2` after it. `legacy:1` is amd64 only, and its command is a script. After a moved tag, a warning is on screen. When the image has no variant for the host, the lab marks “needs emulation”, including when the command is a script. Digests here are short labels. The lab says that a real digest hashes the manifest.
- **Question.** The digest column is evidence. Ask what the reader should pull after the tag has moved, and why the tag is not enough. Ask what the arm64 host must do with `legacy:1`. These are choices. The digest label `D1` may stay a typed short value.
- **Choices, what to pull.** Correct: pull the digest recorded before the move. Wrong: pull `hello:1` again. Message: “A tag can move. Use the digest from before the move.” Wrong: pull `latest`. Message: “`latest` is another tag. It can move as well.”
- **Choices, why the tag is not enough.** Correct: a tag can move to a different digest. Wrong: the digest column is only a label and the tag is the image. Message: “The digest names the bytes. The tag does not.” Wrong: the warning means the image was deleted. Message: “The moved-tag warning says the bytes behind the tag changed.”
- **Choices, `legacy:1` on arm64.** Correct: it needs emulation, even though the command is a script. Wrong: a script runs natively on any host. Message: “The interpreter inside an amd64 image is amd64.” Wrong: the pull fails, so there is nothing to run. Message: “The lab marks needs emulation. It does not mark the pull as failed.”

### Lab 2 — `lab-dock-order` — Dockerfile order, context and base

- **Evidence the reader sees.** The Dockerfile built from ordered cards. Context size in teaching units. A mark if `.env` is in the context. A one-line trade-off for the chosen base: full, slim, Alpine or distroless. Context starts at 40 units. `.git` is 30. `.env` is 1 and is a secret. Full adds 30 teaching units, slim 10, Alpine 4, distroless 2. These units are not megabytes. Alpine plus a compiled dependency shows that a compiler may be needed and a musl wheel may be missing. Distroless rejects a shell-form `CMD`. Move up and Move down work as well as drag.
- **Answer.** The careful result ignores `.git` and `.env`, uses a slim base, copies the lock file before the source, and starts with exec form. Careful context with `.env` present and ignored, slim base: context 9, no secret, added 10.
- **Wrong-answer messages.** If `.env` is still in the context: “That box is the ignore list. Look at the secret mark. `.env` is still in the context.” If distroless is paired with shell-form `CMD`: “That box is the start command. Distroless has no shell. Look at the start-command line.” If the reader treats teaching units as megabytes: “That box is the size. These units are a model. Look at the note under the size.”
- **Accepted answers.** Base names `slim`, `python slim`, `python:3.13-slim`. Ignore paths `.env`, `./.env`, `.env*`. Start command `exec`, `exec form`, `JSON`, `CMD ["python", "app.py"]`. Case is ignored for the base and the form. Paths are accepted with or without `./`.

### Lab 3 — `lab-dock-cache` — Cache invalidation

- **Evidence the reader sees.** Each instruction marked CACHED or RUN. Teaching seconds. Careful order copies requirements, installs, then copies the app. Costs: `FROM` 0, `COPY` 1, `RUN pip` 40, `COPY app` 1, `CMD` 0. A cache mount makes a re-run install cost 8 instead of 40. Seconds are teaching weights.
- **Answer.** Careful order, then a change to `app.py`, no cache mount: the first three steps stay CACHED, the app copy and `CMD` RUN, teaching seconds 1. Careless order, then the same change, reruns the install.
- **Wrong-answer messages.** If the reader says a later `RUN` is cached after an earlier change: “That box is the first changed step. Look at the CACHED and RUN marks from that step onward.” If the reader treats 40 as a measured second: “That box is the time. The seconds are teaching weights. Look at the model note.”
- **Accepted answers.** `1`, `1 second`, `one`. Marks `CACHED` and `cached`. Step names `COPY app`, `COPY app.py`, `copy the app`. Case is ignored.

### Lab 4 — `lab-dock-stage` — Multi-stage size and platform

- **Evidence the reader sees.** A slider from binary only, to binary and sources, to the whole build tree. Teaching sizes 52, 120 and 840, labelled as a model. Host architecture against image architecture. A toggle “the image command is a Python script”. The platform line reads “runs natively” or “needs emulation”. The script toggle does not clear emulation. No timings.
- **Question.** The sizes are already on the cards. Ask what the small image left out, and what to do when the image architecture does not match the host. These are choices. A teaching size may stay a typed number.
- **Choices, what the small image left out.** Correct: the compiler and the sources. Wrong: nothing, because 52 is smaller than 840. Message: “The size is already on the card. Say what the small image left out.” Wrong: the binary, and it kept the compiler. Message: “The small image holds the binary. The compiler and the sources stay in the build stage.”
- **Choices, architecture mismatch.** Correct: run it under emulation. A script does not skip that. Wrong: a Python script skips emulation. Message: “The script toggle does not change the architecture line.” Wrong: rebuild the host to match the image. Message: “The host stays as it is. The image architecture is the mismatch.”

### Lab 5 — `lab-dock-volume` — Volume, bind and tmpfs

- **Evidence the reader sees.** Image files, the mount, and a Mac folder. After the container is removed, a named volume still has the row; tmpfs and the writable layer do not; the bind folder does. A bind hides files that were already at the mount path. Mac plus bind plus a database shows a qualitative note: prefer a volume. No real filesystem, and no slowdown number.
- **Answer.** A row stored on the writable layer is gone after remove. A named volume keeps the row. tmpfs loses it. A bind keeps it in the host folder.
- **Wrong-answer messages.** If the reader stores the table on the writable layer: “That box is the store. Look at the mount after Remove. The writable layer went with the container.” If the reader says a bind is the right home for a database on a Mac: “That box is the mount type. Look at the Mac note. The write crosses into the Linux virtual machine.”
- **Accepted answers.** `named volume`, `volume`, `named`. `writable layer`, `container layer`. `bind`, `bind mount`. `tmpfs`. Paths `/data` and `data` if the lab prints that mount path. Case is ignored for the mount names.

### Lab 6 — `lab-dock-net` — Names and published ports

- **Evidence the reader sees.** Client: Mac browser, `web`, or `db`. Target string. Compose DNS on or off. Publish address. Registry publish `5000:5000` or `127.0.0.1:5001:5000`. Result: success, or a named failure: refused on loopback, name not found, published on all interfaces, host port 5000 held by AirPlay. The AirPlay rule is a model of the macOS conflict, not a live port check. `#containers/bridgenet` remains the packet lab. Do not teach a loopback bind on the Mac as a wall. Errata E295 stays limited to Docker Desktop, and Docker was not run for that erratum.
- **Answer.** From `web`, `db:5432` works only when DNS is on. From `web`, `localhost:5432` is refused on loopback. Registry publish on host port 5000 fails in this lab. `127.0.0.1:5001:5000` succeeds.
- **Wrong-answer messages.** If `web` uses `localhost:5432`: “That box is the target. Inside `web`, localhost is `web`. Look at the service name.” If the registry is published on host port 5000: “That box is the host port. Look at the AirPlay line. Use 5001 on the Mac. The container still listens on 5000.”
- **Accepted answers.** `db:5432`, `db`, `the db service`. `localhost:5432`, `127.0.0.1:5432`, `localhost`. Publish strings `127.0.0.1:5001:5000`, `5001:5000` when the lab’s loopback box is already set. `5000` as the wrong host port. Case is ignored for service names. Paths are not part of this lab.

### Lab 7 — `lab-dock-compose` — Compose health and secrets

- **Evidence the reader sees.** A timeline. An inspect sketch showing either the password in the environment or `/run/secrets/db_password`. Volume kept or gone after `down` or `down -v`. `db` is healthy at step 3. Short `depends_on` starts `web` at step 2 and the first connect fails. `service_healthy` starts `web` at step 4. Health is a timer, not `pg_isready`. Command language in the lab is `docker compose`.
- **Answer.** Wait for `service_healthy`. Keep the password in a secret file. `docker compose down` keeps the volume. `docker compose down -v` deletes it.
- **Wrong-answer messages.** If the reader uses short `depends_on` with a slow database: “That box is depends_on. Look at the timeline. The web service started before the database was healthy.” If the password is in `environment`: “That box is the secret. Look at the inspect sketch. The password is in the container environment.”
- **Accepted answers.** `service_healthy`, `healthy`, `wait for health`. `secret`, `secret file`, `/run/secrets/db_password`, `run/secrets/db_password`. `down` keeps the volume. `down -v` and `down --volumes` delete it. Case is ignored. The path is accepted with or without the leading slash.

### Lab 8 — `lab-dock-scan` — Read a scan

- **Evidence the reader sees.** Image `fat-root` or `hello:1`. A severity filter. A toggle “also check USER and ports”. Fixture findings labelled `FIXTURE-`, not real CVE numbers. Fat image: two base findings, one old library, USER root, port on `0.0.0.0`. `hello:1`: fewer findings, USER 10001, publish on `127.0.0.1`. A version list marks 0.69.4, 0.69.5 and 0.69.6 as unsafe, and shows v0.77.0 as the release recorded on 25 December 2026 and rechecked on 26 December 2026. The lab does not simulate the Trivy payload.
- **Question.** The finding list and the USER line are on screen. Ask whether the fat image is safe to ship, and what to check next. Those are choices. The scanner version may stay a typed short value.
- **Choices, safe to ship.** Correct: no. It runs as root and publishes the port on every interface. Wrong: yes, because the finding count is the whole review. Message: “A scan is not a configuration review. Look at USER and the published port.” Wrong: yes, if the reader copies `USER root` and stops. Message: “The card already shows the user. Say whether the image is safe to ship.”
- **Choices, what to check next.** Correct: USER and the published port. Wrong: only the severity filter. Message: “The filter hides findings. It does not show who the process runs as.” Wrong: install 0.69.4, 0.69.5 or 0.69.6. Message: “Those three scanner versions are unsafe.”
- **Accepted typed values.** `0.77.0`, `v0.77.0`. Unsafe versions with or without the `v` prefix fail.

### Lab 9 — `lab-dock-stop` — The stop that still waits

- **Evidence the reader sees.** Four stop scenarios: shell form, exec form with no `SIGTERM` handler, exec form with a handler, exec form with `--init`. The Dockerfile line for each start command. Stop results are the documented rule, not a timed run. This lab sits in the `dockerfiles` section.
- **Question.** The scenario card already names the form. Ask why `labapi` still waits when the start command is already exec form, and what the reader should change. These are choices.
- **Choices, why it waits.** Correct: PID 1 ignores `SIGTERM` unless the program handles it. Wrong: exec form still starts a shell, so the signal never arrives. Message: “Look at the scenario with exec form and no handler. The brackets are already there.” Wrong: `docker stop` always waits ten seconds, even when the program handles the signal. Message: “The handler scenario is the one that can stop without that wait.”
- **Choices, what to change.** Correct: add a `SIGTERM` handler, or run with `--init`. Wrong: change only the start command to exec form. Message: “The card already names exec form. The wait is still there.” Wrong: copy the scenario name and stop. Message: “The card already names the form. Say what to change.”

## Project

**Title.** Why is this image huge, slow to build and running as root?

**ID.** `dock-project`

**Level.** Intermediate. **Time.** 90 minutes. **Needs.** This chapter and `#containers`.

### Files to ship

No image tarballs. Ship Dockerfiles and labelled sample reports only. Downloads work from `file://` and keep their exact name and hash. Use the download method in `src/ws-7-pktlab.js`, including the copy fallback. Large files, if any, are stored compressed only.

- A poor Dockerfile: full Python base, `COPY . .` before install, no `.dockerignore`, root, exec-form start command, and an app that does not handle `SIGTERM`, so the stop evidence matches `labapi`. If a shell-form line is also present, the report separates the two faults.
- A corrected Dockerfile: slim base, or a multi-stage file whose final stage is slim or distroless; `.dockerignore`; non-root `USER`; exec form; a `SIGTERM` handler or a documented `--init` run.
- A tiny app, no real secret, listening on `0.0.0.0:8080`.
- A dummy `.env` with the fake value `not-a-real-secret`.
- Sample reports, each labelled **not a captured run** until the capture exists: history sketch, inspect sketch of User and ports, scan fixture, `docker system df` sketch. After the capture, replace each sketch with the stored real output, and keep the label on any report that is still a fixture.
- Recorded SHA-256 hashes of every shipped file.

Pin the Python tag on the day of writing. On 26 December 2026 the Hub page still listed `3.13.18-slim` and `3.13-slim`. The book’s hello image still says `python:3.13-slim`. The Hub `latest` tag that day was `3.15.3`. Do not silently move the book to 3.15. Recheck, then keep or change the tag with a dated note.

If the corrected image uses distroless, pin `gcr.io/distroless/python3-debian13` by digest on the day of writing. The README fetched on 26 December 2026 lists that image for amd64, arm64 and riscv64. The brief named amd64 and arm64 only.

### Loop

1. **Question.** Scope: the shipped folder and images the reader builds. No other hosts. No public untrusted images.
2. **Collect.** Hash the shipped files with `shasum -a 256`. With a runtime: start the engine, build both images, save history, inspect, and run `trivy image` only if Trivy is the official formula or a pinned verified release. Record whether stop returns at once. These commands are **NOT RUN** on the planning Mac.
3. **Inspect.** Base image, size evidence from history or the sketch, layer order, USER, CMD form, whether stop waited, ports, whether `.env` entered the context. Containers panel only as P06 documents it, with `docker ps` and `docker inspect` beside it. The panel has no stats.
4. **Explain.** At least: size (base and leftover files), speed (cache order), root (no `USER`), and the stop wait if the poor image has one. Name the base-image trade-off. Do not blame the wait on shell form if the poor file is already exec form.
5. **Report.** Answer, findings in fix order, what was fine, what was not checked.

### Expected evidence

- The poor history or sketch shows a full base and a copy of the whole tree.
- A one-line app change rebuilds install on the poor file and not on the corrected file. Until the capture records that rebuild, the report uses the labelled sketch and says so.
- Inspect shows root on the poor image and a non-root user on the corrected image.
- The fake `.env` is absent from the corrected context.
- If the poor app ignores `SIGTERM`, stop waits even though the reader can see exec form. The report says so.

### Rubric

| Grade | What is there |
| --- | --- |
| Pass | Size, cache and root, each with evidence; corrected image runs as non-root; the base choice is named; the report says what was not checked |
| Strong | Stop behaviour explained without blaming shell form; publish limited to `127.0.0.1`; scan or fixture read without treating zero findings as safe; prune not used as a substitute for reading `df` |
| Fail | A real secret committed; an untrusted public image run; Trivy 0.69.4, 0.69.5 or 0.69.6 installed; command output claimed but not run; the Docker socket mounted into the app |

### Stretch

Distroless or hardened final stage; `--read-only` and `--cap-drop ALL` if the app can run that way; `docker system df` before and after removing the poor image. No Hub push. No tarball. The planned run of `hello:1` with those flags is **NOT RUN**. If the hello server needs a writable path, add a tmpfs or say the flag set is for a process that does not write. Do not claim the command succeeds until someone runs it.

### Offline route

The reader can read both Dockerfiles, do every in-page lab, do the Python exercises, read the labelled sample reports, and write the report from those samples.

The reader cannot build, run, stop, scan live, or open the Containers panel against an engine. The report says so.

### iTERMiNAL

Containers panel only: list, Compose groups, port chips, Inspect in the Data panel, logs and shell. Ordinary commands beside each. No stats in the panel. `docs/itp-facts.md` records iTERMiNAL 7.3.3: the panel is local only, with no stats, and with Start, Stop, Restart, Pause, Resume and Remove.

## Same change as the new chapter

Do these in the same commit that adds the chapter. Do not do them now.

1. The cloud project’s Trivy install and scan becomes a link to `#docker`. Today `chapters/ch_4_cloud.py` still says `brew install trivy`, then `trivy image labapi:1.0`. Cloud keeps the deploy step. Cloud also keeps `docker history labapi:1.0` unless the lead asks otherwise. This plan does not edit the cloud chapter.
2. `#containers` and `#hack-rules` no longer stop at `brew install colima docker`. Both name `docker-compose` and `docker-buildx`, and both say how Docker finds those plugins. Do not rewrite the rest of those chapters.
3. Teach one plugin method. The brief chose `cliPluginsExtraDirs`. On 26 December 2026 the Homebrew formula pages for `docker-compose` and `docker-buildx` still print that key, with the literal text `$HOMEBREW_PREFIX/lib/docker/cli-plugins`. Docker does not expand `$HOMEBREW_PREFIX`. Write `/opt/homebrew/lib/docker/cli-plugins` on Apple silicon and `/usr/local/lib/docker/cli-plugins` on Intel. If `~/.docker/config.json` already exists, add the key. Do not overwrite the file. The Colima installation page fetched the same day documents a different method: symlink into `~/.docker/cli-plugins`. The chapter may mention that the Colima page shows the symlink, and still teaches one method. This plan keeps `cliPluginsExtraDirs`, because that is what the Homebrew formulae print.
4. Update, in that same commit: the target order in `docs/restructure/BLUEPRINT.md`, the ledger, the chapter count in the Apple test, the item count in `test/navviz.py`, closing links and glossary homes.

Current counts on this checkout, to be updated in that commit, not now:

- Apple test `testTOCDecodes` requires at least 190 chapters. `testSidebarTagsAreUniqueAndEveryChapterHasOneHomeRow` requires `toc.chapters.count` equal to 196. After `docker` is added, that exact count becomes 197, unless another chapter lands first. Recount on the day.
- `test/navviz.py` has `ITEMS = 1451`. A new chapter adds its exercises, checkpoint and project parts. Recount from `dist/toc.json` after the build. Do not guess the new number in this plan.
- `BLUEPRINT.md` part 9 still lists `servers`, `containers`, `cloud`, `terraform`. Insert `docker` after `containers`.
- Glossary: new terms this chapter defines get their home in `docker`. Do not move the homes of namespace, cgroup, volume, Kubernetes or Apple `container`.
- Ledger: `docs/restructure/ledger.csv` records moved or removed items. A new chapter does not retire an old ID. If the ledger rules require a row for a new chapter, add that row. Do not reuse an ID.

The coding agent does not edit `data/parts.json`, `data/placements.json`, `dist/`, or the generated wiki tables. The lead places the chapter.

## Capture of real output

This planning Mac has no Docker. On 26 December 2026, `command -v docker`, `command -v colima` and `command -v trivy` each found nothing. Every Docker, Colima, Compose, Buildx and Trivy command in this plan is **NOT RUN** here.

The real capture runs on a GitHub-hosted Linux runner, which has Docker. One capture branch covers Docker, the cloud two-zone run and `edid-decode`. That branch is never merged into `expand/v4` or `main`. Publish only the filtered results the chapter needs. Do not publish credentials, tokens or a full vulnerability database dump.

The Linux runner is not a Mac. Capture the engine behaviour there. Do not treat that output as a Colima transcript, and do not treat it as proof of AirPlay, of `host.docker.internal`, or of Mac file-share speed. Those Mac facts stay **NOT RUN** until a Mac with a working engine records them. Lab 6’s AirPlay line stays a model.

### Commands the capture must run

Record the runner image, `uname -m`, and these version strings:

- `docker version`
- `docker compose version`
- `docker buildx version`
- `trivy --version` after installing the official package or a pinned release. On the Linux runner, do not use an unpinned `latest` image.

Then, from the book and the new project files:

- Build `labs/containers/hello` as `hello:1`. Keep the build log, including any `useradd` warning. `#containers` already says a uid 10001 warning is expected. Confirm or correct that from this run.
- `docker run` `hello:1` as the containers chapter does, then `docker stop`. `hello/app.py` handles `SIGTERM`. Keep the log lines and whether stop returned without waiting out the grace period. Do not invent the timing. Record the measured time if it is kept.
- Build the containers chapter’s `labapi:1.0` from that chapter’s Dockerfile, run it, and `docker stop labapi`. Keep whether the stop waited, and the measured time. The chapter may say “about 10 seconds” only if this run, or the earlier book note, supports it. If the capture disagrees with the book, report the disagreement. Do not silently rewrite `#containers` from this plan.
- Four stop cases, each timed: shell-form start, exec form with no handler, exec form with a handler, exec form with `--init`. Keep `time docker stop` or an equivalent wall-clock record, and the container logs.
- `docker history` of an image built with a non-secret `ARG`. Keep the full history output, untruncated if the value is present. The Dockerfile reference says build arguments are visible in `docker history`. This plan does not invent the column text.
- The same image with default provenance, then with `--provenance=mode=max`. Keep whether argument values appear. Default provenance is min, and min does not include build-argument values. Attestations need the containerd image store or a non-docker driver. Record the image store. If the default build stores no attestation, keep that error or that absence.
- A two-stage build that changes the first stage, once with the copied bytes changed and once with them unchanged. Keep the CACHED or RUN lines. This is the check the brief left open.
- A Dockerfile that uses `RUN --mount=type=cache`. Keep the build log that shows the mount. A version string alone is not this check.
- `docker inspect` of User and ports for the poor image and the corrected image.
- `docker system df`. Keep the table. The numbers on the documentation page are Docker’s example, not a capture.
- `docker compose` up of `labs/containers/compose.yaml`, with the short form and with `service_healthy`, if both files are prepared for the capture. Keep the start order. Do not invent it.
- Local registry: `docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3`, then tag and push a book image to `127.0.0.1:5001/...`. Keep the push log. The Hub quick start publishes `5000:5000`. The capture uses 5001 so the later Mac path matches. On the Linux runner, also try host port 5000 only as a note that Linux has no AirPlay; do not teach 5000 for the Mac reader.
- `trivy image` of `hello:1` and of the poor project image, after a safe install. Keep the report headers and the finding counts. Do not scan an untrusted public image. Do not print a live scan as if it were the offline fixture. Fixture IDs stay `FIXTURE-`.
- `docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges=true --user 10001 hello:1`. Keep success or the error. If it fails, the chapter says what failed.
- `docker image inspect` or `docker buildx imagetools inspect` for the digest of `hello:1` and of the pinned Python base, if those images were pulled. Keep the digest. Do not invent it.

### Output to keep

Keep, for each command: the command, the exit status, stdout, stderr, the date in UTC, and the version strings above. Store that text with the capture branch’s published artefact. The chapter copies only the lines it prints, and labels the date and the runner. A sketch that was not replaced stays labelled **not a captured run**.

Do not keep: host SSH keys, registry tokens, Trivy cache databases, or images of machines the book does not own.

## Claims checked, and corrections

Access date for the fetches below: **26 December 2026** (America/New_York), unless a row says otherwise. The brief’s access date was 25 December 2026.

| Claim in the brief | Result | Source used |
| --- | --- | --- |
| Chapter ID `docker`, title Docker in Depth, after `#containers` and before `#cloud` | Confirmed as the decided identity. | `docs/expand/PLAN.md`; brief section 1 |
| `#containers` is currently chapter 079, `#cloud` 080 | **Correction.** On this checkout they are 081 and 082. `hw-embedded` is 035. The book has 196 chapters. | `dist/toc.json` |
| `#containers` already says `docker stop labapi` takes about 10 seconds because `api_server.py` does not handle the stop signal, and the Dockerfile is exec form | Confirmed in the chapter text. The stop itself was **NOT RUN** here. | `chapters/ch_srv_03_containers.py` |
| Do not blame that wait on shell form | Confirmed as the rule for this chapter. The containers table still says that `CMD` without brackets makes a shell PID 1. That sentence is incomplete. This chapter adds PID 1. It does not say `labapi` lacks brackets. | same file; brief |
| `hello:1` is the known-good image, slim, `USER 10001`, exec-form `CMD` | Confirmed in the shipped Dockerfile. `hello/app.py` handles `SIGTERM`. | `labs/containers/hello/Dockerfile`; `labs/containers/hello/app.py` |
| Cloud project installs Trivy with `brew install trivy` and scans `labapi:1.0` | Confirmed. Same change: that install and scan become a link to `#docker`. Cloud keeps deploy. | `chapters/ch_4_cloud.py` |
| `#containers` and `#hack-rules` print `brew install colima docker` | Confirmed. | `chapters/ch_srv_03_containers.py`; `chapters/ch_hack_01_rules.py` |
| Engine latest listed 29.10.2, dated 2026-12-10 | Confirmed still the first Engine 29 heading. | https://docs.docker.com/engine/release-notes/ |
| Desktop 4.103.0, dated 2026-12-15 | Confirmed still the first Desktop heading. | https://docs.docker.com/desktop/release-notes/ |
| BuildKit v0.35.2, 2026-12-10 | Confirmed as the latest BuildKit release. Engine notes also say 29.10.2 updates BuildKit to v0.35.2. | https://github.com/moby/buildkit/releases/latest |
| Compose v5.8.1, 2026-11-27 | Confirmed as latest. Teach `docker compose` only. | https://github.com/docker/compose/releases/latest |
| OCI Image Spec v1.1.1 | Confirmed as latest. | https://github.com/opencontainers/image-spec/releases/latest |
| OCI Runtime Spec v1.3.0 | Confirmed as latest. | https://github.com/opencontainers/runtime-spec/releases/latest |
| Official registry tags include `3.1.5`, `3.1`, `3`, `latest`. Quick start uses `registry:3` and publishes 5000. | Confirmed. Architectures include amd64 and arm64v8. | https://hub.docker.com/_/registry/ |
| Hub lists `3.13.18-slim`, `3.13-slim`, `3.13.18-alpine` and full `3.13.18` | Confirmed. **Addition:** Hub `latest` that day was `3.15.3`. Book files still say `python:3.13-slim`. Recheck on the day of writing. | https://hub.docker.com/_/python |
| Alpine base is about 5 MB; Alpine uses musl | Confirmed as the Hub page’s wording. Not measured here. | same |
| Full image is based on `buildpack-deps` and can show a second distro Python | Confirmed. | same |
| Slim may fail a source build until compiler packages are installed | Confirmed. | same |
| Distroless README names Debian 13, including `gcr.io/distroless/python3-debian13`, amd64 and arm64; no shell; smallest static image around 2 MiB | Confirmed, with one addition: the Python image row also lists riscv64. The 2 MiB figure is the project’s claim about `static-debian13`, not a measurement of the Python image. | https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md |
| Distroless `ENTRYPOINT` must be vector form | Confirmed. The README says “vector form”. | same |
| Docker Hardened Images Community tier is free under Apache 2.0; Select and Enterprise are paid | Confirmed. **LIKELY TO CHANGE.** | https://docs.docker.com/dhi/ |
| Colima latest v0.10.3, published 2026-06-04 | Confirmed. | https://github.com/abiosoft/colima/releases/latest |
| Colima README: default VM 2 CPUs, 2 GiB, 100 GiB; Rosetta needs v0.5.3 or later and macOS 13 or later | Confirmed in the README fetch. | https://raw.githubusercontent.com/abiosoft/colima/main/README.md |
| Homebrew docker 29.10.2, docker-compose 5.8.1, docker-buildx 0.39.1 | Confirmed. | Homebrew formula pages |
| Homebrew formulae print `cliPluginsExtraDirs` with literal `$HOMEBREW_PREFIX` | Confirmed for compose and buildx. | https://formulae.brew.sh/formula/docker-compose and docker-buildx |
| Colima install page requires a separate Compose and Buildx install | Confirmed. **Correction:** the page fetched on 26 December 2026 documents the symlink into `~/.docker/cli-plugins`, including `$(brew --prefix)/opt/docker-compose/bin/docker-compose`. It does not print `cliPluginsExtraDirs`. | https://colima.run/docs/installation/ |
| Desktop licence sentence | Confirmed: free for personal use, education, non-commercial open source, and small businesses with fewer than 250 employees and less than $10 million annual revenue. **LIKELY TO CHANGE.** | https://docs.docker.com/subscription/desktop-license/ |
| Engine install page: Engine is Apache-2.0; commercial use of Engine obtained via Desktop in larger enterprises needs a paid subscription | Confirmed. The licence page also says Engine licensing is not changing. Do not flatten those sentences. | https://docs.docker.com/engine/install/ |
| `docker stop` sends `SIGTERM`, waits, then `SIGKILL`. Default Linux grace is 10 seconds. | Confirmed. | https://docs.docker.com/reference/cli/docker/container/stop |
| PID 1 ignores a signal whose action is the default | Confirmed. | https://docs.docker.com/reference/cli/docker/container/run/ |
| `--init` uses `docker-init`, backed by tini, and reaps processes | Confirmed on the run page. The multi-process page describes `--init` as reaping. Teach both jobs: the run page also says the init forwards signals. | run page; https://docs.docker.com/engine/containers/multi-service_container/ |
| Shell-form `ENTRYPOINT` ignores `CMD` and run arguments; the shell is PID 1; the program does not receive `SIGTERM` | Confirmed. JSONArgsRecommended says the same. | Dockerfile reference; https://docs.docker.com/reference/build-checks/json-args-recommended/ |
| `ARG` is not persisted in the final image, and is not in the container unless copied | Dockerfile reference: “ARG, which is not persisted in the final image.” Build variables: arguments are not present in containers unless passed through, and may persist in provenance and history. Secrets page still says build arguments persist in the final image. Teach the brief’s table. Do not pick one sentence. | Dockerfile reference; https://docs.docker.com/build/building/variables/; https://docs.docker.com/build/building/secrets/ |
| Build arguments are visible in `docker history` and in max provenance | Dockerfile reference says so. History page describes columns and was not a run. History output stays **NOT RUN**. | Dockerfile reference; https://docs.docker.com/reference/cli/docker/image/history/ |
| Default provenance is min, and min omits build-argument values; max exposes them | Confirmed. Attestations page: min provenance is added by default. Classic image store cannot hold attestations. | https://docs.docker.com/build/metadata/attestations/slsa-provenance/; https://docs.docker.com/build/metadata/attestations/ |
| Public GitHub Action builds attach max provenance by default | Confirmed on the Dockerfile warning. | Dockerfile reference |
| Secret mounts are not written into the image | Secrets page: secret mounts expose secrets without baking them into the image. Provenance page: secret mounts are never included in provenance attestations. | those two pages |
| `COPY` cache checksum; modification time ignored | **Correction of wording.** The invalidation page fetched on 26 December 2026 says the builder calculates a cache checksum from **file metadata**, and that `mtime` is not taken into account. The brief said “a checksum from the copied files”. Teach the page’s wording. The exercise may still use “copied bytes changed” as the model, labelled as the model. | https://docs.docker.com/build/cache/invalidation/ |
| Multi-stage `COPY --from` cache rule in the brief | Not stated on the multi-stage page or the invalidation page fetched today. Keep the brief’s rule as the exercise model. Confirm with the capture before the chapter prints observed CACHED lines. | https://docs.docker.com/build/building/multi-stage/; invalidation page |
| BuildKit builds only the stages the target depends on | Confirmed. | multi-stage page |
| Cannot run `linux/amd64` on arm64 without emulation | Confirmed. No script exception: the page says the code in the container must match the host architecture. | https://docs.docker.com/build/building/multi-platform/ |
| Empty volume copies existing files; non-empty volume hides files | Confirmed. The brief said “a non-empty volume hides files already at the mount path”. The volumes page says that. | https://docs.docker.com/engine/storage/volumes/ |
| Bind mount hides files already at the mount path | Confirmed. | https://docs.docker.com/engine/storage/bind-mounts/ |
| tmpfs is memory and is gone when the container stops | Confirmed. **Addition:** tmpfs counts against the container memory limit, and the tmpfs page says the feature is available when Docker runs on Linux. On a Mac the engine is the Linux VM. Do not invent a Mac measurement. | https://docs.docker.com/engine/storage/tmpfs/ |
| `-p 8080:80` publishes on all host addresses; `127.0.0.1` stays on the host | Confirmed. | https://docs.docker.com/engine/network/port-publishing/ |
| TCP 5000 is AirPlay | Confirmed. Page published 28 July 2026. | https://support.apple.com/en-us/HT202944 |
| Short `depends_on` waits until started; `service_healthy` waits for health | Confirmed. | https://docs.docker.com/reference/compose-file/workload-spec/ |
| `labs/containers/compose.yaml` uses `service_healthy`, a secret file, a named volume, loopback publish, `init: true`, `read_only` and `cap_drop` | Confirmed in the file. The image tag there is `postgres:19`. Recheck that tag on the day of writing. | `labs/containers/compose.yaml` |
| Hub pull limits: unauthenticated 100 per 6 hours per IPv4 or IPv6 /64; personal authenticated 200; Pro, Team and Business unlimited subject to fair use | Confirmed. **LIKELY TO CHANGE.** | https://docs.docker.com/docker-hub/usage/ |
| GHCR first publish defaults to private | Confirmed. | https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry |
| Trivy advisory GHSA-69fq-xp46-6x23, published 21 March 2026 | Confirmed. Malicious v0.69.4; Hub images v0.69.5 and v0.69.6 with no matching GitHub release. Official Homebrew formula described as building from source. Custom tap was compromised. Safe versions named at publication: binary v0.69.2 or v0.69.3. Later releases exist. | https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23 |
| Trivy latest v0.77.0, published 2026-12-01 | Confirmed still latest on 26 December 2026. Assets include macOS 64-bit and macOS ARM64, each with a sigstore bundle, plus checksums. | https://github.com/aquasecurity/trivy/releases/latest |
| Homebrew formula `trivy` | Rechecked. Stable 0.77.0. Licence Apache-2.0. The formula downloads the v0.77.0 source tarball, SHA-256 `88eea432e845c9737c1954e2169c28bf70a3d30743d3c99e4d7b13677b37612f`, and builds with `go build`. Bottles also exist for Apple silicon. A default `brew install trivy` may pour a bottle rather than compile on the reader’s Mac. The chapter prefers the official formula, not a custom tap, then checks `trivy --version`. If the reader downloads a GitHub archive, pin the version, check the published checksum, and verify the sigstore bundle. The formula source and the bottle hashes were read. `brew install trivy` itself was **NOT RUN**. | https://formulae.brew.sh/formula/trivy; https://raw.githubusercontent.com/Homebrew/homebrew-core/master/Formula/t/trivy.rb |
| Trivy v0.65.0 and later can follow the current Docker context | The issue and the v0.65.0 release reference were confirmed. A live Colima scan was **NOT RUN**. | https://github.com/aquasecurity/trivy/issues/9166 |
| Docker socket is root on the engine; daemon runs as root unless rootless | Confirmed. Anyone who controls the daemon can bind-mount the host root. | https://docs.docker.com/engine/security/ |
| Default capabilities are an allow-list; drop all except those needed | Confirmed. | same |
| `--privileged` is not a sandbox | Confirmed. | run page |
| `--read-only`, `--cap-drop`, `no-new-privileges` | Confirmed on the run page. | run page |
| `docker system df` shows images, containers and local volumes; networks omitted | Confirmed. The example numbers on the page are documentation examples. | https://docs.docker.com/reference/cli/docker/system/df/ |
| Prune table in the brief | Confirmed, including: default volume prune removes unused anonymous volumes; named volumes need `--all`; `docker system prune` keeps volumes and, without `-a`, tagged images; `docker system prune --volumes` still leaves named volumes. **Addition:** default `docker buildx prune` removes dangling build cache of the current builder. | https://docs.docker.com/engine/manage-resources/pruning/ |
| Restart policies `no`, `on-failure`, `always`, `unless-stopped`; policy takes effect after 10 seconds up; delay from 100 ms to 1 minute | Confirmed. Do not combine a restart policy with a host process manager. | https://docs.docker.com/engine/containers/start-containers-automatically/; run page |
| E295: binding a Mac service to `127.0.0.1` does not by itself stop containers from reaching it, on Docker Desktop | The erratum says that, and says Docker was not run. Keep the Desktop qualification. Do not generalise to Colima. | `docs/restructure/errata.md` |
| iTERMiNAL Containers panel has no stats | Confirmed in `docs/itp-facts.md`. | that file |
| Brief time 170, eight labs, project 90 minutes outside the 170 | Rechecked. The approved plan adds `lab-dock-stop`, so the time is 175. | formula above |
| `docker-checks.py` | Run on 26 December 2026 with `python3.12`. Result: `all checks passed`. | this plan’s run |
| Research machine results in brief section 8 | Not re-run. Colima start, plugin paths and client versions from that machine stay labelled as the brief’s record, dated 25 December 2026. This planning Mac did not repeat them. | brief section 8 |

### Most important corrections

1. Curriculum numbers are 081 and 082, not 079 and 080. The book has 196 chapters.
2. Cache invalidation for `COPY` is keyed on file metadata, with `mtime` ignored. The brief’s “checksum from the copied files” is looser than the page fetched on 26 December 2026.
3. The Colima installation page now documents plugin symlinks. Homebrew still prints `cliPluginsExtraDirs`. Teach one method, and write the real prefix.
4. A default Homebrew install of Trivy may pour a bottle. The formula source still builds from the pinned v0.77.0 tarball. Prefer the official formula, reject 0.69.4, 0.69.5 and 0.69.6, and do not treat an unidentified `latest` as safe.
5. Distroless `python3-debian13` also lists riscv64. The Hub `latest` Python tag is 3.15.3, while the book still uses `python:3.13-slim`.
6. The multi-stage `COPY --from` cache rule is still unconfirmed by a build. Do not print it as observed output.

## What was run, and what is NOT RUN

**Run**

- `python3.12 docs/expand/research/docker-checks.py` on 26 December 2026. Printed every `PASS` line and `all checks passed`. Exit status 0.
- `command -v docker`, `command -v colima`, `command -v trivy`. Each printed that the command was not found.
- Source fetches named in the table above.

**NOT RUN**

- Every Docker engine command, including build, run, stop, history, inspect, logs, exec, stats, compose, buildx, system df, prune, and the local registry.
- `colima start`, Colima plugin discovery on this Mac, and any Colima file-share or login behaviour.
- `brew install` of colima, docker, docker-compose, docker-buildx or trivy on this Mac.
- `trivy image` of any image, and `trivy --version` on this Mac.
- A timed `docker stop` of `labapi` or `hello`.
- Whether `docker history` prints an `ARG` value, and in which column.
- Whether a default local build stores min provenance.
- A multi-stage rebuild that would confirm the `COPY --from` cache rule.
- `RUN --mount=type=cache` or `type=bind`.
- Real sizes of full, slim, Alpine and distroless Python images.
- AirPlay holding port 5000 on a live Mac.
- E295 / `host.docker.internal` forwarding, on Desktop or on Colima.
- The planned `hello:1` run with `--read-only --cap-drop ALL --security-opt no-new-privileges=true`.
- Host-network behaviour on Desktop.
- Compose specification version number. Do not cite one.
- Distroless Python image digest. Pin it on the day of writing if the project uses distroless.
- GitHub Linux runner capture. Planned, not started. This plan does not create that branch.

## Step 3 chapter rules, applied here

1. Labs show the evidence and hide only the answer. Text outside a lab is always visible.
2. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names.
3. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.
4. Every download works from `file://` and keeps its exact name and hash. Store large files compressed only.
5. Never invent output. Run it, or mark it NOT RUN.
6. No filler. Put sources and “read on” dates in one place at the end.
7. When the chapter is added, the same commit updates the target order in `BLUEPRINT.md`, the ledger, the chapter count in the Apple test, the item count in `test/navviz.py`, closing links and glossary homes.
8. Tests must not depend on random values.
9. Run every step of the classic-site job locally before pushing.
10. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value.

Labs do not ship on invented Docker output. Until the capture exists, any listing in a lab is labelled as the teaching model. See it for real uses the reader’s own command output when a runtime is present, and the labelled reports otherwise.

## Links

`#containers`, `#containers/byhand`, `#containers/limits`, `#containers/network`, `#containers/images`, `#containers/compose`, `#servers`, `#files`, `#cloud`, `#ports`, `#http`, `#itp-intro`, `#itp-inventory`, `#hack-rules` only where the install line is corrected.

No second lesson on namespaces, cgroups, Kubernetes, Apple `container`, or browser DevTools.

## Files the build would touch

The chapter builder writes `chapters/ch_srv_03b_docker.py` or the file name the lead assigns, the lab widget in `src/ws-dock.js`, `src/dock.add.css` if the widget needs its own rules, `test/docker.py`, and the project files under `data/docker/` or `labs/docker/`. The lead places the chapter in `data/placements.json` after `#containers`, rebuilds `dist/`, and updates the generated tables.

The capture workflow is a separate branch. It is not merged.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget, the page test and the project files. The lead places the chapter, rebuilds `dist/`, and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| Eight labs | Chapter builder, in `src/ws-dock.js` | `test/docker.py`, against the evidence, answers and wrong-answer messages in this plan. `docker-checks.py` remains the brief’s rule check |
| `dock-ex-rebuilds` | Chapter builder | `python3.12 test/blocks.py docker`: starter fails, solution passes |
| `dock-ex-publish` | Chapter builder | The same `blocks.py` run |
| Five thinking exercises | Chapter builder | Independent reviewer, against this plan. `blocks.py` does not check thinking exercises |
| `dock-check` | Chapter builder | Independent reviewer, eight answers |
| `dock-project` | Chapter builder | Independent reviewer, against the shipped files, the rubric and the offline route |
| Project downloads | Chapter builder | A browser test downloads each file from the page and checks the SHA-256. The same check is repeated from `file://` |
| Capture listings | Capture workflow, on its own branch | Each stored listing is the real run. Missing commands stay NOT RUN |
| Cloud Trivy step | Chapter builder, in the same change | `#cloud` links to `#docker` and no longer teaches `brew install trivy` as a fresh step. Deploy stays |
| Install lines | Chapter builder, in the same change | `#containers` and `#hack-rules` name Compose, Buildx and the plugin path |

After the lead rebuilds, run the classic-site job locally before pushing. `python3.12 tools/study_times.py --write` only after the chapter text exists, and only as the book’s study-time rule requires.

## Sources and dates

Fetched on 26 December 2026 unless a line says otherwise.

- Docker Engine release notes, https://docs.docker.com/engine/release-notes/
- Docker Desktop release notes, https://docs.docker.com/desktop/release-notes/
- BuildKit v0.35.2, https://github.com/moby/buildkit/releases/latest
- Compose v5.8.1, https://github.com/docker/compose/releases/latest
- OCI Image Spec v1.1.1, https://github.com/opencontainers/image-spec/releases/latest
- OCI Runtime Spec v1.3.0, https://github.com/opencontainers/runtime-spec/releases/latest
- Official registry image, https://hub.docker.com/_/registry/
- Official Python image, https://hub.docker.com/_/python
- Distroless README, https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md
- Docker Hardened Images, https://docs.docker.com/dhi/
- Dockerfile reference, https://docs.docker.com/reference/dockerfile/
- JSONArgsRecommended, https://docs.docker.com/reference/build-checks/json-args-recommended/
- docker stop, https://docs.docker.com/reference/cli/docker/container/stop
- docker run, https://docs.docker.com/reference/cli/docker/container/run/
- docker history, https://docs.docker.com/reference/cli/docker/image/history/
- Build cache, https://docs.docker.com/build/cache/
- Build cache invalidation, https://docs.docker.com/build/cache/invalidation/
- Build context, https://docs.docker.com/build/concepts/context/
- Multi-stage builds, https://docs.docker.com/build/building/multi-stage/
- Multi-platform builds, https://docs.docker.com/build/building/multi-platform/
- Provenance attestations, https://docs.docker.com/build/metadata/attestations/slsa-provenance/
- Build attestations, https://docs.docker.com/build/metadata/attestations/
- Build secrets, https://docs.docker.com/build/building/secrets/
- Build variables, https://docs.docker.com/build/building/variables/
- Volumes, https://docs.docker.com/engine/storage/volumes/
- Bind mounts, https://docs.docker.com/engine/storage/bind-mounts/
- tmpfs mounts, https://docs.docker.com/engine/storage/tmpfs/
- Port publishing, https://docs.docker.com/engine/network/port-publishing/
- Compose workload specification, https://docs.docker.com/reference/compose-file/workload-spec/
- Docker Hub usage, https://docs.docker.com/docker-hub/usage/
- GitHub Container registry, https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
- Docker Engine security, https://docs.docker.com/engine/security/
- docker system df, https://docs.docker.com/reference/cli/docker/system/df/
- Prune unused Docker objects, https://docs.docker.com/engine/manage-resources/pruning/
- Start containers automatically, https://docs.docker.com/engine/containers/start-containers-automatically/
- Run multiple processes, https://docs.docker.com/engine/containers/multi-service_container/
- Docker Desktop licence, https://docs.docker.com/subscription/desktop-license/
- Install Docker Engine, https://docs.docker.com/engine/install/
- Apple ports, HT202944, published 28 July 2026, https://support.apple.com/en-us/HT202944
- Colima installation, https://colima.run/docs/installation/
- Colima README, https://raw.githubusercontent.com/abiosoft/colima/main/README.md
- Colima v0.10.3, https://github.com/abiosoft/colima/releases/latest
- Homebrew docker, docker-compose, docker-buildx and trivy formula pages
- Trivy formula source, https://raw.githubusercontent.com/Homebrew/homebrew-core/master/Formula/t/trivy.rb
- Trivy v0.77.0, published 1 December 2026, https://github.com/aquasecurity/trivy/releases/latest
- Trivy advisory GHSA-69fq-xp46-6x23, published 21 March 2026, https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23
- Trivy Docker context issue, https://github.com/aquasecurity/trivy/issues/9166
- Book files: `chapters/ch_srv_03_containers.py`, `chapters/ch_4_cloud.py`, `chapters/ch_hack_01_rules.py`, `labs/containers/hello/`, `labs/containers/compose.yaml`, `docs/restructure/errata.md`, `docs/itp-facts.md`, `docs/expand/PLAN.md`, `tools/restructure.py`

On the day the chapter is written, recheck every version in this list. If a recheck cannot be done, keep the number labelled with the date above.
