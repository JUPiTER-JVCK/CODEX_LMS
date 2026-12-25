# Research brief: Docker in Depth

This file is a research brief for a later coding agent. It is not the finished chapter. The prose of the brief uses British spelling. Most commands below are **UNTESTED**. The research machine ran a few client commands and one failed `colima start`; those results are in section 8, and they are not a substitute for a run on the author’s Mac. Any other output shown is a **sketch of structure**, not a captured run.

Access date for sources fetched for this revision: **25 December 2026** (America/New_York). Earlier fetches for the first draft used the same date; where a page was not re-fetched, the first-draft access date still stands and is named in section 4.

Chapter identity, decided by Gotti: ID `docker`, title **Docker in Depth**. It sits after `#containers` and before `#cloud`.

---

## 1. Goals, prerequisites and position in the book

### Position

This is a **new chapter** in Servers and Cloud.

- Previous chapter: **Containers and Kubernetes from the Inside** (`#containers`, currently chapter 079). That chapter is the home of namespaces, cgroups, a first build and run, a short note on layers and cache, a Compose file, and Kubernetes. It is also the home of the ten-second stop of `labapi`.
- Next chapter: **Cloud Computing** (`#cloud`, currently chapter 080).
- Reading-order number is not chosen here. The curriculum map is a lead-only file.

The new chapter **links** to `#containers` for namespaces, cgroups, Kubernetes, and Apple’s `container`. It does not re-teach them. At most two sentences and a link (`CLAUDE.md`, rule 3).

### After this chapter the reader can

- Read an image name as registry, repository and tag, and pin a digest when the bytes must not change.
- Choose a base: full, slim, Alpine, distroless, or a hardened image, and say what each costs in size, libc, wheels and debuggability.
- Write a Dockerfile a careful colleague would accept: trusted base, `.dockerignore`, cache-friendly order, non-root user, exec-form start command, no secrets in layers, in `ARG`, or in `ENV`.
- Say why `docker stop` can still take about ten seconds after the start command is in exec form: PID 1 ignores `SIGTERM` unless the program handles it, or an init such as `--init` receives the signal.
- Predict which layers rebuild after a change, and say why a later `RUN rm` does not remove a secret from an earlier layer.
- Split a build into stages so the shipped image holds the artefact and not the compiler.
- Say that a `linux/amd64` image on Apple silicon always needs emulation, including a script, because the interpreter in that image is itself amd64.
- Choose a named volume, a bind mount or a tmpfs, and say what each does on a Mac where the engine lives in a Linux virtual machine.
- Put two services on a user-defined network, reach them by name, and publish a port only on `127.0.0.1` when that is what is meant.
- Write a Compose file with `docker compose` that waits for health, keeps data in a volume, and never puts a password in the image.
- Run a local registry as `registry:3` on host port 5001, because TCP 5000 on macOS is AirPlay.
- Install Trivy at a pinned version from a trusted channel, scan **only** an image the reader built or the book shipped, and say why a clean scan is not a configuration review. Scout is optional.
- Run with less privilege: treat the Docker socket as root on the engine, and use `--cap-drop`, `--read-only` and `no-new-privileges`.
- See disk use with `docker system df`, say what each prune deletes, and choose a restart policy.
- Debug a stopped or unreachable container with `ps`, `logs`, `inspect`, `exec`, `history` and `stats`.

### Before this chapter

`needs`, decided:

1. `#containers` — first Docker commands, image versus container, the Mac Linux VM, Compose at first sight, the `labapi` stop.
2. `#servers` — a service, a bind address, a port.
3. `#files` — folders, permissions.

Ports (`#ports`) and HTTP (`#http`) are links, not `needs` slots.

### Time and level

- Planned chapter time: **170 minutes**, inside the 160–180 band. The project states its own time and is not in that total.
- Level: **intermediate**. The reader has already built an image. This chapter is depth.

### What this chapter is not

- Not a second containers-from-the-inside chapter. No `unshare`, no cgroup lab, no Kubernetes manifests.
- Not a cloud chapter. No paid account, no deploy.
- Not a lesson on Apple `container`. Link `#containers/byhand`.
- Not Ethical Hacking. Scanning stays on images the reader builds or the book ships.
- Not a reason to mount the Docker socket into a container.

---

## 2. What the book already covers, and what is new

### Already in `#containers` (do not repeat as teaching)

From `chapters/ch_srv_03_containers.py`:

- Namespaces by hand. On a Mac there is no Linux kernel, so Docker Desktop, OrbStack and Colima start one Linux VM. Apple’s `container` starts a lightweight VM per container. **This chapter links there and does not teach `container`.**
- First image and first run, including `labapi` with `CMD ["python", "api_server.py"]`.
- The chapter already says `docker stop labapi` takes about 10 seconds because `api_server.py` does not handle the stop signal. The Dockerfile is already exec form. `docs/restructure/errata.md` records the same observation. **This chapter must not blame that wait on shell form.**
- Bind address: inside a container, `127.0.0.1` is the container.
- Layers, leftover secrets, and the cache rule, including a small Python cache model. The new chapter may use the rule. It must not test the rule again in a checkpoint or in a second thinking exercise.
- The gotcha that `CMD` without brackets makes a shell process 1, and the shell does not pass on the request to stop. That sentence is incomplete for this chapter: exec form is necessary and not sufficient.
- cgroups, the bridge lab, Compose in `labs/containers/compose.yaml`, Kubernetes.
- See it for real already uses `docker history`, `docker exec`, `docker inspect` and `docker stats`.

### Already shipped in `labs/containers/`

| Path | What it is |
| --- | --- |
| `hello/app.py`, `hello/Dockerfile` | Non-root Python server, `USER 10001`, exec-form `CMD`, base `python:3.13-slim`. |
| `visits/` | Compose web service, secret file, `psycopg`. |
| `compose.yaml` | `notes` project: web and Postgres, named volume, secret, health, loopback publish. |
| `hello.yaml` | Kubernetes. Out of scope except as a link. |
| `etcd/` | Out of scope. |

Reuse `hello:1` as the known-good image. Ship **new** project files. Do not rewrite `labs/containers/hello` unless the lead asks.

### Already in `#cloud`

- The cloud project asks the reader to `docker history` and to scan with `brew install trivy` and `trivy image labapi:1.0`. **In the same change that adds this chapter, that Trivy step becomes a link to `#docker`.** Cloud keeps the deploy step.
- Cloud mentions registries in one sentence. This chapter is the home of registry names, tags, digests, pull limits, and a local registry.

### Field Projects and iTERMiNAL

- `#itp-intro` lists the Containers panel.
- `#itp-inventory` (P06): Docker, Podman or nerdctl; Compose groups; a port chip opens `http://localhost:<port>`; Inspect opens the JSON in the Data panel. Ordinary commands sit beside the panel.
- `docs/itp-facts.md` (iTERMiNAL v7.3.3): the panel is local only and has **no stats**. Start, Stop, Restart, Pause, Resume, Remove. No `-f`, no `-v`.

Use the Containers panel only for what those pages already document, always with the ordinary command beside it.

### What is new

OCI image shape; Dockerfile instructions in depth; stop signals and PID 1; `ARG` versus image config versus history versus provenance; choosing a base image; BuildKit cache; multi-stage builds; platforms, with no script exception for emulation; volumes and Mac file sharing; networks and the AirPlay port; Compose with `docker compose` only; `registry:3` on host port 5001; scanning, including the March 2026 Trivy compromise and how to pin a scanner; less privilege; debugging; disk upkeep and restart policies.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 11,000 words | 11,000 / 200 = **55** |
| Code | 96 lines | 96 / 6 = **16** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **170** |

**55 + 16 + 2 + 40 + 24 + 25 + 8 = 170 minutes.**

The cache rule is taught in the layers section, practised in Lab 3 and in the runnable model, and tested once, in Python exercise A. It is not a checkpoint question and not a terminal exercise.

### Section budgets (must sum to 170)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening situation and picture | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.000 |
| Images: names, tags, digests | 850 | 8 | 1 | 1 | 0 | 0 | 0 | 11.083 |
| Dockerfiles, stop signals, ARG | 1,500 | 16 | 1 | 1 | 0 | 0 | 0 | 15.667 |
| Choosing a base image | 850 | 6 | 0 | 0 | 0 | 0 | 0 | 5.250 |
| Layers and the build cache | 750 | 10 | 1 | 1 | 0 | 0 | 0 | 10.917 |
| Multi-stage builds and platforms | 750 | 12 | 0 | 1 | 0 | 0 | 0 | 10.750 |
| Volumes, binds, Mac file sharing | 650 | 6 | 0 | 1 | 0 | 0 | 0 | 9.250 |
| Networks on a Mac | 750 | 6 | 1 | 1 | 0 | 0 | 0 | 10.250 |
| Compose with docker compose | 650 | 10 | 0 | 1 | 0 | 0 | 0 | 9.917 |
| Registries | 550 | 4 | 0 | 0 | 0 | 0 | 0 | 3.417 |
| Scanning and the Trivy incident | 950 | 4 | 0 | 1 | 0 | 0 | 0 | 10.417 |
| Running with less privilege | 650 | 6 | 0 | 0 | 0 | 0 | 0 | 4.250 |
| Debugging | 450 | 4 | 0 | 0 | 0 | 0 | 0 | 2.917 |
| Upkeep: disk, prune, restart | 450 | 4 | 0 | 0 | 0 | 0 | 0 | 2.917 |
| Common mistakes, In short, See it for real, terms | 350 | 0 | 0 | 0 | 0 | 0 | 0 | 1.750 |
| Practice | 450 | 0 | 0 | 0 | 2 | 5 | 8 | 59.250 |
| **Sum** | **11,000** | **96** | **4** | **8** | **2** | **5** | **8** | **170** |

