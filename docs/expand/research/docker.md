# Research brief: Docker in depth

This file is a research brief for a later coding agent. It is not the finished chapter. The prose of the brief uses British spelling. Every command below is **UNTESTED**. No command in this brief was executed. Any output shown is a **sketch of structure**, not a captured run.

Access date for every source fetched for this brief: **25 December 2026** (America/New_York).

---

## 1. Goals, prerequisites and position in the book

### Position

This is a **new chapter**. It sits in Servers and Cloud, next to the existing Containers chapter.

- Previous chapter the reader has already met: **Containers and Kubernetes from the Inside** (`#containers`, currently chapter 079). That chapter is the home of namespaces, cgroups, a first `docker build` / `docker run`, a short note on layers and cache, a Compose file, and Kubernetes.
- Next chapter in the current map: **Cloud Computing** (`#cloud`, currently chapter 080). Cloud already assumes the reader packed a service into an image and ran it on the Mac.
- **Question for Gotti:** exact reading-order number, chapter ID, and whether this chapter comes immediately after `#containers` and before `#cloud`. This brief does not choose those.

The new chapter must **link** to `#containers` for namespaces, cgroups and Kubernetes. It must not re-teach them. At most two sentences and a link, per the book’s one-home rule (`CLAUDE.md`).

### After this chapter the reader can (proposed goals)

- Read an image name as registry, repository and tag, and pin a digest when the bytes must not change.
- Write a Dockerfile that a careful colleague would accept: small trusted base, `.dockerignore`, cache-friendly order, non-root user, exec-form start command, no secrets in layers.
- Predict which layers rebuild after a given change, and say why a later `RUN rm` does not remove a secret from an earlier layer.
- Split a build into stages so the shipped image holds the artefact and not the compiler.
- Choose a named volume, a bind mount or a tmpfs, and say what each does on a Mac where the engine lives in a Linux virtual machine.
- Put two services on a user-defined network, reach them by name, and publish a port only on `127.0.0.1` when that is what is meant.
- Write a Compose file that waits for health, keeps data in a volume, and never puts a password in the image.
- Pull, tag and (optionally) push an image, and scan **only** an image the reader built or the book shipped.
- Debug a stopped or unreachable container with `ps`, `logs`, `inspect`, `exec`, `history` and `stats`, and say what each command cannot see.

### Before this chapter (at most three earlier chapters)

Proposed `needs`:

1. `#containers` — first Docker commands, image versus container, the Mac Linux VM, Compose at first sight.
2. `#servers` — a service, a bind address, a port.
3. `#files` or `#os-internals` — folders, permissions, processes. **Question for Gotti:** which of these two is the third.

The reader should already know ports (`#ports`) and HTTP (`#http`) from earlier parts. Those are links, not `needs` slots, unless Gotti prefers them.

### Time and level

- Target: **160 to 180 minutes**, measured with the book’s formula (`docs/restructure/BLUEPRINT.md`, section 5). Projects state their own time and are not in that total.
- Proposed level: **intermediate**. The reader has already built `hello:1`. This chapter is depth, not a first meeting.

### What this chapter is not

- Not a second containers-from-the-inside chapter. No `unshare`, no cgroup lab, no Kubernetes manifests.
- Not a cloud chapter. No paid account, no deploy.
- Not a DevTools chapter. Browser DevTools (`#devtools`) is how a page is inspected. Container debugging uses the Docker CLI and, where the book already documents it, the iTERMiNAL Containers panel. Link `#devtools` only if the shipped service is an HTTP page the reader opens in Safari; do not re-teach Network, Console or breakpoints.
- Not Ethical Hacking. Scanning stays on images the reader builds or the book ships.

---

## 2. What the book already covers, and what is new

### Already in `#containers` (do not repeat as teaching)

From `chapters/ch_srv_03_containers.py`:

- Namespaces by hand; on a Mac there is no Linux kernel, so Docker Desktop, OrbStack and Colima start one Linux VM; Apple’s `container` starts a lightweight VM per container.
- First image: `Dockerfile`, `docker build -t`, `docker run -d --name -p 127.0.0.1:…`, `docker ps`, `docker logs`, `docker stop`.
- Bind address: inside a container, `127.0.0.1` is the container; published ports arrive on the container’s network interface, so the server binds to `0.0.0.0`.
- Layers as a stack of changes; `COPY key.pem` then `RUN rm` leaves the key; cache invalidates from the first changed instruction; copy what rarely changes first.
- A small Python cache model (`RUN` example already in that chapter).
- Rules: small base, never as root, exec-form `CMD`, one process, `.dockerignore`, data in a volume.
- cgroups lab; OOM 137.
- Bridge networking lab; service DNS names; `localhost` is the container.
- Compose: `labs/containers/compose.yaml` (`notes` project, secrets from a file, health check, `127.0.0.1:8080:8080`).
- Kubernetes, probes, rolling updates.
- See it for real: `docker history hello:1`, `docker exec`, `docker inspect` for `OOMKilled`, `docker stats`. Mentions [dive](https://github.com/wagoodman/dive).

The new chapter may **point back** to those labs (`overlayfs`, `bridgenet`, `cgroups`) and to `hello:1`. It must not rebuild those explanations.

### Already shipped in `labs/containers/`

| Path | What it is |
| --- | --- |
| `hello/app.py`, `hello/Dockerfile` | Non-root Python server, `USER 10001`, exec-form `CMD`. Base `python:3.13-slim`. |
| `visits/` | Compose web service, secret file, `psycopg`. |
| `compose.yaml` | `notes` project: web + Postgres, named volume, secret, health, loopback publish. |
| `hello.yaml` | Kubernetes Deployment and Service. Out of scope here except as a link. |
| `etcd/` | Raft demo for the distributed-systems chapter. Out of scope. |
| `.gitignore` | Ignores `db_password.txt`. |

The new chapter may **reuse** `hello:1` as the known-good image. It should ship **new** files for the deeper project (a deliberately poor image and a corrected one). It should not rewrite `labs/containers/hello` unless Gotti asks.

### Already in `#cloud`

- `#cloud` project step 3 already asks the reader to `docker history` and to scan with Trivy (`brew install trivy`, then `trivy image labapi:1.0`). The new chapter is the home of **how scanning works and how to read a finding**. Cloud keeps the deploy step and a short scan line plus a link.
- Cloud mentions registries (Docker Hub, GHCR, ECR, Artifact Registry) in one sentence. The new chapter is the home of registry names, tags, digests, pull limits and push.

### Already in Field Projects

- `#itp-intro` lists the Containers panel among iTERMiNAL panels: “the Containers panel and Remote ports for what is running”.
- `#itp-inventory` (P06) documents the panel: “Docker, Podman or nerdctl; Compose groups; port chips”. Toolbox: “Containers panel; a port chip opens `http://localhost:<port>`; Inspect opens the JSON in the Data panel”, beside `docker ps --format …` and `docker inspect`. P06 also says logs and published ports are how you see what is running.
- `docs/itp-facts.md` (source check of iTERMiNAL v7.3.3): Containers uses `docker`, `podman` or `nerdctl`; groups `Compose: <name>`; Start, Stop, Restart, Pause, Resume, Remove (no `-f`, no `-v`); a port chip opens `http://localhost:<port>`; Inspect opens the JSON in the Data panel; logs (`logs -f --tail 500`) and shell open in new tabs; the panel is local only and has **no stats**.
- `#itp-tunnels` (P07) starts a Compose lab with `./lab.sh` and Docker. It does not teach Docker.

The new chapter may use the Containers panel **only** for what those pages already say it can do, and must print the ordinary command beside it.

### DevTools (linking only)

`#devtools` is Browser DevTools: Console, Network, Sources, storage. `#httpclient` and `#httpclient-explore` bridge DevTools “Copy as cURL” to Web Studio. Nothing in DevTools inspects a Docker image, a layer or a Compose project. If a See-it-for-real step opens `http://127.0.0.1:8080`, a link to `#devtools` is optional and must stay a link.

### What is new

Images as OCI artefacts (manifest, config, layers, index, digest). Dockerfile instructions in depth, including exec versus shell form, `USER`, `ARG` versus `ENV`, `COPY` versus `ADD`, build context and `.dockerignore`. BuildKit cache, cache mounts, secret mounts. Multi-stage builds and a first look at multi-platform (`linux/amd64` versus `linux/arm64`) for Intel and Apple silicon. Volumes versus bind mounts versus tmpfs, including Mac file-sharing cost. User-defined networks, embedded DNS, published ports, Mac host-network limits, `host.docker.internal`. Compose specification depth: project name, `depends_on` conditions, health, secrets, `127.0.0.1` publish. Registries and pull limits. Scanning and an SBOM of an image the reader owns. A debugging path that starts from a fault, not from a command list.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0. The project states its own time.

### Mix

A first sketch of 14,000 words, 150 lines of code, 8 runnable examples, 8 labs, 2 Python exercises, 5 terminal exercises and 8 questions came to 196 minutes, above the band. The mix below keeps the required labs, exercises and questions, and cuts prose and counted runnables until the formula lands on 180.

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 11,500 words | 11,500 / 200 = **57.5** |
| Code | 132 lines | 132 / 6 = **22** |
| Runnable examples | 7 | 7 × 0.5 = **3.5** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **180.0** |

**57.5 + 22 + 3.5 + 40 + 24 + 25 + 8 = 180 minutes.**

This sits at the top of the allowed 160–180 band. Do not add padding. If Gotti wants more air, cut one terminal exercise (5 min). Do not go below 160.

One of the eight planned runnable models is a static table, so it is not counted. The layers section keeps one counted runnable and that table.

### Section budgets (must sum to 180.0)

Labs sit in the teaching sections. Practice holds the exercises and the checkpoint. The project is extra.

| Section | What it carries | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening situation and picture | Why a huge root image is a real problem | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 500/200 = 2.5 |
| Images: names, tags, digests | OCI shape; do not re-teach “what a container is” | 1,100 | 12 | 1 | 1 | 0 | 0 | 0 | 5.5+2+0.5+5 = 13.0 |
| Dockerfiles | Instructions, context, ignore, USER, CMD | 1,400 | 24 | 1 | 1 | 0 | 0 | 0 | 7+4+0.5+5 = 16.5 |
| Layers and the build cache | Invalidation, secret leftover, cache mounts | 1,300 | 18 | 1 | 1 | 0 | 0 | 0 | 6.5+3+0.5+5 = 15.0 |
| Multi-stage and platforms | Stages; amd64 versus arm64 | 1,000 | 16 | 1 | 1 | 0 | 0 | 0 | 5+16/6+0.5+5 = 13.1667 |
| Volumes, binds, Mac file sharing | Volume vs bind vs tmpfs | 1,000 | 12 | 0 | 1 | 0 | 0 | 0 | 5+2+5 = 12.0 |
| Networks on a Mac | User-defined DNS, publish, host limits | 1,000 | 12 | 1 | 1 | 0 | 0 | 0 | 5+2+0.5+5 = 12.5 |
| Compose in depth | Health, secrets, project, loopback | 900 | 18 | 1 | 1 | 0 | 0 | 0 | 4.5+3+0.5+5 = 13.0 |
| Registries | Pull, tag, limits, local registry optional | 700 | 8 | 0 | 0 | 0 | 0 | 0 | 3.5+8/6 = 4.8333 |
| Scanning | SBOM, Trivy on own image | 700 | 6 | 0 | 1 | 0 | 0 | 0 | 3.5+1+5 = 9.5 |
| Debugging | logs, inspect, exec, history, stats | 700 | 6 | 1 | 0 | 0 | 0 | 0 | 3.5+1+0.5 = 5.0 |
| Common mistakes, In short, See it for real, terms | | 600 | 0 | 0 | 0 | 0 | 0 | 0 | 3.0 |
| Practice | 2 py, 5 term, 8 Q; project intro words only | 600 | 0 | 0 | 0 | 2 | 5 | 8 | 3+24+25+8 = 60.0 |
| **Sum** | | **11,500** | **132** | **7** | **8** | **2** | **5** | **8** | **180.0** |

Check: 2.5+13+16.5+15+13.1667+12+12.5+13+4.8333+9.5+5+3+60 = 180.0.

Word check: 500+1100+1400+1300+1000+1000+1000+900+700+700+700+600+600 = 11,500.  
Line check: 12+24+18+16+12+12+18+8+6+6 = 132.

Command reference cards count as 0 and are not in the 132 lines.

### Chapter shape (from `docs/restructure/STYLE.md`)

Title, subtitle, time, level. After this chapter you can. Before this chapter. Opening situation. Sections. Common mistakes. In short. Practice (exercises, checkpoint, project). Command reference. See it for real. Key terms and what comes next.

The last paragraph links onward. **Question for Gotti:** whether that link is `#cloud` (current next chapter) or stays `#cloud` after this chapter is inserted.

---

## 4. Research notes per section, with sources

Conventions for this section:

- Prefer paraphrase. Do not copy source diagrams or paragraphs into the chapter.
- Product names, prices, free tiers and screenshots: **LIKELY TO CHANGE**.
- Every command: **UNTESTED**.
- Access date: 25 December 2026 unless a fetch failed (then see section 8).

### Versions recorded on 25 December 2026

| Thing | Version or fact | Source |
| --- | --- | --- |
| Docker Engine release notes page | Latest listed: **29.10.2**, dated **2026-12-10** | https://docs.docker.com/engine/release-notes/ |
| Docker Desktop release notes | Latest listed: **4.103.0**, dated **2026-12-15**; separate Mac installers for Apple chip and Intel chip | https://docs.docker.com/desktop/release-notes/ |
| BuildKit | **v0.35.2**, published 2026-12-10; Engine 29.10.2 notes say it updates BuildKit to v0.35.2 | https://github.com/moby/buildkit/releases/tag/v0.35.2 and Engine notes |
| Docker Compose GitHub release | **v5.8.1**, published 2026-11-27; Darwin aarch64 and x86_64 assets exist | https://github.com/docker/compose/releases/tag/v5.8.1 |
| OCI Image Spec | Latest release listed: **v1.1.1**, published 2025-03-03 | https://github.com/opencontainers/image-spec/releases/tag/v1.1.1 |
| OCI Runtime Spec | Latest release listed: **v1.3.0**, published 2025-11-04 | https://github.com/opencontainers/runtime-spec/releases/tag/v1.3.0 |
| Trivy | Latest release listed: **v0.77.0**, 2026-12-01; licence Apache-2.0 | https://github.com/aquasecurity/trivy/releases and https://raw.githubusercontent.com/aquasecurity/trivy/main/LICENSE |
| Colima | MIT; Intel and Apple silicon macOS | https://raw.githubusercontent.com/abiosoft/colima/main/README.md |
| Podman | Apache-2.0; on Mac, `podman machine` runs a Linux VM | https://podman.io/docs/installation and https://raw.githubusercontent.com/containers/podman/main/LICENSE |
| OrbStack | Personal non-commercial free; Pro **$8 per user per month** / $96 billed annually. **LIKELY TO CHANGE** | https://orbstack.dev/pricing |
| Apple `container` | Apple silicon only; README says macOS 26 or later | https://raw.githubusercontent.com/apple/container/main/README.md |

The coding agent must re-check these numbers on the day the chapter is written. They will move.

### Opening situation and picture

**Situation to propose (not finished prose):** a colleague ships `lab-notes` as an image. It is about a gigabyte, a one-line change rebuilds from the start, `docker inspect` shows user root, and a `.env` file sits in a lower layer. The service works on the author’s Mac. The question is why the image is huge, slow and running as root.

**Opening picture:** a stack of read-only layers, a thin writable layer on top, and a named volume beside the stack that the writable layer does not own. Label the Mac: the stack lives in a Linux VM; the reader’s editor lives on macOS; a bind mount is a hole between the two.

Link: isolation and the VM sentence live in `#containers/byhand`. One sentence here.

### Images: names, tags, digests

**Mechanism.** An image is an immutable package: filesystem layers plus configuration (command, environment, user, exposed ports). A container is a process started from that image, with a writable layer. [What is a container?](https://docs.docker.com/get-started/docker-overview/), accessed 25 December 2026. The fetch of that URL returned Docker’s learn page of that title.

The OCI Image Format Specification describes an image as a manifest, an optional index, filesystem layers and a configuration. The manifest names content-addressable layer archives. The index lists manifests, typically one per platform. [OCI image-spec](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/spec.md), accessed 25 December 2026. Latest release **v1.1.1** (2025-03-03).

A full name has registry, repository and tag. If the registry is omitted, Docker uses Docker Hub (`docker.io`). Official images live in the `library` namespace, so `python:3.13-slim` and `docker.io/library/python:3.13-slim` name the same image. If the tag is omitted, Docker uses `latest`. A **digest** (`sha256:…`) names exact bytes; a tag can move. [What is a container?](https://docs.docker.com/get-started/docker-overview/), accessed 25 December 2026. The fetch of that URL returned Docker’s learn page of that title.

A multi-platform image is an index (manifest list). On pull, the client picks the variant for the host architecture. [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/), accessed 25 December 2026.

**Intel and Apple silicon.** Apple silicon Macs are `arm64`. Intel Macs are `amd64`. An image built only for the other architecture runs under emulation if an emulator is available, and that is slower. Docker Desktop ships separate Mac installers. [Install Docker Desktop on Mac](https://docs.docker.com/desktop/setup/install/mac-install/), accessed 25 December 2026. The chapter should say: build for the machine you have; if you will run on both, build a multi-platform image or two tags.

**What `#containers` already said.** Image versus container, first `docker build`. This section goes to names, digests, indexes and `docker image inspect` / `docker buildx imagetools inspect` as **UNTESTED** commands. Do not invent inspect JSON. A sketch of structure may show keys `RepoTags`, `RepoDigests`, `Architecture`, `Os`, labelled as a sketch, not a captured run.

**Simplification.** The in-page lab treats a digest as a fingerprint of the layer list. Real digests hash the manifest bytes. Say so.

**Failure modes.** `latest` moves. A tag that exists only for `amd64` fails or emulates on Apple silicon. Pulling by tag after a publisher rebuilt the tag silently changes the image. [Building best practices](https://docs.docker.com/build/building/best-practices/), accessed 25 December 2026: tags are mutable; pin a digest when the bytes must stay put.

### Dockerfiles

**Mechanism.** A Dockerfile is a list of instructions. It must begin with `FROM` (after parser directives, comments and global `ARG`s). Instructions run in order. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), accessed 25 December 2026.

Instructions the chapter must teach, each explained at first use:

| Instruction | Teaching point | Source |
| --- | --- | --- |
| `FROM` | Starts a stage; names the base | Dockerfile reference |
| `WORKDIR` | Working folder for later instructions | same |
| `COPY` | Files from the build context or a stage | same |
| `ADD` | Like `COPY`, and can fetch a URL or unpack a local archive; prefer `COPY` unless that extra behaviour is wanted | same |
| `RUN` | Runs at **build** time and commits a layer | same |
| `ENV` | Persists in the image | same |
| `ARG` | Build-time only; not persisted as `ENV`; a changed value misses the cache at first use | same |
| `USER` | Default user for later `RUN` and for the running container | same |
| `EXPOSE` | Documents a port; it does not publish it | same |
| `HEALTHCHECK` | How the engine tests that the process still works | same |
| `CMD` | Default command at **run** time; `docker run` arguments replace `CMD` | same |
| `ENTRYPOINT` | The executable; `CMD` can supply default arguments | same |

**Exec form versus shell form.** Exec form is a JSON array and does not start a shell. Shell form runs under `/bin/sh -c`. Shell-form `ENTRYPOINT` ignores `CMD` and `docker run` arguments, and the shell becomes PID 1, so the real program may not receive `SIGTERM` from `docker stop`. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), accessed 25 December 2026. `#containers` already said `CMD ["python", "app.py"]` with brackets for this reason. This chapter explains **why**, then links graceful shutdown to `#containers/rollout`.

**Build context.** `docker build .` sends a context. `COPY` can only read inside it. A local directory context includes its subfolders. [Build context](https://docs.docker.com/build/concepts/context/), accessed 25 December 2026. BuildKit can skip unused context files and transfer only changed context files between builds. [BuildKit](https://docs.docker.com/build/buildkit/), accessed 25 December 2026. A `.dockerignore` in the context root excludes paths. Patterns are glob-like. Docker’s cache guide says ignore rules apply to the whole context, including subfolders, and shows `node_modules` as an example. [Optimize cache](https://docs.docker.com/build/cache/optimize/), accessed 25 December 2026. The precise matcher is the `moby/patternmatcher` source named by the context page; the chapter must not invent extra matching rules. A file named after the Dockerfile (`build.Dockerfile.dockerignore`) overrides the root ignore file. [Build context, `.dockerignore`](https://docs.docker.com/build/concepts/context/), accessed 25 December 2026.

**Secrets.** Never `COPY` a key or a `.env` into an image. Docker’s build-secrets page says build arguments and environment variables are a poor way to pass secrets because they persist in the final image. The Dockerfile reference says `ARG` is not persisted in the final image, while `ENV` is. [Build secrets](https://docs.docker.com/build/building/secrets/) and [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), accessed 25 December 2026. Teach the safe rule either way: do not put a secret in `ARG`, `ENV`, `COPY` or a layer. Build secrets use `RUN --mount=type=secret` and exist only for that instruction. `#containers` already has the leftover-layer gotcha. Repeat the rule in one sentence and link. Record the `ARG` wording conflict in section 8.

**Illustrative fragment only. UNTESTED. Not a complete chapter.** Shows what the chapter must teach: non-root user, exec form, copy of the lock file before the rest of the tree.

```
# UNTESTED research fragment, not chapter text
FROM python:3.13-slim
RUN useradd --system --uid 10001 app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
USER 10001
CMD ["python", "app.py"]
```

The book already ships a close cousin in `labs/containers/hello/Dockerfile`. The new chapter should start from that file, not invent a rival hello.

**`# syntax=docker/dockerfile:1`.** Docker’s own examples pin a Dockerfile frontend. Teach that the first line can select the frontend version so `RUN --mount` works. [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/), accessed 25 December 2026.

**Failure modes.** `COPY` of a path outside the context fails. A `.dockerignore` that forgets `.env` still sends the secret to the builder. Shell-form `CMD` makes stop take about 10 seconds (`#containers` already observed this on `api_server.py`). `USER` after `COPY` without `--chown` can leave files owned by root; the process can still run if the files are world-readable. Teach `--chown` only if the files must be writable by the app user.

### Layers and the build cache

**Mechanism.** Each instruction that changes files produces a layer. Unchanged layers are reused. From the first changed instruction, later instructions run again, even if they would produce the same files. [Docker build cache](https://docs.docker.com/build/cache/), accessed 25 December 2026. Order: expensive, rarely changing steps first; frequently changing source last. [Optimize cache](https://docs.docker.com/build/cache/optimize/), accessed 25 December 2026.

**BuildKit.** Default builder on Docker Desktop and Docker Engine for Linux containers. It skips unused stages, builds independent stages in parallel, and transfers only changed context files. Cache keys follow checksums of the build graph and of mounted content, not the legacy “compare images” heuristic. [BuildKit](https://docs.docker.com/build/buildkit/), accessed 25 December 2026.

**Cache mounts.** `RUN --mount=type=cache,target=…` keeps a package cache across builds. A cache mount is not part of the image. Apt needs `sharing=locked` when builds can overlap. [Optimize cache](https://docs.docker.com/build/cache/optimize/), accessed 25 December 2026.

**`--pull` versus `--no-cache`.** `--pull` asks for a newer base. `--no-cache` rebuilds every step. They do different jobs. [Building best practices](https://docs.docker.com/build/building/best-practices/), accessed 25 December 2026.

**Storage on disk.** Classic `overlay2` unions read-only lower layers with a writable upper layer. The first write to a file copies the whole file up. Deleting a file writes a whiteout; the bytes remain in the lower layer. [OverlayFS storage driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/), accessed 25 December 2026. Docker Engine **29.0+** uses the containerd image store by default on fresh installs; upgraded daemons may still use `overlay2`. Docker’s multi-platform page says Docker Desktop and Engine 29.0+ use that store by default. [containerd image store](https://docs.docker.com/engine/storage/containerd/) and [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/), accessed 25 December 2026. The containerd store keeps compressed and uncompressed copies, so disk use is higher. `#containers` already has the OverlayFS lab. This chapter links to it and teaches the **build-cache** rules and `docker history`.

**`docker history`.** Shows one line per layer, with size and the creating instruction. [docker image history](https://docs.docker.com/reference/cli/docker/image/history/), accessed 25 December 2026. The docs page includes example tables from old images. The chapter must **not** copy those tables as if they were captured on the reader’s Mac. See it for real: run `docker history hello:1` (**UNTESTED**) and read the reader’s own output.

**Failure modes.** `COPY . .` before `pip install` busts the cache on every source edit. `RUN apt-get update` in one layer and `install` in a later layer can install a stale index after a cache hit. Combine update and install in one `RUN`. A secret deleted in a later layer is still in `docker save`. Cache from another machine is not automatic; CI needs `--cache-from` / `--cache-to`. [Optimize cache](https://docs.docker.com/build/cache/optimize/), accessed 25 December 2026.

**Runnable model.** A small in-page Python model of cache keys is already in `#containers`. This chapter needs a **new** model: the reader toggles instruction order and sees which steps re-run. Do not copy the old program.

### Multi-stage builds and platforms

**Mechanism.** Each `FROM` starts a stage. `COPY --from=` copies an artefact from an earlier stage or from another image. The final image need not contain compilers. Stages can be named with `AS`. `docker build --target` stops at a named stage. BuildKit builds only stages the target depends on. [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/), accessed 25 December 2026.

**Platforms.** `--platform linux/amd64,linux/arm64` builds an index. Emulation with QEMU is easier and slower. Cross-compilation keeps the builder native (`FROM --platform=$BUILDPLATFORM`) and writes for `$TARGETARCH`. [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/), accessed 25 December 2026.

**Intel and Apple silicon.** On Apple silicon, a `linux/arm64` image is native. A `linux/amd64` image uses emulation unless the process is an interpreter script that does not care. Docker Desktop’s Mac install page recommends Rosetta 2 for some optional Darwin/AMD64 tools; Rosetta is not required for ordinary Linux containers. [Install Docker Desktop on Mac](https://docs.docker.com/desktop/setup/install/mac-install/), accessed 25 December 2026. Colima can start with Rosetta (`--vm-type=vz --vz-rosetta`) on Apple silicon, macOS 13+, Colima v0.5.3+. [Colima README](https://raw.githubusercontent.com/abiosoft/colima/main/README.md), accessed 25 December 2026.

**Simplification.** A lab can show “stage A builds, stage B copies one file”. It must not pretend to run a real compiler.

**Failure.** `COPY --from=build` with a misspelt stage name fails the build. A Go or C binary built for the builder’s architecture will not run in a final image of the other architecture. `FROM scratch` has no shell, so `docker exec … sh` fails; that is expected.

### Volumes, bind mounts, tmpfs, Mac file sharing

**Volume.** Docker-managed storage that outlives the container. Preferred for data the container writes. An empty volume mounted on a folder that already has files copies those files into the volume by default. A non-empty volume **hides** files already in the mount path. [Volumes](https://docs.docker.com/engine/storage/volumes/), accessed 25 December 2026. `#containers` already said data belongs in a volume. This chapter teaches named versus anonymous, `docker volume ls`, and the hide-files trap.

**Bind mount.** A host path mounted into the container. Right for source code the reader edits on the Mac. Wrong for a database directory on a Mac, because every write crosses into the VM. Bind mounts are writable by default; use `readonly`. [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), accessed 25 December 2026. On Docker Desktop the daemon is in a Linux VM; Desktop shares host paths into that VM.

**tmpfs.** Memory-backed; gone when the container stops. Use for scratch that must not land on disk. [Volumes](https://docs.docker.com/engine/storage/volumes/), accessed 25 December 2026.

**Mac specifics.** Docker Desktop for Mac defaults the VM memory to 50% of host RAM. By default Desktop shares `/Users`, `/Volumes`, `/private`, `/tmp` and `/var/folders`. A project outside those paths must be added, or the mount is denied. Sharing a whole home folder can make macOS ask for access to personal folders. By default Mac file systems are case-insensitive and Linux is case-sensitive; Desktop requires the original letter case. VirtioFS is the default file-sharing implementation with the Apple Virtualization framework; Docker’s settings page says VirtioFS reduced filesystem-operation time by up to 98% versus older sharing (**LIKELY TO CHANGE**; treat as a vendor claim). gRPC FUSE is the other choice on that VMM. Docker VMM supports only VirtioFS. Volumes docs say volumes are the choice for high-performance I/O; bind mounts are for source the reader edits on the host. [Docker Desktop settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/), [Volumes](https://docs.docker.com/engine/storage/volumes/), [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), all accessed 25 December 2026. Networking overview: with gRPC FUSE the backend process serves files; with virtiofs, Apple’s framework does. [Networking on Docker Desktop](https://docs.docker.com/desktop/features/networking/), accessed 25 December 2026. The chapter may say a database on a bind mount crosses that share. It must not invent a measured slowdown.

**Synchronized file shares.** A cache of host files inside the VM, aimed at trees the page describes as 100,000 files or more. Settings page: available with Pro, Team and Business. The feature page also says to sign in to Docker Desktop. **LIKELY TO CHANGE.** [Synchronized file shares](https://docs.docker.com/desktop/features/synchronized-file-sharing/) and [Desktop settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/), accessed 25 December 2026. Mention only as an optional Desktop feature, not as the taught default.

**Colima.** Default VM: 2 CPUs, 2 GiB memory, 100 GiB disk; mounts and port forwarding included. [Colima README](https://raw.githubusercontent.com/abiosoft/colima/main/README.md), accessed 25 December 2026.

**Failure modes.** Bind-mounting an empty host folder over `/app` hides the image’s application files. Writing a database into the container layer loses it on `docker rm`. On a Mac, bind-mounting `node_modules` from the host can be slow and can mix Darwin and Linux binaries. Anonymous volumes pile up after repeated `docker run -v /data`.

**Simplification.** A lab slider for “bind versus volume” can show a cost number that is a teaching model, not a measured VirtioFS benchmark. Say so. Do not invent timings.

### Networks on a Mac

**Home of the packet path.** `#containers/network` and the `bridgenet` lab already show veth, bridge and MASQUERADE. This chapter teaches Docker’s **user** view: default bridge versus user-defined network, names, publish, Mac limits.

**Default bridge.** On Linux, containers on the default bridge reach each other by IP, not by name. [Networking overview](https://docs.docker.com/engine/network/), accessed 25 December 2026.

**User-defined network.** Containers reach each other by name. Embedded DNS is `127.0.0.11` on a custom network. [Networking overview](https://docs.docker.com/engine/network/), accessed 25 December 2026. `#containers` already said “connect to `db`, not localhost”. Link, then show `docker network create` and `--network`.

**Published ports.** `-p 8080:80` publishes on all host addresses by default. `-p 127.0.0.1:8080:80` keeps it on the host loopback. [Port publishing](https://docs.docker.com/engine/network/port-publishing/), accessed 25 December 2026. Publishing is insecure by default: the port is reachable from outside the host unless an address is given. `#itp-inventory` already teaches this. Link, and keep the rule.

**Compose default network.** Compose creates `<project>_default`. Services find each other by service name. Container IPs change when containers are recreated; names stay. Service-to-service traffic uses the **container** port, not the published host port. [Networking in Compose](https://docs.docker.com/compose/how-tos/networking/), accessed 25 December 2026.

**Mac VM.** Docker Desktop runs Engine in a Linux VM. There is no `docker0` on the Mac itself. The Mac cannot ping container IPs on the Desktop bridge. Published ports are forwarded by `com.docker.backend`. Outbound container traffic appears to firewalls as that process. [Networking on Docker Desktop](https://docs.docker.com/desktop/features/networking/) and [networking how-tos](https://docs.docker.com/desktop/features/networking/networking-how-tos/), accessed 25 December 2026.

**`host.docker.internal`.** Resolves to the host. A container can reach a server on the Mac with that name. [Networking how-tos](https://docs.docker.com/desktop/features/networking/networking-how-tos/), accessed 25 December 2026. Errata E295: on Docker Desktop, binding a Mac service to `127.0.0.1` does **not** guarantee containers cannot reach it, because Desktop may forward `host.docker.internal` to the Mac’s loopback. The chapter must not teach loopback bind as a wall against containers.

**Host networking.** On Linux, `--network host` shares the host network namespace; `-p` is ignored. On Docker Desktop, host networking is opt-in (Desktop 4.34+), TCP and UDP only (layer 4), cannot bind the host’s real interface addresses, and does not work with Enhanced Container Isolation. [Host network driver](https://docs.docker.com/engine/network/drivers/host/), accessed 25 December 2026. The same page, fetched 25 December 2026, still lists “Sign in to your Docker account” as the first enable step. Desktop release notes for **4.35.0** (24 October 2024) say the feature no longer requires sign-in. [Desktop release notes](https://docs.docker.com/desktop/release-notes/), accessed 25 December 2026. **Disputed / LIKELY TO CHANGE.** Do not make host networking the taught path. Teach publish-to-loopback.

**Failure modes.** App connects to `localhost:5432` and misses `db`. App uses the published host port from inside another container. `-p 5432:5432` exposes Postgres on the café Wi-Fi. `network_mode: host` on Desktop does nothing useful until the feature is enabled, and then it is not the Linux meaning of host mode.

### Compose in depth

**What Compose is.** One YAML file for services, networks and volumes; one command starts the set. [Docker Compose](https://docs.docker.com/compose/), accessed 25 December 2026.

**Specification.** The Compose Specification is the current file format. Legacy 2.x/3.x were merged into it. [Compose file reference](https://docs.docker.com/compose/compose-file/), accessed 25 December 2026. The spec defines services, networks, volumes, configs and secrets. A secret is mounted as a file, not baked into the image. [Compose Specification](https://raw.githubusercontent.com/compose-spec/compose-spec/main/spec.md), accessed 25 December 2026.

**`depends_on`.** Short form waits until the dependency has **started**. Long form `condition: service_healthy` waits for the health check. `service_completed_successfully` waits for a one-shot job. [Compose spec, depends_on](https://raw.githubusercontent.com/compose-spec/compose-spec/main/spec.md), accessed 25 December 2026. The book’s `labs/containers/compose.yaml` already uses `service_healthy`. This chapter explains the difference between started and healthy.

**Project name.** Taken from the folder unless set. Resource names are prefixed. [Compose networking](https://docs.docker.com/compose/how-tos/networking/), accessed 25 December 2026.

**Compose v5.** GitHub lists Compose **v5.8.1** (27 November 2026). The coding agent should confirm `docker compose version` on a real machine when the chapter is written. Until then, do not claim a version in chapter prose without a fresh check.

**What `#containers` already did.** One complete Compose file, volume persistence, secret file, loopback publish. This chapter adds: profiles if needed (optional), `docker compose config` to see the merged file, `docker compose logs`, `docker compose ps`, and a fault lab where health never becomes ready.

**Failure.** `depends_on` without a health condition starts the web process before Postgres accepts connections. Password in `environment:` lands in `docker inspect`. `ports: ["5432:5432"]` publishes on all interfaces. `docker compose down -v` deletes the named volume; `down` alone does not.

### Registries

**Registry, repository, tag.** A registry stores images. Docker Hub is the default. Others named by Docker: GHCR, ECR, ACR, Google Artifact Registry. [What is a container?](https://docs.docker.com/get-started/docker-overview/), accessed 25 December 2026. The fetch of that URL returned Docker’s learn page of that title.

**Distribution.** The OCI Distribution Specification is the pull/push API, descended from the Docker Registry HTTP API V2. [distribution-spec](https://raw.githubusercontent.com/opencontainers/distribution-spec/main/spec.md), accessed 25 December 2026. The chapter needs one paragraph: pull fetches a manifest, then missing layers; a layer already present is not downloaded again.

**Pull limits. LIKELY TO CHANGE.** Docker Hub, accessed 25 December 2026, https://docs.docker.com/docker-hub/usage/:

| User type | Pulls per 6 hours |
| --- | --- |
| Unauthenticated | 100 per IPv4 address or IPv6 /64 |
| Personal, authenticated | 200 |
| Pro, Team, Business | Unlimited, subject to fair use |

A separate abuse limit returns `429`. Teach: log in for a higher personal limit; do not hammer Hub from CI without a cache.

**GHCR.** Images at `ghcr.io/NAMESPACE/IMAGE`. First publish defaults to private. Pull by digest is supported. Auth uses a personal access token (classic) with `read:packages` / `write:packages`; never put the token in a Dockerfile or a committed file. [Working with the Container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry), accessed 25 December 2026. Billing page, accessed 25 December 2026: “Container image storage and bandwidth for the Container registry is currently free”, with a promise of one month’s notice before a change. **LIKELY TO CHANGE.** https://docs.github.com/en/billing/concepts/product-billing/github-packages

**Local registry.** Optional, for readers who must not push to a public registry: `docker run -d -p 127.0.0.1:5000:5000 --name registry registry:2` (**UNTESTED**). Teaching point: `localhost:5000/name:tag` is a different registry from Docker Hub. Do not require a Hub account for the core path.

**Offline.** A book-shipped `docker save` archive can be `docker load`ed without a registry (**UNTESTED**). Without a runtime, the reader can still read a shipped manifest sketch and a layer list in the labs.

**Safety.** Do not tell the reader to pull random public images “to see malware”. Official images and the book’s own images only.

### Scanning

**What a scan is.** An inventory of packages (an SBOM) matched against a vulnerability database. Findings age: a scan is a snapshot. Docker Scout does this and also evaluates policies. [Docker Scout](https://docs.docker.com/scout/), accessed 25 December 2026.

**Scout limits. LIKELY TO CHANGE.** Scout overview: a Personal subscription includes up to 1 repository. Quickstart requires `docker login` and enrolment. [Scout](https://docs.docker.com/scout/) and [Scout quickstart](https://docs.docker.com/scout/quickstart/), accessed 25 December 2026. The official Scout quickstart clones `docker/scout-demo-service`, a deliberately vulnerable Node app. **Do not use that demo.** The chapter scans `hello:1` or the project image the reader built.

**Trivy.** Apache-2.0. Latest GitHub release listed: v0.77.0 (1 December 2026). `#cloud` already names `brew install trivy` and `trivy image`. This chapter is the home of reading the report: severity, package, installed version, fixed version, and “from the base image” versus “from your dependency”. Commands **UNTESTED**. Trivy needs a vulnerability database; the first run downloads it. Offline readers get a **shipped sample report** for the book’s image, labelled as a sample, not as a live scan.

**What a scan does not prove.** A clean scan is not “safe”. It means the database had no match at that time. Configuration (root, published ports, secrets in layers) is a separate review. Link `#sec-supply` for supply-chain ideas without re-teaching that chapter.

**Failure.** Scanning `python:3.13` from Hub without pinning; comparing two scans taken months apart as if the image changed; treating LOW findings in a base image as equal to a secret in a layer.

### Debugging

**Order of questions.** Is the engine running? Is the container running? What did it print? What does inspect say about exit code, OOM, mounts, ports, user? Can a second process run inside? What do the layers weigh?

| Question | Command (UNTESTED) | Limit |
| --- | --- | --- |
| What is running? | `docker ps` / `docker ps -a` | Does not show why it died |
| What did it print? | `docker logs` / `docker logs -f --tail 100` | Only stdout/stderr of PID 1, unless the app writes elsewhere. [View container logs](https://docs.docker.com/engine/logging/), [docker logs](https://docs.docker.com/reference/cli/docker/container/logs/), accessed 25 December 2026 |
| Why did it exit? | `docker inspect` | JSON; secrets in env show up here |
| What is inside? | `docker exec -it NAME sh` | Fails if the container is not running, or is paused, or the image has no shell. [docker exec](https://docs.docker.com/reference/cli/docker/container/exec/), accessed 25 December 2026 |
| What is each layer? | `docker history` | Does not list every file; dive does, if installed |
| What is it using? | `docker stats --no-stream` | Live numbers; iTERMiNAL Containers panel has **no stats** (`docs/itp-facts.md`) |
| Compose | `docker compose ps`, `docker compose logs` | Same limits |

**Exit codes to teach, with links.** 137 and OOM: `#containers/limits`. Ten-second stop: `#containers/rollout`. Bind address: `#containers/containers`.

**iTERMiNAL.** Containers panel: list, Compose groups, port chips, Inspect → Data panel, logs and shell in new tabs. Ordinary commands beside each. Panel is local only.

**Common debug mistakes.** `docker exec` on a stopped container. Looking at `docker logs` when the process writes only to a file. Rebuilding when the fault is a missing volume. Publishing a port and curling the container port on the Mac.

### macOS install routes (facts only; default is a Gotti question)

`#containers` already names three ways to get the `docker` command: Docker Desktop, OrbStack and Colima. Colima: `brew install colima docker`, then `colima start`. Check Desktop licence terms before work use.

**Docker Desktop licence, as the docs stated on 25 December 2026. LIKELY TO CHANGE.** Free for small businesses (fewer than 250 employees **and** less than $10 million annual revenue), personal use, education, and non-commercial open source. Paid subscription otherwise, including government entities. Pro, Team and Business include Desktop. Sources: [Desktop licence](https://docs.docker.com/subscription/desktop-license/) and [Mac install](https://docs.docker.com/desktop/setup/install/mac-install/). Desktop 4.103.0 install on current docs: CLI under `$HOME/.docker/bin`, default socket not created, no password for the default path.

**Engine install page contradiction.** [Install Docker Engine](https://docs.docker.com/engine/install/), accessed 25 December 2026, says Engine is Apache-2.0, and also says commercial use of Docker Engine **obtained via Docker Desktop** in larger enterprises needs a paid subscription. Record both sentences. Do not flatten them.

**Colima.** MIT. Intel and Apple silicon. Docker runtime needs the Docker client (`brew install docker`). [Colima README](https://raw.githubusercontent.com/abiosoft/colima/main/README.md).

**OrbStack.** Docs: alternative to Docker Desktop; runs containers and Linux machines. Pricing page: free for personal non-commercial use; Pro $8/user/month. [OrbStack docs](https://orbstack.dev/docs), [pricing](https://orbstack.dev/pricing). **LIKELY TO CHANGE.**

**Podman.** On Mac, a Podman machine is a Linux VM; `podman machine init` and `podman machine start`. Listens for Docker API clients. Homebrew install is “not recommended” by Podman’s own page; the pkg installer is recommended. [Podman installation](https://podman.io/docs/installation). Licence Apache-2.0. iTERMiNAL Containers can talk to `podman`.

**Apple `container`.** Not Docker. Apple silicon, macOS 26+. Already mentioned in `#containers/byhand`. This chapter should not switch the taught CLI to `container`.

**System requirements, Desktop Mac.** Supported: current and two previous major macOS releases. At least 4 GB RAM. [Mac install](https://docs.docker.com/desktop/setup/install/mac-install/).

### Runtime spec, one paragraph only

The OCI Runtime Specification defines `config.json` and the lifecycle of a container bundle. Namespaces and cgroups are how a Linux runtime realises that bundle. [runtime-spec](https://raw.githubusercontent.com/opencontainers/runtime-spec/main/spec.md), v1.3.0. The chapter may name the spec once and link `#containers` for the kernel mechanisms. Do not teach `runc`.

### What is simplified in every lab

In-page labs do not talk to a real daemon. They model cache keys, layer stacks, DNS names and scan tables with fixed data. Real Desktop networking, VirtioFS and Hub rate limits are described in prose and in See it for real, not simulated as if the numbers were measured.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

**A labelled crate in a bonded warehouse.**

- The **image** is a sealed crate with a contents list on the lid (the config) and a fingerprint (the digest).
- Each **layer** is a tray stacked in the crate. You do not rewrite a tray; you add a new one.
- The **writable layer** is a blotter on top of the stack. Throw the running crate away and the blotter goes with it.
- A **volume** is a locker in the warehouse that outlives any one crate.
- A **bind mount** is a hatch from the crate into a folder on your desk. On a Mac the warehouse is in another building (the Linux VM), so every trip through the hatch costs more than a trip inside the warehouse.
- A **registry** is the shipping office. A tag is a chalk name on a crate; the chalk can be rubbed out and written on another crate. The fingerprint cannot.
- A **user-defined network** is a corridor where crates call each other by the names on their lids, not by remembering which bay they stood in yesterday.

**Where it breaks.** A crate does not share a kernel with the warehouse; a container does. The warehouse does not copy a file the first time you write it; OverlayFS does. A hatch on a Mac is not a Linux bind mount; it is a file share into a VM. Scanning the crate’s parts list is not the same as watching the crate while it runs. Carry the analogy, and say these breaks in the same sections.

### Pictures (ASCII or book art; coding agent chooses the medium)

1. Opening picture: layer stack, writable blotter, volume locker, Mac desk, VM wall.
2. Image name anatomy: `registry / namespace / repository : tag @ digest`.
3. Cache invalidation: two Dockerfiles side by side; after a one-line source change, mark which steps re-run.
4. Multi-stage: compiler stage on the left, thin runtime stage on the right, one arrow for the copied binary.
5. Volume versus bind versus tmpfs: three columns, what survives `rm`, where the bytes live on a Mac.
6. Compose project: `web` and `db` on one network, host seeing only `127.0.0.1:8080`.
7. Debug ladder: engine → `ps -a` → `logs` → `inspect` → `exec` → `history`.

All pictures original. Do not copy Docker’s layer diagrams.

### Accessibility rules for every lab

- Works offline. No network call.
- Keyboard: Tab between controls, Enter or Space to activate, arrow keys where a list or slider is used, visible focus.
- Phone (about 390 px): one column; no control that needs hover.
- Light and dark: text and state colours meet contrast; do not rely on colour alone (add a word or a pattern).
- Reduced motion: no animation required to understand the result; a step button replaces any autoplay.
- Say when the lab is a simplified model.

### Lab 1 — Name, tag and digest (comparison)

- **Kind:** comparison.
- **Teaches:** a tag can move; a digest names bytes; architecture is part of what you run.
- **Reader controls:** pick “pull by tag” or “pull by digest”; pick host `arm64` or `amd64`; toggle “publisher moved the tag”.
- **On screen:** two columns, “what you asked for” and “what you got”; a warning when the tag now points at other bytes; a second warning when the image has no variant for the host.
- **Rules / data:** fixed table of three images: `hello:1` digest D1 architecture arm64; `hello:1` after move digest D2; `legacy:1` amd64 only. Digest match is string equality of the digest the reader pinned. Emulation is shown as “would run under emulation”, not as a speed number.
- **Failure to discover:** pinning `latest` and turning “publisher moved the tag” on.
- **Sketch:**
  ```
  [ host: arm64 | amd64 ]   [ pull by tag | pull by digest ]
  Asked: hello:1     Got: digest D1  linux/arm64
  Tag moved: yes     Got: digest D2  (tag no longer means D1)
  ```
- **Keyboard / phone / themes / motion:** as the shared rules. Comparison columns stack on a phone.
- **Offline:** yes.
- **Simplified:** yes. Digests in the lab are short labels, not real SHA-256 values.

### Lab 2 — Dockerfile order and context (drag-and-drop)

- **Kind:** drag-and-drop.
- **Teaches:** context, `.dockerignore`, copy lock file before source, never copy `.env`.
- **Reader controls:** drag instruction cards into order; tick ignore patterns; toggle “`.env` in the folder”.
- **On screen:** the ordered Dockerfile; a context size in teaching units; a red mark if `.env` is still in the context or is `COPY`ed.
- **Rules / data:** cards: `FROM`, `COPY requirements.txt`, `RUN pip install`, `COPY . .`, `COPY .env .`, `USER`, `CMD`. Ignore patterns: `.env`, `.git`, `__pycache__`. Context size: start 40 units; `.git` is 30; `.env` is 1 and is a secret. `COPY . .` before install marks cache “source change rebuilds install”.
- **Failure to discover:** leave `.env` unignored and `COPY . .`.
- **Sketch:**
  ```
  Context files: app.py  requirements.txt  .env  .git/
  Ignore: [ ] .env  [ ] .git
  Dockerfile order:  (drag)
  Result: context 40 | secret in context: YES
  ```
- **Keyboard:** cards in a list; Move up / Move down buttons as well as drag.
- **Phone:** buttons, not drag-only.
- **Simplified:** sizes are teaching units, not bytes from a real build.

### Lab 3 — Cache invalidation (step-through)

- **Kind:** step-through.
- **Teaches:** first changed instruction invalidates everything after it; cache mounts speed a rebuild but are not layers.
- **Reader controls:** Next / Back; choose careless or careful order; “change app.py”; “change requirements.txt”; toggle a pip cache mount.
- **On screen:** each instruction marked CACHED or RUN; a running total of teaching seconds.
- **Rules / data:** seconds: `FROM` 0, `COPY` 1, `RUN pip` 40, `COPY app` 1, `CMD` 0. Cache mount: if `RUN pip` re-runs, cost is 8 instead of 40. Key = hash of previous key + instruction text + copied file contents (same idea as the existing `#containers` model, new UI). Careful order: copy requirements, install, copy app. Careless: copy all, then install.
- **Failure to discover:** careless order, then change `app.py`; install runs again.
- **Sketch:**
  ```
  Step 3 / 5   RUN pip install …
  Status: RUN (requirements.txt changed)
  Time so far: 41 teaching seconds
  [ Back ] [ Next ]
  ```
- **Reduced motion:** no animated progress bar required.
- **Simplified:** seconds are invented teaching weights, not measured builds. Say so.

### Lab 4 — Multi-stage size (slider)

- **Kind:** slider.
- **Teaches:** the runtime image keeps the artefact and drops the compiler; a second slider shows native versus emulated platform.
- **Reader controls:** slider 1: “how much of the build stage is copied” from “binary only” to “whole build tree”; slider 2: host architecture versus image architecture.
- **On screen:** final image size in teaching megabytes; a line “runs natively” or “needs emulation”.
- **Rules / data:** build stage 800; binary 12; runtime base 40. Copied set: binary only → 52; binary + sources → 120; whole tree → 840. Architecture match → native; mismatch → emulation. No fake timings.
- **Failure to discover:** copy the whole build tree; the “small image” claim fails.
- **Sketch:**
  ```
  Copy from build stage: [binary ----o---- whole tree]
  Final size: 52
  Platform: image arm64, host amd64 → emulation
  ```
- **Simplified:** sizes are a model. Real `python:3.13-slim` is not 40 MB; do not print a real size unless it was measured on the day.

### Lab 5 — Volume, bind, tmpfs (simulator)

- **Kind:** simulator.
- **Teaches:** what survives container removal; bind hides files; Mac cost of bind for a database.
- **Reader controls:** choose mount type; write a row; `docker rm` the container; start a new one; toggle “this is a Mac”.
- **On screen:** three stores: image files, mount, Mac folder. After remove, the row is still in a named volume, gone from tmpfs and from the writable layer, still in the bind folder.
- **Rules / data:** writable layer discarded on remove. Named volume kept. Anonymous volume kept unless the container was started with `--rm`. tmpfs discarded. Bind: data lives in the Mac folder; if the mount path in the image had files, they are hidden. Mac + bind + “database” shows a note: prefer a volume; the note is qualitative.
- **Failure to discover:** store the visits table on the writable layer, remove the container, count is gone.
- **Sketch:**
  ```
  Mount: ( ) none  ( ) volume  ( ) bind  ( ) tmpfs
  visits = 3
  [ Remove container ] [ New container ]
  After new container: visits = 0     volume would have kept 3
  ```
- **Simplified:** no real filesystem. Mac cost is a sentence, not a benchmark.

### Lab 6 — Names and published ports (fault to diagnose)

- **Kind:** fault to diagnose.
- **Teaches:** `localhost` is the container; service name; container port versus host port; `127.0.0.1` publish.
- **Reader controls:** pick a client (Mac browser, `web` container, `db` container); pick a target string; toggle Compose DNS on or off; toggle publish address.
- **On screen:** success or a named failure: “connection refused on loopback”, “name not found”, “published on all interfaces”.
- **Rules / data:** services `web` and `db` on network `notes_default` when DNS is on. `db` listens on 5432 inside. Host publish `127.0.0.1:5433:5432` or `5433:5432`. From `web`, `db:5432` works iff DNS is on. From `web`, `localhost:5432` always fails. From the Mac, `127.0.0.1:5433` works iff a publish exists. From `web`, `127.0.0.1:5433` fails (that port is on the host).
- **Failure to discover:** `web` uses `localhost:5432`.
- **Sketch:**
  ```
  Who connects? [ web container ]
  Target: localhost:5432
  Result: refused. Inside web, localhost is web.
  Try db:5432
  ```
- **Simplified:** no real packets. `#containers/bridgenet` remains the packet lab.

### Lab 7 — Compose health and secrets (step-through)

- **Kind:** step-through, with a fault.
- **Teaches:** started versus healthy; secret as a file; `down` versus `down -v`.
- **Reader controls:** step `up`; choose `depends_on` short or `service_healthy`; choose password in `environment` or in a secret file; choose `down` or `down -v`.
- **On screen:** timeline of `db` starting, becoming healthy, `web` starting; inspect view that either shows `POSTGRES_PASSWORD=…` or `/run/secrets/db_password`; after `down -v`, volume gone.
- **Rules / data:** `db` becomes healthy at step 3. Short `depends_on`: `web` starts at step 2 and fails its first connect. `service_healthy`: `web` starts at step 4 and succeeds. Env password appears in the inspect sketch. Secret file does not appear in the image-history sketch. `down` keeps volume `data`. `down -v` deletes it.
- **Failure to discover:** short `depends_on` and a slow database.
- **Sketch:**
  ```
  t1 db: starting
  t2 web: starting   connect db: fail
  t3 db: healthy
  [ use service_healthy and replay ]
  ```
- **Simplified:** health is a timer, not a real `pg_isready`.

### Lab 8 — Read a scan of the book’s image (comparison / fault)

- **Kind:** comparison, plus a fault to diagnose.
- **Teaches:** base-image findings versus your package; a fixed version; a scan is not a root-user check.
- **Reader controls:** switch image “fat-root” versus “hello:1”; filter severity; tick “also check USER and published ports”.
- **On screen:** a findings table with invented CVE-like IDs that are **clearly labelled as lab fixtures, not real CVEs**; a second panel for USER and ports.
- **Rules / data:** fixture table only. Fat image: 2 HIGH in the base, 1 HIGH in an old library, USER root, port published on `0.0.0.0`. `hello:1` fixture: fewer base findings, USER 10001, publish on `127.0.0.1`. Checking USER is independent of the CVE table.
- **Failure to discover:** declare the fat image fine because the reader only looked at application packages; miss USER root.
- **Sketch:**
  ```
  Image: fat-root
  HIGH  FIXTURE-0001  base package openssl  fixed in …
  USER: root          Ports: 0.0.0.0:8080
  ```
- **Safety:** no real exploit, no public malware image, no live Hub pull.
- **Simplified:** fixture IDs must not look like real CVE numbers. Use a prefix such as `FIXTURE-`.

Eight labs. Kinds: comparison, drag-and-drop, step-through, slider, simulator, fault to diagnose. Step-through appears twice with different jobs (cache; Compose). That is allowed: the required list is “different kinds”, not “each kind once”.

---

## 6. Exercises and checkpoint questions with answers

Every exercise needs hints that move one step, a solution, and a `why`. Coding exercises need a starter that fails the check. Commands **UNTESTED**.

### Python exercise A — Cache keys

**Task.** Write `rebuilds(lines, changed)`. `lines` is a list of `(instruction, content_token)`. `changed` is the index of the first instruction whose content token differs on the second build. Return the list of indices that run on the second build. Instructions before `changed` are cached. From `changed` onward, every instruction runs.

**Hint.** The cache is a prefix. The first miss ends the prefix.

**Solution sketch.** Indices `i` where `i >= changed`.

**Why.** This is the rule from the build-cache page: a change invalidates that step and every later step.

**Starter.** Return every index, which fails a check that expects a suffix.

### Python exercise B — Publish string

**Task.** Write `who_can_reach(publish)`. `publish` is `None`, or `"8080:80"`, or `"127.0.0.1:8080:80"`. Return `"nobody outside the container network"`, `"this Mac only"`, or `"any host that can route to this Mac"`.

**Hint.** Three fields mean a host address was written. Two fields mean all addresses.

**Why.** Default publish is not loopback. [Port publishing](https://docs.docker.com/engine/network/port-publishing/), accessed 25 December 2026.

### Terminal / thinking 1

**Task.** From a folder with the book’s `hello` files, write the two commands that build `hello:1` and run it on `127.0.0.1:8080`. **UNTESTED.**

**Answer.** `docker build -t hello:1 .` then `docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1`.

**Hint.** The name and the tag are separate from the publish address.

**Why.** Same commands as `#containers`; here they are recall before the deeper work.

### Terminal / thinking 2

**Task.** A build copies the whole tree, then installs packages. Name the one-line reorder that keeps the install cached when only `app.py` changes.

**Answer.** Copy `requirements.txt` (or the lock file) and install, then copy the rest.

**Why.** Cache invalidation from the first changed instruction.

### Terminal / thinking 3

**Task.** `docker ps` shows the container `Up`, but `curl http://127.0.0.1:8080` fails. Give two inspect or log commands that distinguish “process died after start” from “published the wrong port”. **UNTESTED.**

**Answer.** `docker logs NAME` and `docker inspect` of the port bindings (or `docker ps` PORTS column). Exact format flags may vary; the point is logs versus published ports.

**Why.** Debugging is a ladder, not a rebuild.

### Terminal / thinking 4

**Task.** Why does `COPY secret.pem .` followed later by `RUN rm secret.pem` still leak?

**Answer.** The delete writes a whiteout in a later layer; the bytes remain in the earlier layer and in `docker save`.

**Why.** OverlayFS whiteouts; `#containers` gotcha. This exercise checks the reader can say it without looking.

### Terminal / thinking 5

**Task.** On a Mac, a teammate bind-mounts the Postgres data folder from `~/pgdata` and says it is slow. What should they use instead, and why?

**Answer.** A named volume. The database files then live in the Linux VM. A bind mount crosses the file share on every write.

**Why.** Desktop docs: volumes for non-code data. Qualitative, not a measured timing.

### Checkpoint (8 questions)

1. **A tag `app:1` was rebuilt and pushed. You still have the old digest. Which pull gives you yesterday’s bytes?**  
   Answer: pull by digest.  
   Why: tags move; digests do not.

2. **Which instruction runs at build time?**  
   Options: `CMD` / `RUN`. Answer: `RUN`.  
   Why: `CMD` is the default run command.

3. **`CMD python app.py` without brackets. What is PID 1?**  
   Answer: a shell.  
   Why: shell form. Signals may not reach Python.

4. **You change one line of `app.py`. The Dockerfile copies the whole tree, then runs `pip install`. What happens?**  
   Answer: install runs again.  
   Why: cache prefix broken at `COPY . .`.

5. **Inside the `web` container, where does `localhost:5432` go?**  
   Answer: to `web` itself.  
   Why: network namespace; `#containers` already taught this; this chapter uses it.

6. **`ports: ["5432:5432"]` in Compose. Who can try to connect?**  
   Answer: any host that can reach this Mac’s addresses, unless a firewall stops them.  
   Why: default publish is all interfaces.

7. **`docker compose down` then `up`. Is the named volume still there?**  
   Answer: yes, unless `-v` was used.  
   Why: volumes outlive containers.

8. **A scan of your image reports no HIGH findings. May you run it as root on `0.0.0.0`?**  
   Answer: no. A scan is a package snapshot, not a configuration review.  
   Why: scanning section.

---

## 7. The project

**Question.** Why is this image huge, slow to build and running as root?

**Level.** Intermediate.  
**Time.** 75 minutes (project time, not in the 180).  
**Needs.** This chapter, `#containers`, a container runtime **or** the offline pack below.

### Files the project should ship (coding agent chooses names and folders)

- A poor Dockerfile: full `python:3.13` or similar large base, `COPY . .` first, install after, no `.dockerignore`, runs as root, shell-form `CMD`, a dummy `.env` that must **not** contain a real secret (use a clearly fake value such as `not-a-real-secret`).
- A corrected Dockerfile and `.dockerignore`.
- A tiny app that reads no secret, listens on `0.0.0.0:8080`, handles `SIGTERM` if the chapter wants a stop test.
- Sample outputs for the offline path: a **sketch** of `docker history`, a **fixture** scan report, a **sketch** of `docker inspect` User and Ports. Label every sketch: not a captured run.
- Optional: `docker save` archive of the two images, if Gotti allows shipping image tarballs. Size and licence of base layers need a decision.

Never put a real key, token or password in the files.

### Loop

1. **Question.** Write the question and the scope: the shipped folder; images the reader builds; no other hosts.
2. **Collect.** Hash the shipped files (`shasum -a 256`). If a runtime exists, build both images and save `docker history`, `docker inspect` and, if installed, `trivy image` output. Record times. Commands **UNTESTED**.
3. **Inspect.** Size, layer order, USER, CMD form, ports, whether `.env` entered the context. In iTERMiNAL, the Containers panel lists the running container, port chips and Inspect JSON in the Data panel, as P06 documents. Beside that: `docker ps --format …` and `docker inspect`.
4. **Explain.** Three findings: size (base + leftover build files), speed (cache order), root (no `USER`). Point at the evidence line for each.
5. **Report.** One page: answer, findings in fix order, what was fine, what could not be checked (for example “Trivy database not downloaded”, or “no runtime; used the shipped sketches”).

### Expected evidence

- History or the sketch shows a large base and a copy of the whole tree.
- A one-line app change rebuilds the install on the poor file and not on the corrected file.
- Inspect shows User empty or `root` on the poor image, and a non-root user on the corrected image.
- The fake `.env` is absent from the corrected context because of `.dockerignore`.

### Rubric

| Grade | What is there |
| --- | --- |
| Pass | Three findings, each with evidence; corrected image runs as non-root; report says what was not checked |
| Strong | Cache rebuild shown before and after; publish limited to `127.0.0.1`; scan or fixture read without treating zero findings as “safe” |
| Fail | Secrets invented and committed; public untrusted images pulled; claims of command output that was not run |

### Stretch

Multi-stage or a slimmer base; `docker history` before and after; optional Trivy on the reader’s own two images only. No Hub push required.

### Offline route (no container runtime)

The reader can still: read both Dockerfiles; do every in-page lab; work the Python exercises; read the shipped history, inspect and scan **sketches**; write the report from those sketches.

The reader cannot: build, run, `exec`, scan live, or open the Containers panel against a real engine. The report must say so under “what I could not check”.

### iTERMiNAL

Use only: Containers panel (list, Compose groups, port chips, Inspect → Data panel, logs/shell in new tabs). Ordinary commands beside each. Do not claim stats, image build, or registry push in that panel. `docs/itp-facts.md`: local only, no stats.

---

## 8. Risks, disputed points and anything you could not verify

### Could not verify, or fetch failed

| Item | What happened | Consequence |
| --- | --- | --- |
| `https://docs.docker.com/desktop/features/networking/host-networking/` | 404 | Used [host network driver](https://docs.docker.com/engine/network/drivers/host/) instead |
| `https://docs.docker.com/desktop/use-desktop/networking/` | 404 | Used current Desktop networking URLs |
| `https://docs.docker.com/compose/releases/` | 404 | Used GitHub Compose releases |
| `https://docs.docker.com/desktop/features/virtiofs/` | 404 | Used Desktop settings and networking overview |
| `https://docs.docker.com/build/concepts/dockerignore/` | 404 | Used `.dockerignore` section on the build-context page |
| `https://trivy.dev/latest/getting-started/installation/` | 404 | Version from GitHub releases; install method from `#cloud` (`brew install trivy`) is **UNTESTED** here |
| OCI `VERSION` files on `main` | 404 | Used GitHub release tags v1.1.1 and v1.3.0 |
| GitHub HTML for `dive`, Colima repo page, apple/container repo page, Trivy repo page | Fetch returned almost no README | Used raw README URLs where they existed; dive facts from raw README |
| Compose Specification version number | compose-spec.io and the spec text did not show a single version stamp in the fetch | Do not cite a Compose spec version until checked |
| Whether this VM has Docker | Not tested; brief forbids inventing runs | All commands UNTESTED |
| Real sizes of `python:3.13` versus `python:3.13-slim` | Not measured | Labs use teaching units only |
| Current Python official image tag | Book uses `python:3.13-slim`; not re-checked on Hub | Coding agent must check the tag on the day of writing |
| Host-network sign-in requirement | Host-driver page, fetched 25 December 2026, still says sign in. Desktop 4.35.0 notes (24 October 2024) say sign-in is no longer required. | Treat as disputed; do not teach host mode as required |
| `ARG` and secrets | Build-secrets page says `ARG` and `ENV` persist in the final image. Dockerfile reference says `ARG` is not persisted in the final image. | Teach: never put a secret in either. Do not flatten the two sentences. |
| `https://docs.docker.com/get-started/docker-overview/` | Fetch returned Docker’s “What is a container?” learn page, which covers image names, tags and digests | Cite that page for those naming facts; do not treat the old overview URL as unchanged |
| Desktop “98%” VirtioFS claim | Vendor sentence on the settings page | Quote as a vendor claim, LIKELY TO CHANGE, or omit the number |
| Podman Desktop licence and price | Not fetched | Do not state Podman Desktop pricing |
| Colima file-share implementation details | Docs home page only | Do not invent Colima mount performance numbers |
| Apple `container` licence | README fetched; licence file not fetched | Say “see the repository”; do not invent the licence |
| dive current version | README fetched; latest release number not fetched | “install with Homebrew” only if the coding agent checks |
| Whether Scout can scan a local image without a paid plan | Overview says Personal includes 1 repository; local-image behaviour not fully read | Prefer Trivy for the taught scan; Scout as optional and account-bound |
| GHCR “currently free” | Billing page sentence | LIKELY TO CHANGE |
| Engine 29.10.2 versus whatever Desktop 4.103.0 ships | Not compared | Chapter should say “check `docker version`”, not pin a Desktop-to-Engine pair |

### Risks

- Licence wording is easy to get wrong. Desktop, Engine-via-Desktop, OrbStack and Colima differ. Leave the default runtime to Gotti.
- macOS file sharing and host networking change between Desktop versions.
- Scan databases change daily. Never freeze a CVE list in the chapter except as labelled fixtures.
- Shipping image tarballs may be large and may redistribute base-image layers. Ask Gotti.
- The existing `#containers` chapter already teaches a first Dockerfile. If this chapter repeats that lesson, the book grows without depth.
- `#cloud` already asks for a Trivy scan. After this chapter exists, Cloud should link here.
- E295: do not teach Mac loopback bind as isolation from containers.

### Disputed or easy to oversimplify

- “Containers are lightweight VMs” — false on Linux; on a Mac the **engine** is in a VM, the container still shares that VM’s kernel. Apple `container` is the exception: one VM per container.
- “`EXPOSE` publishes a port” — false.
- “`depends_on` waits for the database to be ready” — only with a health condition.
- “Deleting a secret in a later layer removes it” — false.
- “A clean scan means the image is safe” — false.

---

## 9. Handoff to the coding agent

Do not choose Python module names, lab IDs, heading IDs or widget file structure. Those are yours. Do not commit from this brief’s authoring turn; that is a later task.

### Deliverables

1. **Chapter shell** in the book’s shape, British spelling, terms explained at first use. Finish test: goals, needs, opening, sections, common mistakes, In short, Practice, command reference, See it for real, key terms, link onward.
2. **Opening situation and opening picture** as specified in sections 4 and 5. Finish test: a reader can point at the huge image, the slow rebuild and the root user before any instruction list.
3. **Section: images, names, tags, digests.** Finish test: reader can split a full name and say why a digest is safer than `latest`. Links `#containers` for image versus container.
4. **Lab 1** (comparison). Finish test: lab spec in section 5, offline, keyboard, phone, both themes, reduced motion.
5. **Section: Dockerfiles.** Finish test: exec versus shell, `USER`, context, `.dockerignore`, no secrets. Starts from `labs/containers/hello`, does not replace `#containers`.
6. **Lab 2** (drag-and-drop). Finish test: moving `COPY . .` before install, or leaving `.env` in the context, produces the named failure.
7. **Section: layers and cache.** Finish test: invalidation rule, leftover secret, `docker history`, link to `#containers` OverlayFS lab. No second OverlayFS lecture.
8. **Lab 3** (step-through cache). Finish test: careless order plus an `app.py` change re-runs install; teaching seconds labelled as a model.
9. **Runnable cache model** (counts as a runnable, not as a lab). Finish test: program runs in the page; output matches the model’s rules.
10. **Section: multi-stage and platforms.** Finish test: `COPY --from`, `--target`, amd64 versus arm64, emulation named as slower without fake timings.
11. **Lab 4** (slider). Finish test: copying the whole build tree inflates the final size.
12. **Section: volumes, binds, tmpfs, Mac sharing.** Finish test: three-way choice; Mac VM and file-share cost; databases in volumes.
13. **Lab 5** (simulator). Finish test: data on the writable layer disappears after remove; named volume keeps it.
14. **Section: networks.** Finish test: user-defined DNS, publish address, Mac has no `docker0`, host mode limits, E295 sentence, link to `#containers/network` and `#itp-inventory`.
15. **Lab 6** (fault). Finish test: `localhost:5432` from `web` fails; `db:5432` works when DNS is on.
16. **Section: Compose.** Finish test: started versus healthy; secrets as files; `down` versus `down -v`; reuse or extend `labs/containers/compose.yaml` without contradicting it.
17. **Lab 7** (Compose step-through). Finish test: short `depends_on` fails the first connect; `service_healthy` waits.
18. **Section: registries.** Finish test: Hub as default; tag versus digest; pull limits marked LIKELY TO CHANGE with date; no required public push; optional local registry; tokens never in files.
19. **Section: scanning.** Finish test: scan only own or book images; fixture IDs for the lab; Trivy as the local tool already named in `#cloud`; Scout optional and account-bound; clean scan ≠ safe config.
20. **Lab 8** (scan comparison). Finish test: reader can miss USER root if they only read package findings; fixture IDs are not real CVEs.
21. **Section: debugging.** Finish test: ladder `ps` / `logs` / `inspect` / `exec` / `history` / `stats`; Containers panel only as documented; `stats` has an ordinary command because the panel has no stats.
22. **Common mistakes, In short, command reference, See it for real, key terms.** Finish test: See it for real uses `hello:1` and the reader’s own history; every command UNTESTED until the author runs it and stores real output.
23. **Two Python exercises** with starter, check, hints, why. Finish test: starter fails; solution passes.
24. **Five terminal or thinking exercises** with hints, solution, why. Finish test: answers match section 6.
25. **Eight checkpoint questions** with why. Finish test: each answer is prepared by the chapter or by a named earlier section.
26. **Project** as section 7, including offline sketches. Finish test: loop question–collect–inspect–explain–report; rubric; no real secrets; Containers panel only with ordinary commands beside it.
27. **Offline pack.** Finish test: a reader with no runtime can finish labs, exercises and a report that admits what was not run.
28. **Links** to `#containers`, `#cloud`, `#itp-inventory`, `#itp-intro`, and `#devtools` only if an HTTP page is opened. Finish test: no re-teaching of namespaces, cgroups, Kubernetes or browser DevTools.
29. **Time recount** with the book’s formula after the chapter exists. Finish test: total inside 160–180, project excluded. The brief’s planned total is 180.0.
30. **Curriculum map and placements** — lead-only files. Finish test: coding agent writes a note for the lead; does not edit `data/parts.json`, `data/placements.json` or generated wiki tables.

### Dependencies

- 1 before everything.
- 2 before 3.
- 3 before 4.
- 5 before 6; 5 after 3.
- 7 after 5; 8 and 9 after 7.
- 10 after 7; 11 after 10.
- 12 after 7; 13 after 12.
- 14 after 12; 14 needs `#containers/network` to exist (it does); 15 after 14.
- 16 after 14; 17 after 16.
- 18 after 3.
- 19 after 7 and 18; 20 after 19.
- 21 after 14, 16 and 19.
- 22 after 21.
- 23–25 after the sections they test.
- 26 after 21 and 22.
- 27 after 26.
- 28 throughout.
- 29 after the text is stable.
- 30 last, and only as a note unless the lead asks.

### Questions only Gotti can answer

1. Should the taught default on macOS be Docker Desktop, Colima, OrbStack, or “any of the three `#containers` already names”?
2. May the chapter assume a container runtime is installed, or must every See-it-for-real step have an offline twin?
3. What licence wording should the chapter use for Docker Desktop, given the Desktop page and the Engine install page?
4. Where exactly does the chapter sit: after `#containers` and before `#cloud`?
5. What chapter ID and title?
6. May the project ship `docker save` tarballs of images built from official bases?
7. Is Trivy the taught scanner, with Scout optional, or the reverse?
8. Should Compose teaching follow Compose v5 (`docker compose`) only?
9. May the chapter mention Apple `container` again, or only link `#containers/byhand`?
10. Should `#cloud`’s Trivy step become a link to this chapter in the same change, or later?
11. Is the third `needs` chapter `#files` or `#os-internals`?
12. What stated project time, if 75 minutes is wrong?

---

*End of brief. Docker only. No other topic.*