The section minutes are the formula applied to each row; their sum is 170. Word check: 400+850+1500+850+750+750+650+750+650+550+950+650+450+450+350+450 = 11,000. Line check: 8+16+6+10+12+6+6+10+4+4+6+4+4 = 96.

Command reference cards count as 0 and are not in the 96 lines.

### Chapter shape

Title, subtitle, time, level. After this chapter you can. Before this chapter. Opening situation. Sections. Common mistakes. In short. Practice. Command reference. See it for real. Key terms and what comes next. The last paragraph links to `#cloud`.

See it for real assumes a container runtime is installed. The examples use Colima. The project still has a full offline route.

---

## 4. Research notes per section, with sources

Conventions:

- Paraphrase. Do not copy source diagrams or paragraphs into the chapter.
- Product names, prices, free tiers and screenshots: **LIKELY TO CHANGE**.
- Every command: **UNTESTED**.
- Access date is 25 December 2026 unless a row says otherwise.

### Versions recorded on 25 December 2026

| Thing | Version or fact | Source |
| --- | --- | --- |
| Docker Engine release notes | Latest listed in the first draft: **29.10.2**, dated **2026-12-10**. Not re-fetched in this revision. | https://docs.docker.com/engine/release-notes/ |
| Docker Desktop release notes | First draft: **4.103.0**, dated **2026-12-15**. Not re-fetched. | https://docs.docker.com/desktop/release-notes/ |
| BuildKit | First draft: **v0.35.2**, 2026-12-10. Not re-fetched. | https://github.com/moby/buildkit/releases/tag/v0.35.2 |
| Docker Compose | First draft: **v5.8.1**, 2026-11-27. Teach `docker compose` only. | https://github.com/docker/compose/releases/tag/v5.8.1 |
| OCI Image Spec | First draft: **v1.1.1**. Not re-fetched. | https://github.com/opencontainers/image-spec/releases/tag/v1.1.1 |
| OCI Runtime Spec | First draft: **v1.3.0**. Not re-fetched. | https://github.com/opencontainers/runtime-spec/releases/tag/v1.3.0 |
| Official `registry` image | Supported tags on the Hub page: **3.1.5**, **3.1**, **3**, **latest**. Quick start uses `registry:3` and publishes container port 5000. Architectures include amd64 and arm64v8. | https://hub.docker.com/_/registry/ |
| Official `python` image | Hub lists `3.13.18-slim`, `3.13-slim`, `3.13.18-alpine` and the full `3.13.18` tags, among others. Book files still say `python:3.13-slim`. Recheck the tag on the day of writing. | https://hub.docker.com/_/python |
| Trivy latest release | **v0.77.0**, published 2026-12-01. Assets include macOS 64-bit and macOS ARM64, each with a sigstore bundle. Licence Apache-2.0, from the first draft. | https://github.com/aquasecurity/trivy/releases/latest |
| Colima latest release | **v0.10.3**, published 2026-06-04. Darwin arm64 and x86_64 assets. Licence MIT. | https://github.com/abiosoft/colima/releases/latest and the README |
| Distroless | README names Debian 13 images, including `gcr.io/distroless/python3-debian13`, with amd64 and arm64. No shell in the default images. | https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md |
| Docker Hardened Images | Community tier described as free under Apache 2.0. Select and Enterprise are paid. **LIKELY TO CHANGE.** | https://docs.docker.com/dhi/ |

The coding agent must re-check these numbers on the day the chapter is written.

### macOS runtime for the examples

Any of Docker Desktop, OrbStack and Colima works. **Examples use Colima.**

Colima’s installation page, accessed 25 December 2026: Intel and Apple silicon; `brew install colima`; the Docker runtime also needs the Docker client (`brew install docker`); `docker compose` needs the separate formula `docker-compose`; `docker buildx` needs `docker-buildx`. Homebrew’s formula pages, accessed the same day, say each plugin is found only after `cliPluginsExtraDirs` in `~/.docker/config.json` names the plugin directory. The formula text writes that directory as `$HOMEBREW_PREFIX/lib/docker/cli-plugins`. Docker does not expand `$HOMEBREW_PREFIX`. The chapter must write the real path: `/opt/homebrew/lib/docker/cli-plugins` on Apple silicon, and `/usr/local/lib/docker/cli-plugins` on Intel. If `~/.docker/config.json` already exists, add the key. Do not overwrite the file. Colima’s page also shows a symlink method into `~/.docker/cli-plugins`. Teach one method. This brief uses `cliPluginsExtraDirs`, because that is what the Homebrew formulae print.

`colima start` starts the VM. The first-draft README notes still stand for the default VM size and for Rosetta: `--vm-type=vz --vz-rosetta` needs Colima v0.5.3 or later and macOS 13 or later on Apple silicon. Latest Colima release recorded above is v0.10.3. Homebrew stable versions recorded on 25 December 2026: docker 29.10.2, docker-compose 5.8.1, docker-buildx 0.39.1.

`#containers` and `#hack-rules` currently print `brew install colima docker` and then `colima start`. That pair does not install Compose or Buildx, and it does not set `cliPluginsExtraDirs`. `docker compose` then fails, and a Dockerfile that uses `RUN --mount` needs BuildKit, which the Buildx plugin provides. The same change that adds this chapter must correct those install lines. See the handoff.

Example start. The research machine installed the four Homebrew packages and confirmed the plugin path. `colima start` failed there because virtualisation was not available, so the start, the `RUN --mount` check and a Trivy scan of a local image stay **UNTESTED**. Section 8 records what did run.

```
brew install colima docker docker-compose docker-buildx
mkdir -p ~/.docker
```

Then put this in `~/.docker/config.json`, using the Homebrew prefix of that Mac, and keeping any keys already in the file:

```
{
  "cliPluginsExtraDirs": [
    "/opt/homebrew/lib/docker/cli-plugins"
  ]
}
```

```
colima start
docker compose version
docker buildx version
```

`RUN --mount=type=cache` and `RUN --mount=type=bind` are BuildKit features. After Buildx is visible, a small Dockerfile that uses `RUN --mount=type=cache` is the check. The check is not done by reading the version string alone.

Trivy reads a local image from the Docker engine. Colima’s socket is not `/var/run/docker.sock`. `colima start` normally creates a Docker context named `colima`. Trivy v0.65.0 and later can follow the current Docker context; the project issue that added that behaviour is [trivy#9166](https://github.com/aquasecurity/trivy/issues/9166). Older Trivy needed `DOCKER_HOST` set to the Colima socket. The chapter teaches the current context, and also says to run `docker context ls` if `trivy image` cannot see an image that `docker image ls` shows. Do not tell the reader to symlink the socket onto `/var/run/docker.sock`. That step needs administrator rights and hides which engine is in use.

Docker Desktop licence, one dated sentence for the chapter: on 25 December 2026, Docker’s licence page said Desktop is free for personal use, education, non-commercial open source, and small businesses with fewer than 250 employees and less than $10 million annual revenue, and otherwise needs a paid subscription. https://docs.docker.com/subscription/desktop-license/ **LIKELY TO CHANGE.**

The Engine install page, accessed 25 December 2026, still says commercial use of Docker Engine obtained via Docker Desktop in larger enterprises needs a paid subscription, and that Engine is Apache-2.0. https://docs.docker.com/engine/install/ Do not flatten those two sentences if Desktop is mentioned. The taught examples do not require Desktop.

Apple `container`: link `#containers/byhand`. Do not teach it.

### Opening situation and picture

**Situation (not finished prose):** a colleague ships `lab-notes`. The image is large, a one-line change rebuilds from the start, the process runs as root, the base is the full Python image, and `docker stop` waits about ten seconds even though `CMD` is in exec form. A `.env` file sits in a lower layer.

**Opening picture:** layer stack, writable layer, named volume, Mac desk, Linux VM wall. One sentence points at `#containers/byhand` for the VM.

### Images: names, tags, digests

An image is an immutable package: filesystem layers plus configuration. A container is a process started from that image, with a writable layer. First-draft citation: Docker’s “What is a container?” learn page, accessed 25 December 2026.

OCI Image Format: manifest, optional index, layers, configuration. First draft, image-spec v1.1.1.

A full name has registry, repository and tag. Omitted registry means Docker Hub. Omitted tag means `latest`. A digest names bytes. Tags move. Multi-platform images are an index; the client picks the host variant. [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/), accessed 25 December 2026.

**Failure modes.** `latest` moves. A tag rebuilt by the publisher is a different image. Pulling an image that has no variant for the host fails, or runs under emulation if the engine is willing to emulate that platform.

Lab digests are short labels. Real digests hash the manifest. Say so.

### Dockerfiles, stop signals, and ARG

A Dockerfile is a list of instructions and must begin with `FROM`, after parser directives, comments and global `ARG`s. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), accessed 25 December 2026.

Teach, each term at first use: `FROM`, `WORKDIR`, `COPY`, `ADD`, `RUN`, `ENV`, `ARG`, `USER`, `EXPOSE`, `HEALTHCHECK`, `CMD`, `ENTRYPOINT`. `EXPOSE` documents a port and does not publish it.

**Exec form and shell form.** Exec form is a JSON array and does not start a shell. Shell form runs under `/bin/sh -c`. Shell-form `ENTRYPOINT` ignores `CMD` and `docker run` arguments, and the shell becomes PID 1, so the program does not receive `SIGTERM`. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), accessed 25 December 2026. The build check [JSONArgsRecommended](https://docs.docker.com/reference/build-checks/json-args-recommended/) says the same: shell form leaves a shell as the parent, and the program does not receive OS signals. Distroless images have no shell, so the start command must be exec form. [Distroless README](https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md), accessed 25 December 2026.

**Exec form is not enough.** `docker stop` sends `SIGTERM` to the main process, waits a grace period, then sends `SIGKILL`. Default grace for Linux containers is 10 seconds. [docker stop](https://docs.docker.com/reference/cli/docker/container/stop), accessed 25 December 2026. A process running as PID 1 is treated specially by Linux: it ignores a signal whose action is the default. It does not terminate on `SIGTERM` unless it is coded to handle that signal. [docker run](https://docs.docker.com/reference/cli/docker/container/run/), accessed 25 December 2026.

The book’s `labapi` already uses exec form, `CMD ["python", "api_server.py"]`, and `#containers` already says the stop takes about 10 seconds because `api_server.py` does not handle the stop signal. This chapter explains that observation. It does not say the wait happens because the command was written without brackets.

**`--init`.** `docker run --init` starts an init as PID 1. Docker’s run reference says the default init is `docker-init`, backed by tini, and that it forwards signals and reaps processes. [docker run](https://docs.docker.com/reference/cli/docker/container/run/), accessed 25 December 2026. The multi-process page describes `--init` mainly as reaping. [Run multiple processes](https://docs.docker.com/engine/containers/multi-service_container/), accessed 25 December 2026. Teach both jobs. `--init` does not repair an application that catches `SIGTERM` and then hangs. The honest shutdown is still a handler in the program, which `#cloud` already asks for in one sentence. Link that sentence; do not rewrite the cloud chapter except for the Trivy link.

**Build context and `.dockerignore`.** `COPY` reads only inside the context. A `.dockerignore` excludes paths. First draft: [Build context](https://docs.docker.com/build/concepts/context/), accessed 25 December 2026.

**ARG, history, and provenance.** These pages answer different questions. They do not use one word for one place.

| Question | What the docs say, accessed 25 December 2026 | Source |
| --- | --- | --- |
| Is `ARG` in the running container’s environment? | No. Unlike `ENV`, an `ARG` is not embedded in the image and is not available in the final container. | [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) |
| Does `ARG` show up in `docker history`? | The Dockerfile reference says build arguments are visible in `docker history`. The history command page describes layer commands and sizes; this revision did not run `history`, so the exact column text is **UNTESTED**. | Dockerfile reference; [docker history](https://docs.docker.com/reference/cli/docker/image/history/) |
| Does default provenance include `ARG` values? | Default provenance is `mode=min`. Min does **not** include build-argument values. | [Provenance attestations](https://docs.docker.com/build/metadata/attestations/slsa-provenance/) and [Build attestations](https://docs.docker.com/build/metadata/attestations/) |
| When does provenance include `ARG` values? | `mode=max` exposes build-argument values. The Buildx GitHub Action attaches max provenance by default when the repository is public. | Provenance page; Dockerfile reference warning |
| Why do the secrets pages say `ARG` persists in the final image? | Build secrets and Build variables say build arguments are inappropriate for secrets because they persist in the final image, or are exposed in the final image. Build variables then narrows that: arguments may persist in image metadata, as provenance attestations and in the image history. | [Build secrets](https://docs.docker.com/build/building/secrets/) and [Build variables](https://docs.docker.com/build/building/variables/) |

**How to teach the disagreement.** “Not in the final container” means `docker inspect` of a running container does not show the `ARG` as an environment variable, unless the Dockerfile copied it into `ENV` or into a file. “Visible” means build metadata: `docker history`, and max-mode provenance. A local `docker build` defaults to min provenance, which omits argument values. A public GitHub Action build defaults to max, which includes them. None of those places is a safe place for a secret. Use `RUN --mount=type=secret`. Secret mounts are not written into the image and are not included in provenance. [Build secrets](https://docs.docker.com/build/building/secrets/) and the provenance warning, both accessed 25 December 2026.

If a later `RUN` writes the argument into a file, the bytes are in a layer. That is ordinary layer leakage, already taught in `#containers`. One sentence and a link.

`ENV` persists in the image and in the container. Never put a secret in `ENV`.

**Illustrative fragment. UNTESTED. Not chapter text.**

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

Start from `labs/containers/hello/Dockerfile`. The fragment does not handle `SIGTERM`. If the chapter shows a stop that returns promptly, the app must handle the signal, or the run must use `--init`. Say which.

**Failure modes.** `COPY` outside the context fails. Forgetting `.env` in `.dockerignore` sends the file to the builder. Exec-form `CMD` with a program that ignores `SIGTERM` still waits out the grace period. `USER` after `COPY` can leave files owned by root.

### Choosing a base image

The project asks why the image is huge. The answer starts with the base.

| Base | What it is | Trade-off | Source, 25 December 2026 |
| --- | --- | --- | --- |
| `python:<version>` full | Built on `buildpack-deps`. Many common Debian packages, including compilers’ usual companions. | Larger. A `pip install` that must compile is more likely to succeed. Two Pythons can appear: the image Python and a distro Python. | [python official image](https://hub.docker.com/_/python) |
| `python:<version>-slim` | Minimal Debian packages needed to run Python. | Smaller. `pip` works when a wheel exists. A source build can fail until compiler packages are installed. The book’s hello image already uses slim. | same |
| `python:<version>-alpine` | Alpine Linux. Hub page: Alpine base is much smaller than most distribution images, about 5 MB. | Uses musl, not glibc. Wheels built for manylinux/glibc may not install; pip may fall back to a source build, which needs a compiler and can fail or bloat the image. Fewer tools such as `bash`. | same, and the page’s link to musl |
| Distroless | Application and runtime dependencies. No package manager, no shell. `gcr.io/distroless/python3-debian13` is listed, with amd64 and arm64. README says the smallest static image is around 2 MiB; that size is the project’s claim, **LIKELY TO CHANGE**, and was not measured here. | Exec form required. `docker exec … sh` fails unless a `:debug` tag is used. Harder to inspect. Good final stage after a multi-stage build. | [distroless README](https://raw.githubusercontent.com/GoogleContainerTools/distroless/main/README.md) |
| Docker Hardened Images | Docker-maintained minimal images. Community tier: Apache 2.0, distroless variants, non-root by default, SBOM and provenance. Select and Enterprise add paid support. | Another publisher to trust and to pin by digest. Catalogue and prices change. Do not make DHI the only taught base. | [Docker Hardened Images](https://docs.docker.com/dhi/) |

**Project use.** The poor image uses a full base and leaves build files behind. The corrected image uses slim, or a multi-stage build whose last stage is slim or distroless. The report names the base and one trade-off: size, musl wheels, or the missing shell. Do not print an unmeasured megabyte figure as if it were captured.

**Alpine and wheels.** Say musl at first use: the C library Alpine uses, in place of the glibc that manylinux wheels expect. A pure-Python package may install. A package that ships only a glibc wheel may try to compile, and slim or full is then the honest choice. Do not claim every scientific wheel fails on Alpine; say the wheel tag must match the libc.

### Layers and the build cache

Each instruction that changes files produces a layer. From the first changed instruction, later instructions run again. First draft: [Docker build cache](https://docs.docker.com/build/cache/) and [Optimize cache](https://docs.docker.com/build/cache/optimize/), accessed 25 December 2026.

BuildKit is the default builder. Cache mounts (`RUN --mount=type=cache`) are not layers. `--pull` refreshes the base; `--no-cache` rebuilds every step. First draft, same pages.

`#containers` already has the OverlayFS lab and a Python cache model. This chapter links there, teaches `docker history`, and gives one new runnable model. Do not copy the old program.

A secret deleted in a later layer remains in the earlier layer. `#containers` already showed this. The new chapter may rely on it. It does not set it as a fresh exercise.

### Multi-stage builds and platforms

Each `FROM` starts a stage. `COPY --from=` copies an artefact. `docker build --target` stops at a named stage. [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/), accessed 25 December 2026. That page says BuildKit builds only the stages the target depends on. It does not state the cache rule for a later stage.

**Cache across stages.** The earlier draft of this brief said a later stage reruns from its first instruction when it copies from a changed stage. That is wrong.

- Inside one stage, a changed instruction and every later instruction in that stage run again. Instructions before the change stay cached. [Build cache invalidation](https://docs.docker.com/build/cache/invalidation/), accessed 25 December 2026.
- A later stage that does not read the changed stage keeps its own cache.
- A later stage that does read the changed stage keeps every instruction before its first `COPY --from` of that stage, provided those earlier instructions did not themselves change. The rerun starts at that `COPY --from` line, and then continues through the rest of that stage.
- `COPY` is not keyed only on the instruction text. The invalidation page says the builder calculates a checksum from the copied files, and ignores modification time. So BuildKit may keep the `COPY --from` line cached when the earlier stage ran again but the copied files did not change. If that line stays cached, the lines after it can stay cached too, as long as nothing else in the later stage changed.

Python exercise A uses this rule. The exercise model must include the checksum case: the earlier stage is marked changed, and the copied bytes are marked either changed or unchanged.

**Platforms.** Containers share the host kernel, so the code in the container must match the host architecture. Docker’s multi-platform page, accessed 25 December 2026: you cannot run a `linux/amd64` container on an arm64 host without emulation. https://docs.docker.com/build/building/multi-platform/

**No script exception.** A Python or shell script is not machine code, but the image’s interpreter is. An amd64 image contains an amd64 `python` or `sh`. On Apple silicon that interpreter runs under emulation. The same is true of `FROM --platform=linux/amd64` during a build. Emulation can be much slower, especially for compilation. Do not invent a timing.

Cross-compilation keeps the builder on the native platform (`FROM --platform=$BUILDPLATFORM`) and writes for the target. Same page.

On Apple silicon, Colima can use Rosetta for amd64 Linux binaries when started with `--vm-type=vz --vz-rosetta`. That is still emulation or translation, not a native arm64 run. Colima README, accessed 25 December 2026. Do not require Rosetta.

**Failure.** A misspelt stage name fails the build. A binary built for the other architecture does not run natively. `FROM scratch` or distroless has no shell.

### Volumes, bind mounts, tmpfs, Mac file sharing

Named volume: Docker-managed, outlives the container, preferred for data the container writes. An empty volume copies existing image files into the volume; a non-empty volume hides files already at the mount path. Bind mount: a host path, right for source the reader edits, poor for a database on a Mac because writes cross into the VM. tmpfs: memory, gone when the container stops. First draft: volumes and bind-mount docs, accessed 25 December 2026.

Mac specifics from the first draft, not re-measured: Desktop shares a fixed set of host paths; case sensitivity differs; VirtioFS is the usual share. The chapter may say a database on a bind mount crosses that share. It must not invent a slowdown number. Colima also mounts host folders; do not invent Colima performance numbers.

Colima examples still use volumes for database files.

### Networks on a Mac

`#containers/network` is the home of the packet path. This chapter teaches names, publish, and Mac limits.

User-defined networks resolve container names. `-p 8080:80` publishes on all host addresses. `-p 127.0.0.1:8080:80` stays on loopback. First draft, Docker networking docs, accessed 25 December 2026. `#itp-inventory` already teaches the publish rule. Link it.

On a Mac the engine is in a VM. There is no `docker0` on macOS. `host.docker.internal` reaches the Mac. Errata E295: binding a Mac service to `127.0.0.1` does not by itself stop containers from reaching it, because Desktop may forward that name to the Mac’s loopback. Do not teach loopback bind as a wall. Colima’s forwarding differs in detail; do not claim Desktop’s E295 sentence is a measured Colima fact. Say “on Docker Desktop” where the erratum says Desktop, and do not generalise without a source.

Host networking on Desktop is opt-in and is not the Linux meaning of host mode. First draft found a sign-in conflict between the host-driver page and the 4.35.0 release notes. Do not teach host mode.

**Port 5000.** Apple’s port list, published 28 July 2026, lists TCP 5000 as used by AirPlay. https://support.apple.com/en-us/HT202944 accessed 25 December 2026. The official registry image listens on 5000 inside the container. On a Mac, publish host port **5001** to container port 5000. Do not ask the reader to turn AirPlay off.

### Compose

Teach `docker compose` only. Do not teach the old separate `docker-compose` binary.

Compose file: services, networks, volumes, secrets as files. Short `depends_on` waits until the dependency has started. `condition: service_healthy` waits for the health check. The book’s `labs/containers/compose.yaml` already uses `service_healthy`. First draft, Compose specification, accessed 25 December 2026. Spec version was not confirmed; do not cite a spec version number.

`docker compose down` keeps named volumes. `docker compose down -v` deletes them.

### Registries

Docker Hub is the default registry. Pull limits from the first draft, **LIKELY TO CHANGE**: unauthenticated 100 pulls per 6 hours per IPv4 address or IPv6 /64; personal authenticated 200; Pro, Team and Business unlimited subject to fair use. https://docs.docker.com/docker-hub/usage/ accessed 25 December 2026 in the first draft. Recheck before the chapter is written.

GHCR: first publish defaults to private. A token never goes in a Dockerfile or a committed file. First draft, GitHub docs.

**Local registry.** Use the current official image `registry:3`. The Hub quick start, accessed 25 December 2026, runs `registry:3` and publishes 5000. On macOS that host port conflicts with AirPlay, so the chapter’s command is:

```
docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
```

**UNTESTED.** Images are then named `127.0.0.1:5001/name:tag`. The container still listens on 5000. No public push is required. No registry account is required for the core path. Do not ship image tarballs.

### Scanning

A scan inventories packages and matches them to a vulnerability database. A finding is a snapshot. A clean scan is not a safe configuration.

**Teach Trivy.** Scout is optional, needs an account, and is not the path. Do not use Docker’s vulnerable demo app.

**March 2026 compromise.** GitHub advisory GHSA-69fq-xp46-6x23, published 21 March 2026, accessed 25 December 2026: https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23

What the advisory says, paraphrased:

- On 19 March 2026 a threat actor used compromised credentials to publish a malicious Trivy **v0.69.4**, force-push 76 of 77 version tags in `aquasecurity/trivy-action` to credential-stealing code, and replace the tags of `aquasecurity/setup-trivy`.
- On 22 March 2026 the actor published malicious Docker Hub images **v0.69.5** and **v0.69.6**. Those two had no matching GitHub release.
- Exposure windows in the advisory are UTC. v0.69.4 was public from 18:22 UTC on 19 March until about 21:42 UTC the same day. The Hub images were up from 15:43 UTC on 22 March until about 01:40 UTC on 23 March.
- The malicious program collected credentials from the machine and sent them out. The chapter names that impact. It does not reproduce the payload.
- Not affected, according to the advisory: v0.69.3 or earlier; images referenced by digest; binaries built from source; `brew install trivy` from the **official** formula, which builds from source. A separate custom tap was compromised and is not the documented install.
- Safe versions named at publication: binary v0.69.2 or v0.69.3; `trivy-action` v0.35.0; `setup-trivy` v0.2.6. Later releases exist. Latest recorded here is v0.77.0 on 1 December 2026. The chapter must not tell the reader to install 0.69.4, 0.69.5 or 0.69.6, or an unpinned `latest` from a channel the reader cannot identify.

**How to install and pin, for the chapter.** Prefer the official Homebrew formula, then check `trivy --version` (**UNTESTED**). If the reader downloads a release archive, pin the version, check the published checksum, and verify the sigstore bundle as the advisory describes. Do not use `trivy-action` tags without a commit SHA if a workflow is mentioned at all; the book’s reader is on a Mac, so the local path is the formula or a pinned release, not a GitHub Action. If a compromised version may have run, the advisory says to treat reachable secrets as exposed and rotate them. Say that. Do not invent a scan of the reader’s Mac.

`#cloud` currently says `brew install trivy`. The same change replaces that step with a link here, and this chapter carries the pin and the incident.

Offline readers get a **labelled sample report** for the book’s image. It is not a live scan. Fixture IDs must not look like real CVE numbers.

### Running with less privilege

Namespaces and cgroups stay in `#containers`. This section is the run-time permissions the earlier chapter did not teach.

**The Docker socket is root on the engine.** The daemon runs as root unless rootless mode is enabled. Anyone who can control the daemon can bind-mount the host’s root directory into a container and change the host. [Docker Engine security](https://docs.docker.com/engine/security/), accessed 25 December 2026. Mounting `/var/run/docker.sock` into a container gives that container the same control. The run reference’s own read-only example mounts the socket; the chapter must not copy that example as advice. Do not mount the socket. On a Mac the “host” the engine controls is the Linux VM, and a container that controls the engine still controls every other container and the VM’s filesystem. Say that. Do not claim the Mac’s own disk is the same object as the VM disk.

**Capabilities.** By default Docker drops capabilities and keeps an allow-list. `--cap-drop` removes capabilities. Best practice on that page: drop all except those the process needs. `--cap-add` and `--privileged` add power. A privileged container is not a sandbox; the run page says it can get a root shell on the host and take control of the system. [docker run](https://docs.docker.com/reference/cli/docker/container/run/), accessed 25 December 2026. Link `#containers` for what a capability is not: it is not a namespace.

**`--read-only`.** Mounts the container root filesystem read-only. Writes go only to explicit volumes or tmpfs. Same run page.

**`no-new-privileges`.** `--security-opt no-new-privileges=true` stops container processes gaining new privileges. Same run page.

A practical run the chapter can show, **UNTESTED**, not a captured result:

```
docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges=true --user 10001 hello:1
```

The hello server may need a writable path. If it does, add a tmpfs or say the flag set is for a process that does not write. Do not claim the command succeeds until someone runs it.

`USER` in the image and `--user` at run time are related and not the same switch. Teach both in one paragraph.

### Debugging

Ladder: engine running, `docker ps -a`, `docker logs`, `docker inspect`, `docker exec`, `docker history`, `docker stats --no-stream`. The Containers panel has no stats, so stats always has the ordinary command. `docker exec` fails if the container is stopped, or if the image has no shell.

Ten-second stop: explain PID 1 here, and point at the `labapi` observation in `#containers`. Do not repeat the containers gotcha as if shell form were the whole story.

### Upkeep

**`docker system df`.** Shows disk used by the daemon: images, containers, local volumes. Networks are omitted because they do not consume disk. [docker system df](https://docs.docker.com/reference/cli/docker/system/df/), accessed 25 December 2026. The page’s example numbers are Docker’s documentation example, not a run on the reader’s Mac. The chapter says: run the command and read your own table. **UNTESTED.**

**Prune.** [Prune unused Docker objects](https://docs.docker.com/engine/manage-resources/pruning/), accessed 25 December 2026.

| Command | What it deletes | What it keeps |
| --- | --- | --- |
| `docker image prune` | Dangling images: untagged and unused by any container | Tagged images |
| `docker image prune -a` | Images not used by any existing container | Images a container still references |
| `docker container prune` | Stopped containers, and their writable layers | Running containers |
| `docker volume prune` | Unused **anonymous** volumes | Named volumes, unless `--all` |
| `docker network prune` | Networks not used by any container | Networks still in use |
| `docker buildx prune` | Build cache of the current builder | Other builders’ caches |
| `docker system prune` | Stopped containers, unused networks, dangling images, unused build cache | Volumes; tagged unused images |
| `docker system prune --volumes` | Also unused anonymous volumes | Named volumes |
| `docker system prune -a` | Also unused tagged images | Volumes, unless `--volumes` is also passed |

On a Mac the space is inside the Linux VM disk, not a simple folder in the reader’s home. `docker system df` is the measurement. Do not tell the reader that emptying the Mac’s Trash frees the VM disk.

**Restart policies.** Default is `no`. [Start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/) and [docker run](https://docs.docker.com/reference/cli/docker/container/run/), accessed 25 December 2026.

| Policy | Behaviour |
| --- | --- |
| `no` | Do not restart. |
| `on-failure[:max-retries]` | Restart only after a non-zero exit. Does not restart merely because the daemon restarted. |
| `always` | Restart if the container stops. After a manual stop, it starts again when the daemon restarts. |
| `unless-stopped` | Like `always`, but a manual stop stays stopped across a daemon restart. |

A policy takes effect after the container has been up for at least 10 seconds. Restart delay backs off from 100 ms up to 1 minute. Do not combine a restart policy with a host process manager that also starts the same container.

On a Mac, “when the daemon restarts” means when Colima’s VM and engine come back, which is not the same moment as the Mac login. Say that. Do not invent Colima’s login behaviour; it was not checked.

### What is simplified in every lab

In-page labs do not talk to a daemon. They use fixed teaching data. Real sizes, scan databases and stop timings are not simulated as measurements.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

**A labelled crate in a bonded warehouse.**

- The **image** is a sealed crate with a contents list and a fingerprint.
- Each **layer** is a tray. You add a tray; you do not rewrite an old one.
- The **writable layer** is a blotter on top. Discard the running crate and the blotter goes with it.
- A **volume** is a locker that outlives any one crate.
- A **bind mount** is a hatch to a folder on the desk. On a Mac the warehouse is in another building, the Linux VM.
- A **registry** is the shipping office. A tag is chalk. The fingerprint is not.
- A **user-defined network** is a corridor where crates call each other by the names on their lids.
- The **base image** is the empty crate you start from: a full crate already holds tools you may not ship; a distroless crate has no hatch and no toolkit.
- **Less privilege** is the rule that a crate hand does not receive the warehouse master key. The Docker socket is that key.

**Where it breaks.** A crate does not share a kernel with the warehouse; a container does. OverlayFS copies a file on first write. A Mac hatch is a file share into a VM. Scanning the parts list is not watching the crate run. An amd64 crate on an arm64 bench is not “the same script”; the interpreter inside the crate is amd64. PID 1 is not a polite foreman: unless it is written to stop, it ignores the request, and the warehouse waits, then kills.

### Pictures

1. Opening picture: layers, writable blotter, volume, Mac desk, VM wall.
2. Image name: registry, repository, tag, digest.
3. Base-image comparison: full, slim, Alpine, distroless, hardened. Size words only, no unmeasured megabytes.
4. Stop path: `docker stop` → `SIGTERM` to PID 1 → handler or ignore → after the grace period, `SIGKILL`. Two columns: shell form; exec form with no handler, as `labapi`.
5. Multi-stage: build stage, runtime stage, one copied artefact. A second mark: amd64 image on arm64 host, emulation.
6. Volume, bind, tmpfs: what survives remove, and where the bytes live on a Mac.
7. Local registry: container port 5000, Mac port 5001, AirPlay noted on 5000.
8. Prune: what each command deletes.

All pictures original.

### Accessibility rules for every lab

- Offline. No network call.
- Keyboard: Tab, Enter or Space, arrows where a list or slider is used, visible focus.
- Phone, about 390 px: one column; no hover-only control.
- Light and dark: contrast; state is not colour alone.
- Reduced motion: a step button replaces autoplay.
- Say when the lab is a simplified model.

### Lab 1 — Name, tag and digest (comparison)

- **Teaches:** a tag can move; a digest names bytes; architecture is part of what you run.
- **Reader controls:** pull by tag or by digest; host `arm64` or `amd64`; “publisher moved the tag”.
- **On screen:** what was asked and what was got; a warning when the tag moved; a warning when the image has no variant for the host.
- **Rules:** `hello:1` digest D1 arm64; after the move, digest D2; `legacy:1` amd64 only. On an arm64 host, `legacy:1` is marked “needs emulation”, including when the image’s command is a script.
- **Failure to discover:** pin `latest` and move the tag.
- **Sketch:** two columns, host selector, tag-moved toggle.
- **Keyboard / phone / themes / motion:** shared rules. Columns stack on a phone.
- **Offline:** yes. **Simplified:** digests are short labels.

### Lab 2 — Dockerfile order, context, and base (drag-and-drop)

- **Teaches:** context, `.dockerignore`, lock file before source, never copy `.env`, and the base image as the first size choice.
- **Reader controls:** order instruction cards; tick ignore patterns; choose base full, slim, Alpine or distroless; toggle “`.env` in the folder”.
- **On screen:** the Dockerfile; context size in teaching units; a mark if `.env` is in the context; a one-line trade-off for the chosen base.
- **Rules:** context starts at 40 units; `.git` is 30; `.env` is 1 and is a secret. Full base adds 30 teaching units, slim 10, Alpine 4, distroless 2. Alpine plus a compiled dependency adds a “may need a compiler; musl wheel may be missing” note. Distroless rejects shell-form `CMD`. These units are not real megabytes.
- **Failure to discover:** leave `.env` unignored, or choose distroless and a shell-form start command.
- **Sketch:** file list, ignore ticks, base menu, ordered cards.
- **Keyboard:** Move up / Move down as well as drag. **Phone:** buttons. **Simplified:** teaching units.

### Lab 3 — Cache invalidation (step-through)

- **Teaches:** the first changed instruction invalidates everything after it; a cache mount is not a layer.
- **Reader controls:** Next / Back; careless or careful order; change `app.py`; change `requirements.txt`; toggle a pip cache mount.
- **On screen:** each instruction marked CACHED or RUN; teaching seconds.
- **Rules:** `FROM` 0, `COPY` 1, `RUN pip` 40, `COPY app` 1, `CMD` 0. Cache mount: a re-run install costs 8 instead of 40. Careful order copies requirements, installs, then copies the app.
- **Failure to discover:** careless order, then change `app.py`.
- **Sketch:** step counter, CACHED or RUN, Back and Next.
- **Reduced motion:** no animated bar. **Simplified:** seconds are teaching weights. This is one of the three places the cache rule is practised. Do not add another cache lab.

### Lab 4 — Multi-stage size and platform (slider)

- **Teaches:** the runtime image keeps the artefact; an architecture mismatch always needs emulation.
- **Reader controls:** slider from “binary only” to “whole build tree”; host architecture versus image architecture; a toggle “the image command is a Python script”.
- **On screen:** final size in teaching megabytes; “runs natively” or “needs emulation”.
- **Rules:** build stage 800; binary 12; runtime base 40. Binary only → 52; binary and sources → 120; whole tree → 840. Architecture match → native. Mismatch → emulation, **including when the script toggle is on**. No timings.
- **Failure to discover:** copy the whole tree; or expect a script to skip emulation.
- **Sketch:** slider, size, platform line, script toggle that does not clear the emulation line.
- **Simplified:** sizes are a model.

### Lab 5 — Volume, bind, tmpfs (simulator)

- **Teaches:** what survives container removal; a bind hides files; a database on a Mac bind crosses the VM share.
- **Reader controls:** mount type; write a row; remove the container; start a new one; toggle “this is a Mac”.
- **On screen:** image files, mount, Mac folder. After remove, a named volume still has the row; tmpfs and the writable layer do not; the bind folder does.
- **Rules:** writable layer discarded on remove. Named volume kept. Anonymous volume kept unless `--rm`. tmpfs discarded. Bind hides files that were already at the mount path. Mac plus bind plus database shows a qualitative note: prefer a volume.
- **Failure to discover:** store the table on the writable layer and remove the container.
- **Sketch:** mount radios, visits count, Remove, New.
- **Simplified:** no real filesystem.

### Lab 6 — Names and published ports (fault to diagnose)

- **Teaches:** `localhost` is the container; service name; container port versus host port; loopback publish; host port 5001 for a registry whose container port is 5000.
- **Reader controls:** client (Mac browser, `web`, `db`); target string; Compose DNS on or off; publish address; a registry publish of `5000:5000` or `5001:5000`.
- **On screen:** success, or a named failure: refused on loopback, name not found, published on all interfaces, host port 5000 already held by AirPlay.
- **Rules:** `db:5432` from `web` works only if DNS is on. `localhost:5432` from `web` fails. From the Mac, `127.0.0.1:5433` works only if that publish exists. Registry rule: publishing host 5000 fails in this lab with “AirPlay holds 5000”; publishing `127.0.0.1:5001:5000` succeeds. The AirPlay rule is a model of the macOS conflict, not a live port check.
- **Failure to discover:** `web` uses `localhost:5432`; or the registry is published on host port 5000.
- **Sketch:** client menu, target field, result line.
- **Simplified:** no real packets. `#containers/bridgenet` remains the packet lab.

### Lab 7 — Compose health and secrets (step-through)

- **Teaches:** started versus healthy; a secret as a file; `down` versus `down -v`.
- **Reader controls:** step `up`; short `depends_on` or `service_healthy`; password in `environment` or in a secret file; `down` or `down -v`.
- **On screen:** timeline; inspect sketch showing the password or `/run/secrets/db_password`; volume gone after `down -v`.
- **Rules:** `db` is healthy at step 3. Short `depends_on` starts `web` at step 2 and the first connect fails. `service_healthy` starts `web` at step 4. The env password appears in the inspect sketch. `down` keeps the volume.
- **Failure to discover:** short `depends_on` and a slow database.
- **Sketch:** timeline and a replay button.
- **Simplified:** health is a timer, not `pg_isready`. Command language in the lab is `docker compose`.

### Lab 8 — Read a scan, and the stop that still waits (comparison / fault)

- **Teaches:** base findings versus the reader’s package; a scan is not a `USER` check; exec form does not by itself make stop fast; a compromised scanner version is not a version to install.
- **Reader controls:** image “fat-root” or “hello:1”; severity filter; “also check USER and ports”; a stop scenario: shell form, exec form with no `SIGTERM` handler, exec form with a handler, exec form with `--init`.
- **On screen:** fixture findings labelled `FIXTURE-`, not real CVEs; USER and ports; stop result “returns at once” or “waits the grace period, then killed”; a version list that marks 0.69.4, 0.69.5 and 0.69.6 as unsafe and v0.77.0 as the release recorded on 25 December 2026.
- **Rules:** fat image: two base findings, one old library, USER root, port on `0.0.0.0`. `hello:1`: fewer findings, USER 10001, publish on `127.0.0.1`. Stop: shell form waits; exec form with no handler waits, matching `labapi`; handler or `--init` returns without the kill. The lab does not simulate the Trivy payload.
- **Failure to discover:** declare the fat image fine from package findings alone; or say exec form alone makes `labapi` stop promptly.
- **Sketch:** findings table, USER line, stop scenario buttons, scanner version list.
- **Safety:** no exploit steps, no malware image, no live pull.
- **Simplified:** fixture IDs; stop results are the documented rule, not a timed run.

Eight labs. Kinds: comparison, drag-and-drop, step-through, slider, simulator, fault to diagnose.

---

## 6. Exercises and checkpoint questions with answers

Every exercise needs a hint that moves one step, a solution, and a `why`. Coding exercises need a starter that fails the check. Commands **UNTESTED**.

### Python exercise A — Rebuilds across stages

This is the **one** exercise that tests the cache rule. It is harder than returning every index from the first change.

**Task.** A build is a list of stages. Each stage is a list of instructions. An instruction is `("RUN", text)` or `("COPYFROM", stage_name)`. `rebuilds(stages, stage_index, instr_index, copied_changed)` returns the pairs `(s, i)` that run on the second build. `copied_changed` is true when the bytes the later `COPY --from` reads are different after the earlier stage reruns. Rules:

- Inside the changed stage, instructions before `instr_index` stay cached. The changed instruction and every later instruction in that stage run.
- A later stage that has no `COPY --from` of the changed stage stays cached, if its own instructions did not change.
- A later stage that copies from the changed stage keeps every instruction before the first such `COPY --from`.
- If `copied_changed` is true, that `COPY --from` and every later instruction in the later stage run.
- If `copied_changed` is false, the `COPY --from` may stay cached, and the later instructions stay cached too when nothing else in that stage changed. The exercise treats “may” as “does”: unchanged copied bytes leave the `COPY --from` cached.

**Checks.**

- Change stage 0 at index 1. Stage 1 is `RUN install`, then `COPYFROM` stage 0, then `RUN test`. With `copied_changed` true, the result is the suffix of stage 0 from index 1, plus stage 1 from the `COPYFROM` line onward. The `RUN install` line of stage 1 is not in the result.
- The same build with `copied_changed` false returns only the suffix of stage 0.
- A third stage that never copies from stage 0 returns nothing.

**Hint.** Do not mark the whole later stage dirty. Find the first `COPYFROM` of the changed stage, and only then look at `copied_changed`.

**Solution sketch.** Collect the suffix of the changed stage. For each later stage, find the first instruction `("COPYFROM", changed_name)`. If there is none, add nothing. If there is one and `copied_changed` is true, add that instruction and every instruction after it. If `copied_changed` is false, add nothing from that stage.

**Why.** The next `FROM` starts a new cache chain. Copying a changed stage does not throw away the lines that come before the copy. And a rerun of the earlier stage is not enough to invalidate the copy: the copied bytes have to change.

**Starter.** Mark every instruction of a later stage that contains `COPYFROM` of the changed stage. That fails the check that `RUN install` stays cached. A second starter that returns only the suffix of the changed stage fails the check where the copied bytes changed.

The checks in this brief were run against both starters and the solution. See section 8.

### Python exercise B — Publish string

**Task.** `who_can_reach(publish)` returns `"nobody outside the container network"`, `"this Mac only"`, or `"any host that can route to this Mac"` for `None`, `"8080:80"`, or `"127.0.0.1:8080:80"`.

**Starter.** Return `"this Mac only"` for every publish string that is not `None`. The checks for `None` and for `"8080:80"` fail.

**Hint.** Three fields mean a host address was written.

**Why.** Default publish is all interfaces. [Port publishing](https://docs.docker.com/engine/network/port-publishing/), first draft, 25 December 2026.

### Terminal or thinking 1 — Why the stop still waits

**Task.** `labapi` is started with `CMD ["python", "api_server.py"]`. `docker stop` still takes about 10 seconds. Why is exec form not the whole explanation? What are two repairs?

**Answer.** Exec form makes Python PID 1. PID 1 ignores `SIGTERM` unless the program handles it. Docker then waits the grace period and sends `SIGKILL`. Repairs: handle `SIGTERM` in the server, or run with `--init` so an init is PID 1 and forwards the signal. Handling the signal is the repair that can also finish work cleanly.

**Hint.** Read what `#containers` already says about `labapi`, then read the PID 1 note on the `docker run` page.

**Why.** The earlier chapter recorded the wait. This chapter names the kernel rule.

### Terminal or thinking 2 — Logs or ports

**Task.** `docker ps` shows the container up, but `curl http://127.0.0.1:8080` fails. Name two commands that separate “the process died” from “the wrong port was published”. **UNTESTED.**

**Answer.** `docker logs` and `docker inspect` of the port bindings, or the PORTS column of `docker ps`.

**Why.** Debugging is a ladder.

### Terminal or thinking 3 — Which base

**Task.** A Python service depends on a package that publishes manylinux wheels and no musl wheel. The author wants the smallest image and proposes `python:3.13-alpine`. What goes wrong, and which base is the better first correction?

**Answer.** Alpine uses musl. A glibc wheel may not install, and pip may try to compile. `python:3.13-slim` keeps glibc and drops the full image’s extra Debian packages. Distroless can be the final stage later, after the wheels are installed in a build stage.

**Why.** Smallest is not the same as installable.

### Terminal or thinking 4 — Socket and read-only

**Task.** A teammate mounts `/var/run/docker.sock` into a container “so the app can restart itself”, and also passes `--read-only`. Why does read-only not make the socket mount safe? Name two run flags that reduce privilege without giving the container the engine.

**Answer.** The socket is the engine’s control API. A process that can write to it can start a new container that mounts the host filesystem. Read-only on the container root does not remove that. Safer flags include `--cap-drop ALL` and `--security-opt no-new-privileges=true`, plus a non-root user. Do not mount the socket.

**Why.** Read-only limits writes inside the container. It does not limit the engine.

### Terminal or thinking 5 — What prune deletes

**Task.** `docker system df` shows large reclaimable image space. The reader runs `docker system prune`. Which of these disappear: a stopped container, a dangling image, a named volume used by nothing, an unused tagged image? **UNTESTED.**

**Answer.** The stopped container and the dangling image go. The unused named volume stays. The unused tagged image stays unless `-a` is added. Volumes in general stay unless `--volumes` is added, and even then the default volume prune is anonymous volumes; named unused volumes need `docker volume prune --all`.

**Why.** Prune is several different deletions. The names matter because a named volume may be the only copy of the data.

### Checkpoint (8 questions)

1. **A tag was rebuilt. Which pull returns yesterday’s bytes?** Pull by digest. Tags move.
2. **Which instruction runs at build time, `CMD` or `RUN`?** `RUN`.
3. **`CMD ["python", "app.py"]`, and the program has no `SIGTERM` handler. What does `docker stop` do?** It sends `SIGTERM`, waits the grace period, then sends `SIGKILL`. Exec form did not make the stop prompt. Why: PID 1 ignores a signal it does not handle.
4. **An `ARG` holds a token. `docker inspect` of the running container does not show it. Is the token safe?** No. It can appear in `docker history`, and in max-mode provenance. Use a secret mount.
5. **Inside `web`, where does `localhost:5432` go?** To `web`. Link `#containers`.
6. **`ports: ["5432:5432"]`. Who can try to connect?** Any host that can reach this Mac, unless a firewall stops them.
7. **On a Mac, why publish a local registry as `5001:5000` rather than `5000:5000`?** TCP 5000 is AirPlay. The registry still listens on 5000 inside the container.
8. **A scan reports no HIGH findings. May the container run as root, with the Docker socket mounted?** No. A scan is a package snapshot. The socket is control of the engine.

Cache order is not a checkpoint question.

---

## 7. The project

**Question.** Why is this image huge, slow to build and running as root?

**Level.** Intermediate.  
**Time.** 90 minutes. Not part of the 170.  
**Needs.** This chapter and `#containers`. See it for real assumes Colima or another runtime. The offline route below does not.

### Files to ship

No image tarballs. Ship Dockerfiles and labelled sample reports only.

- A poor Dockerfile: full Python base, `COPY . .` before install, no `.dockerignore`, root, and a start command. Prefer exec form with an app that does not handle `SIGTERM`, so the stop evidence matches `labapi`. If a shell-form line is also present, the report must separate the two faults.
- A corrected Dockerfile: slim base, or a multi-stage file whose final stage is slim or distroless; `.dockerignore`; non-root `USER`; exec form; a `SIGTERM` handler or a documented `--init` run.
- A tiny app, no real secret, listens on `0.0.0.0:8080`.
- A dummy `.env` with an obviously fake value such as `not-a-real-secret`.
- Sample reports, each labelled **not a captured run**: history sketch, inspect sketch of User and ports, scan fixture, `docker system df` sketch. The reader with a runtime replaces sketches with their own output.

### Loop

1. **Question.** Scope: the shipped folder and images the reader builds. No other hosts. No public untrusted images.
2. **Collect.** Hash the shipped files with `shasum -a 256`. With a runtime: `colima start` if that is the engine, build both images, save history, inspect, and `trivy image` if Trivy is installed at a pinned safe version. Record whether stop returns at once. **UNTESTED.**
3. **Inspect.** Base image, size evidence from history or the sketch, layer order, USER, CMD form, whether stop waited, ports, whether `.env` entered the context. Containers panel only as P06 documents it, with `docker ps` and `docker inspect` beside it.
4. **Explain.** At least: size (base and leftover files), speed (cache order), root (no `USER`), and the stop wait if the poor image has one. Name the base-image trade-off.
5. **Report.** Answer, findings in fix order, what was fine, what was not checked.

### Expected evidence

- The poor history or sketch shows a full base and a copy of the whole tree.
- A one-line app change rebuilds install on the poor file and not on the corrected file.
- Inspect shows root on the poor image and a non-root user on the corrected image.
- The fake `.env` is absent from the corrected context.
- If the poor app ignores `SIGTERM`, stop waits even though the reader can see exec form. The report says so.

### Rubric

| Grade | What is there |
| --- | --- |
| Pass | Size, cache and root, each with evidence; corrected image runs as non-root; the base choice is named; the report says what was not checked |
| Strong | Stop behaviour explained without blaming shell form alone; publish limited to `127.0.0.1`; scan or fixture read without treating zero findings as safe; prune not used as a substitute for reading `df` |
| Fail | A real secret committed; an untrusted public image run; Trivy 0.69.4, 0.69.5 or 0.69.6 installed; command output claimed but not run; the Docker socket mounted into the app |

### Stretch

Distroless or hardened final stage; `--read-only` and `--cap-drop ALL` if the app can run that way; `docker system df` before and after removing the poor image. No Hub push. No tarball.

### Offline route

The reader can read both Dockerfiles, do every in-page lab, do the Python exercises, read the labelled sample reports, and write the report from those samples.

The reader cannot build, run, stop, scan live, or open the Containers panel against an engine. The report says so.

### iTERMiNAL

Containers panel only: list, Compose groups, port chips, Inspect in the Data panel, logs and shell. Ordinary commands beside each. No stats in the panel.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| `colima start --cpu 2 --memory 2` | Failed. `sysctl -n kern.hv_support` printed `0`. The hostagent log said `Invalid virtual machine configuration. Virtualization is not available on this hardware.` | Do not treat this machine as a Colima test. The author’s Mac still has to run the start. |
| Docker CLI plugins | Without `cliPluginsExtraDirs`, `docker compose version` and `docker buildx version` each printed `docker: unknown command`. A temporary Docker config naming `/opt/homebrew/lib/docker/cli-plugins` made them print `Docker Compose version 5.8.1` and `github.com/docker/buildx v0.39.1 Homebrew`. `brew --prefix` printed `/opt/homebrew`. | The plugin setting is required on this Homebrew install. The reader’s own `~/.docker/config.json` was not written. |
| Client versions | `trivy --version` printed `Version: 0.77.0`. `docker --version` printed `Docker version 29.10.2, build 57d3ebd50e`. | These are client strings, not a scan and not a build. |
| Lab rules and Python exercises | `python3 docs/expand/research/docker-checks.py` printed `all checks passed`. Each lab’s success case and failure case passed. Exercise A’s solution passed, and both wrong starters failed the checks. Exercise B’s solution passed, and its starter failed. | The script tests the brief’s rules. It does not test a finished lab widget. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Most commands in this brief | Not executed | Those commands stay UNTESTED |
| `RUN --mount` and Trivy against a local image | Not run. The engine did not start. | Both checks stay open for a Mac that can start Colima. |
| Multi-stage cache across `COPY --from` | No image was built. The exercise model in `docker-checks.py` follows the rule in section 4. | The coding agent confirms the rule with a real BuildKit build before the chapter states it as observed output. |
| Whether `docker history` on current BuildKit prints the `ARG` value, and in which column | Docs say it is visible; no run was made | Teach the Dockerfile warning; do not invent history output |
| Whether a default local `docker build` on the reader’s Colima attaches min provenance | Docs say min is the default and attestations need the containerd image store or a non-docker driver | Say “default min, when attestations are stored”; do not claim every local build stores them |
| Engine 29.10.2 and Desktop 4.103.0 | Recorded in the first draft; not re-fetched in this revision | Recheck on the day of writing |
| Real sizes of full, slim, Alpine and distroless Python images | Not measured | No megabyte claims except the distroless README’s own “around 2 MiB”, quoted as that project’s claim |
| Colima behaviour when the Mac logs in, and Colima’s file-share speed | Not tested | Do not invent either |
| Host-network sign-in on Desktop | First draft found a conflict | Do not teach host mode |
| Compose specification version | Not confirmed | Do not cite a version |
| Trivy Homebrew formula on the day of writing | Advisory says the official formula builds from source; formula not re-read in this revision | Coding agent checks the formula before printing `brew install trivy` |
| Whether v0.77.0 is still latest when the chapter is written | It was latest on 25 December 2026 | Recheck; never recommend the March 2026 malicious versions |
| Apple port list | HT202944, published 28 July 2026, lists TCP 5000 as AirPlay | Recheck if the chapter is written much later |
| Distroless Python image digest | Not pinned here | Pin by digest on the day of writing if the project uses distroless |

### Risks

- The ten-second stop is easy to retell as a shell-form story. `labapi` is the counter-example already in the book.
- `ARG` wording differs across Docker pages. Teach the table in section 4. Do not pick one sentence and drop the others.
- A scanner install is a supply-chain step. An unpinned download repeats the March 2026 failure mode.
- Prune can delete the only copy of data in an anonymous volume. Say what each command deletes before the reader runs it.
- Mounting the Docker socket undoes the rest of the privilege section.
- Port 5000 fails on a default Mac. Examples must use 5001.
- `#cloud` must change in the same change, or the book will still tell the reader to install Trivy without the pin.

### Easy to oversimplify

- “Exec form makes stop fast.” False for `labapi`.
- “A script does not need emulation.” False when the image is amd64.
- “`ARG` is not in the image, so it is safe.” False for history and max provenance.
- “Alpine is always smaller and fine for Python.” False when the wheel needs glibc.
- “`docker system prune` frees every unused thing.” False for named volumes and, without `-a`, tagged images.
- “A clean scan means the image is safe.” False.

---

## 9. Handoff to the coding agent

Do not choose Python module names, lab IDs, heading IDs or widget file structure. Chapter ID `docker` and title “Docker in Depth” are decided.

### Decisions already made

1. Docker Desktop, OrbStack and Colima all work. Examples use Colima.
2. See it for real assumes a runtime. The project has a full offline route.
3. Docker Desktop licence: one dated sentence and the link in section 4.
4. The chapter sits after `#containers` and before `#cloud`.
5. ID `docker`, title “Docker in Depth”.
6. No image tarballs. Ship Dockerfiles and labelled sample reports.
7. Teach Trivy. Scout is optional.
8. `docker compose` only.
9. Link `#containers` for Apple `container`. Do not teach it.
10. In the same change, the cloud project’s Trivy install and scan becomes a link to this chapter.
11. Third prerequisite: `#files`.
12. Project time: 90 minutes.

### Deliverables

1. **Chapter shell** in the book’s shape, British spelling, terms explained at first use. Finish: goals, needs, opening, sections, common mistakes, In short, Practice, command reference, See it for real, key terms, link to `#cloud`.
2. **Opening situation and picture.** Finish: the reader can point at the large image, the slow rebuild, the root user, and the stop that still waits.
3. **Images section and Lab 1.** Finish: tag versus digest; an amd64-only image on arm64 is marked as needing emulation even for a script.
4. **Dockerfiles section, including PID 1, `--init`, and the ARG table.** Finish: `labapi` is the worked example of exec form that still waits; the ARG explanation matches section 4 and does not claim a history run.
5. **Lab 2.** Finish: `.env` left in the context is caught; distroless plus shell-form `CMD` is caught; base choice changes the teaching size and shows the musl note.
6. **Base-image section.** Finish: full, slim, Alpine, distroless and hardened, each with a trade-off and a source. Project uses this choice.
7. **Layers section, Lab 3, and the runnable cache model.** Finish: these, plus Python exercise A, are the only cache tests. Teaching seconds are labelled as a model.
8. **Multi-stage section and Lab 4.** Finish: copying the whole tree fails the small-image claim; the script toggle does not remove emulation.
9. **Volumes section and Lab 5.** Finish: writable-layer data disappears after remove; a named volume keeps it.
10. **Networks section and Lab 6.** Finish: `localhost:5432` from `web` fails; registry publish on host port 5000 fails in the lab; `5001:5000` works. Link `#containers/network` and `#itp-inventory`. E295 stays limited to what the erratum says.
11. **Compose section and Lab 7.** Finish: short `depends_on` fails the first connect; commands say `docker compose`.
12. **Registries section.** Finish: `registry:3`, host port 5001, loopback publish, no tarball, no required public push.
13. **Scanning section and Lab 8.** Finish: Trivy is taught; the March 2026 advisory is summarised with versions and dates; install advice pins a version and prefers the official formula or a verified release; fixture IDs are not real CVEs; Lab 8 also shows that exec form without a handler still waits.
14. **Less-privilege section.** Finish: socket equals engine control; `--cap-drop`, `--read-only`, `no-new-privileges`; no exercise tells the reader to mount the socket.
15. **Debugging section.** Finish: the ladder; stats has an ordinary command; the ten-second stop points back to `labapi` and to PID 1.
16. **Upkeep section.** Finish: `docker system df`; the prune table; the four restart policies; named volumes survive default prune.
17. **Common mistakes, In short, command reference, See it for real, key terms.** Finish: See it for real assumes Colima or another runtime and uses the reader’s own `docker history`. Commands stay UNTESTED until the author runs them and stores real output, except the client commands section 8 records.
18. **Python exercises A and B** with starter, check, hints, why. Finish: A keeps the lines before `COPY --from`, reruns from that line only when the copied bytes changed, and both wrong starters fail; B checks the three publish cases.
19. **Five terminal or thinking exercises** as section 6. Finish: none of them is the old “build hello” recall or the leftover-secret recall; none retests the cache suffix.
20. **Eight checkpoint questions** as section 6. Finish: question 3 is the `labapi` stop; no question is the cache rule.
21. **Project**, 90 minutes, offline route, no tarballs. Finish: the loop; base image in the evidence; no real secrets; Containers panel only with ordinary commands.
22. **Cloud link.** Finish: `#cloud` no longer tells the reader to install and run Trivy as a fresh lesson; it links to `#docker`. Same change.
22a. **Install lines in earlier chapters.** Finish: `#containers` and `#hack-rules` no longer stop at `brew install colima docker`. Both name `docker-compose` and `docker-buildx`, and both say to add `cliPluginsExtraDirs` with the real Homebrew prefix, not the literal text `$HOMEBREW_PREFIX`. Same change as the new chapter. Do not rewrite the rest of those chapters.
23. **Links** to `#containers`, `#files`, `#servers`, `#cloud`, `#itp-inventory`, `#itp-intro`. Finish: no second lesson on namespaces, cgroups, Kubernetes, Apple `container`, or browser DevTools.
24. **Time recount** after the chapter exists. Finish: 160–180, project excluded. This brief plans 170.
25. **Curriculum map note** for the lead. Finish: the coding agent does not edit `data/parts.json` or generated wiki tables.

### Dependencies

- 1 before everything.
- 2 before 3.
- 3 before 4.
- 4 before 5 and 6.
- 6 before 8. The project needs 6.
- 7 after 4. Python A after 7 and 8.
- 9 after 4. 10 after 9.
- 11 after 10.
- 12 after 3 and 10.
- 13 after 6 and 12. Lab 8 after 4 and 13.
- 14 after 4. 15 after 10 and 14. 16 after 9.
- 17 after 15 and 16.
- 18–20 after the sections they test.
- 21 after 6, 13, 14 and 16.
- 22 and 22a in the same change as 1.
- 24 after the text is stable. 25 last.

### Still open

No remaining question from the first draft’s list. The coding agent still rechecks versions, the Python tag, the Trivy formula, and whether Colima on the author’s Mac matches the commands, on the day of writing. Those are checks, not decisions.

---

*End of brief. Docker only.*
