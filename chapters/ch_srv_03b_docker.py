from lib import *
from wave1_defs import DOCKER
from wave1_docker_more import DOCKER_MORE
from wave1_docker_more2 import DOCKER_MORE2
from wave1_more3 import DOCKER3
from wave1_more4 import DOCKER4
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


def lab(ident):
    return WIDGET('wavelab', id=ident, **DOCKER[ident])


files = [
    shipped('labs/docker/poor/Dockerfile', 'poor-Dockerfile'),
    shipped('labs/docker/poor/app.py', 'poor-app.py'),
    shipped('labs/docker/poor/.env', 'poor.env'),
    shipped('labs/docker/good/Dockerfile', 'good-Dockerfile'),
    shipped('labs/docker/good/app.py', 'good-app.py'),
    shipped('labs/docker/good/.dockerignore', 'good.dockerignore'),
    shipped('labs/docker/poor-history.txt', 'poor-history.txt'),
    shipped('labs/docker/good-history.txt', 'good-history.txt'),
    shipped('labs/docker/poor-inspect.txt', 'poor-inspect.txt'),
    shipped('labs/docker/good-inspect.txt', 'good-inspect.txt'),
    shipped('labs/docker/system-df.txt', 'system-df.txt'),
    shipped('labs/docker/trivy-hello-summary.txt', 'trivy-hello-summary.txt'),
    shipped('labs/docker/trivy-poor-summary.txt', 'trivy-poor-summary.txt'),
]

blocks = [
    P('[Containers and Kubernetes](#containers) built an image and ran it. This chapter asks why that image is large, slow to rebuild, and still running as root, and what `docker stop` does to process 1. The taught path needs no Docker. See it for real assumes a runtime. Namespaces, cgroups, Kubernetes and Apple `container` stay in [Containers](#containers).'),
    P('On a Mac, Docker Desktop, OrbStack and Colima each start a Linux virtual machine. Colima still starts with `colima start`. Compose and Buildx are separate Homebrew formulae: `brew install docker-compose docker-buildx`. Docker does not expand `$HOMEBREW_PREFIX`. On Apple silicon, add this key to `~/.docker/config.json` if the file already exists, and do not overwrite the file: `"cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]`. On Intel the prefix is `/usr/local/lib/docker/cli-plugins`. The Colima installation page shows a different method, a symlink into `~/.docker/cli-plugins`. This chapter teaches the Homebrew key.'),
    *DOCKER_MORE['opening'],

    H2('Image names, tags and digests', 'names'),
    P('An image name has a registry, a repository and a tag. `python:3.13-slim` means the Docker Hub library repository `python` and the tag `3.13-slim`. A tag can move. A digest names the bytes of one manifest. Pull by digest when the bytes must not change. On 26 December 2026 a GitHub Ubuntu 24.04 runner with Docker Engine 28.0.4 recorded the local image `hello:1` as Id `sha256:c89577b0dd2afb4c1810e435b2c6ecc636e204b2b91679bb6148eaa12f38cc3f` and RepoDigests `[]`, because that image had not been pulled from a registry. The pulled base `python:3.13-slim` recorded Id `sha256:1aa6f25f1b9e3956c73e545a3d8077d93cde4396a8455a7fb29e46842bd3ca13` and RepoDigest `python@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f`. The book still uses the tag `python:3.13-slim`. Hub `latest` that day was `3.15.3`. This chapter does not move the book to 3.15.'),
    P('A `linux/amd64` image on an arm64 host needs emulation. A script inside that image does not skip emulation, because the interpreter in the image is itself amd64.'),
    RUN('print("python:3.13-slim".split(":"))\nprint("a tag names a moving pointer; a digest names bytes")\n',
        out="['python', '3.13-slim']\na tag names a moving pointer; a digest names bytes\n"),
    *DOCKER_MORE['names'],
    *DOCKER_MORE2['names'],
    lab('lab-dock-digest'),

    H2('Dockerfiles, stop signals and ARG', 'dockerfiles'),
    P('A careful Dockerfile starts from a trusted base, ignores `.env` and `.git`, copies the lock file before the source, creates a non-root user, and starts with exec form, `CMD ["python", "app.py"]`. [Containers](#containers) already uses that exec form for `labapi`, and already says `docker stop labapi` waits because `api_server.py` does not handle the stop signal. The wait is not missing brackets.'),
    P('`docker stop` sends `SIGTERM`, waits the grace period, then sends `SIGKILL`. On Linux the default grace is 10 seconds. Process 1 ignores a signal whose action is the default. A shell-form start makes the shell process 1, and the program does not receive `SIGTERM`. Exec form makes the program process 1, and the program still ignores `SIGTERM` unless it handles the signal. `--init` runs `docker-init`, which forwards the signal and reaps child processes.'),
    P('On the Ubuntu runner, `hello:1` answered `hello from 27bdddfb6d9e, version 1`. Its log then printed `asked to stop` and `closed cleanly`, and `docker stop` returned in 2608 ms. `labapi` answered `{"status": "ok", "uptime": 0}` and `docker stop` took 10127 ms. Four stop cases each waited until the server answered before the stop: shell form 10129 ms, exec form with no handler 10126 ms, exec form with a handler 605 ms, exec form with `--init` 116 ms. The handler case called shutdown from another thread, as `hello/app.py` does. These times are that runner, not a Colima transcript.'),
    P('`ARG` is a build argument. The Dockerfile reference says it is not persisted in the final image. The secrets page still says build arguments persist in the final image. Both sentences are in Docker’s own pages, so this chapter does not pick one. What the runner did record: `docker history --no-trunc argdemo:1` printed `ARG NOTE=visible-arg` and a `RUN` line that echoed `$NOTE`. Default provenance, inspected on the local registry `127.0.0.1:5001/argdemo:1`, was a Docker manifest with digest `sha256:45de2efb768560e33e8285c384bca22140587fe29f24ac14eaa9c12284d138d1`. A `mode=max` build needed a docker-container builder. Its index digest was `sha256:3ceaaefa143c88f761b47748264f4588795d8eb23194121918590d6097a5a1ea`, with a `linux/amd64` manifest and an attestation manifest. The max JSON included `ARG NOTE=visible-arg`. A secret mount is the way to keep a token out of history and provenance.'),
    *DOCKER_MORE['dockerfiles'],
    *DOCKER_MORE2['dockerfiles'],
    lab('lab-dock-order'),
    lab('lab-dock-stop'),

    H2('Choosing a base image', 'bases'),
    P('The full Python image is based on `buildpack-deps` and can show a second distro Python. `python:3.13-slim` is smaller and may fail a source build until compiler packages are installed. Alpine is small and uses musl, so a package with manylinux wheels and no musl wheel is a poor first fit. Distroless has no shell, and its start command must be vector form. Docker Hardened Images have a free community tier; Select and Enterprise are paid, and those terms can change. A smaller base is a trade-off in size, C library, wheels and a missing shell.'),
    *DOCKER_MORE['bases'],
    *DOCKER_MORE2['bases'],

    H2('Layers and the build cache', 'layers'),
    P('Each Dockerfile instruction can become a layer. The builder reuses a layer until an earlier instruction changes. For `COPY`, the invalidation page says the builder calculates a cache checksum from file metadata, and that modification time is not taken into account. A later `RUN rm` does not remove a secret that an earlier layer already stored. [Containers](#containers) already has the cache model and the checkpoint on copying `requirements.txt` first.'),
    P('The runner rebuilt a two-stage image. After the first build, the first-stage instruction was changed to `RUN cp /payload /built && echo first-stage-changed >/dev/null`, and the copied file stayed the same. The log marked `COPY src/payload /payload` as `CACHED`, ran the changed `RUN`, and marked `COPY --from=build /built /built` as `CACHED`. When the payload bytes then changed, the later `COPY --from` ran. A separate build with `RUN --mount=type=cache` completed. The teaching seconds in the lab are weights, not those build times.'),
    *DOCKER_MORE['layers'],
    *DOCKER_MORE2['layers'],
    lab('lab-dock-cache'),

    H2('Multi-stage builds and platforms', 'stages'),
    P('A multi-stage build compiles in one stage and copies only the artefact into the final stage. BuildKit builds the stages the target depends on. The shipped image can leave the compiler behind. Platform is a separate fact: the code in the container must match the host architecture, including a script.'),
    *DOCKER_MORE['stages'],
    *DOCKER_MORE2['stages'],
    lab('lab-dock-stage'),

    H2('Volumes, bind mounts and tmpfs', 'volumes'),
    P('The writable layer disappears with the container. A named volume survives `docker rm`. An empty volume copies files that were already at the mount path; a non-empty volume hides them. A bind mount hides files already at the mount path and, on a Mac, crosses into the Linux virtual machine, so a database is a poor fit for a bind. tmpfs is memory, is gone when the container stops, and counts against the memory limit. The tmpfs page says the feature is available when Docker runs on Linux. On a Mac the engine is the Linux virtual machine. This chapter does not invent a Mac measurement.'),
    *DOCKER_MORE['volumes'],
    *DOCKER_MORE2['volumes'],
    lab('lab-dock-volume'),

    H2('Names and published ports', 'networks'),
    P('On a user-defined network, containers reach each other by name. Inside `web`, `localhost` is `web`, not `db`. `-p 8080:80` publishes on all host addresses. `127.0.0.1:8080:80` keeps the publish on the Docker host. Apple’s support page says TCP 5000 is used by AirPlay. Publish a local registry on a Mac as `127.0.0.1:5001:5000`. The registry still listens on 5000 inside the container. The runner also published host port 5000, because that Linux machine has no AirPlay. That Linux note is not the Mac instruction. Errata E295 stays limited to Docker Desktop: binding a Mac service to `127.0.0.1` does not by itself stop containers from reaching it, and Docker was not run for that erratum.'),
    *DOCKER_MORE['networks'],
    *DOCKER_MORE2['networks'],
    lab('lab-dock-net'),

    H2('Compose with docker compose', 'compose'),
    P('Write `docker compose`, not the old `docker-compose` binary. Short `depends_on` waits until the other service has started. `service_healthy` waits for the health check. A password belongs in a secret file, not in the image. `docker compose down` keeps a named volume. `docker compose down -v` deletes it. The book’s `labs/containers/compose.yaml` uses `service_healthy`, a secret file, a named volume, loopback publish, `init: true`, `read_only` and `cap_drop`. Its database tag is `postgres:19`.'),
    P('On the runner, the short form left `notes-db-1` healthy and did not list the web service in `docker compose ps`. The web log showed `psycopg.OperationalError: connection failed` and `Connection refused`. The healthy form listed both `notes-db-1` and `notes-web-1` as healthy, with web published on `127.0.0.1:8080`.'),
    *DOCKER_MORE['compose'],
    *DOCKER_MORE2['compose'],
    lab('lab-dock-compose'),

    H2('Registries', 'registries'),
    P('A registry stores images. Docker Hub limits unauthenticated pulls; those numbers change, so read the current usage page. A first publish to GitHub Container Registry defaults to private. The runner started `registry:3` with `-p 127.0.0.1:5001:5000` and pushed `127.0.0.1:5001/hello:1`. The push log showed layers prepared and some layers mounted from an earlier image.'),
    *DOCKER_MORE['registries'],
    *DOCKER_MORE2['registries'],

    H2('Scanning an image you built', 'scanning'),
    P('Install Trivy from the official Homebrew formula `trivy`, then check `trivy --version`. A default Homebrew install may pour a bottle. The formula source builds from the v0.77.0 tarball. If you download a GitHub archive, pin the version, check the published checksum, and verify the sigstore bundle. Do not install 0.69.4, 0.69.5 or 0.69.6, and do not install an unpinned `latest` from a channel you cannot identify. Scan only an image you built or this book shipped.'),
    P('On the runner, Trivy 0.77.0 reported `hello:1` total 233 findings, with 0 critical, and `poor:1` total 3868 findings, with 7 critical. Those counts are a package snapshot from 26 December 2026. The poor image inspected as an empty user, which means root, and ports null. The corrected image inspected as user `10001` and ports null. A clean scan would still not be a configuration review. The project scan files keep those headers and totals.'),
    *DOCKER_MORE['scanning'],
    *DOCKER_MORE2['scanning'],
    lab('lab-dock-scan'),

    H2('Running with less privilege', 'privilege'),
    P('The Docker socket is root on the engine. Anyone who controls the daemon can bind-mount the host root. Do not mount the socket into an application container. Default capabilities are an allow-list. `--cap-drop ALL`, `--read-only`, `--security-opt no-new-privileges=true` and a non-root user reduce privilege. `--privileged` is not a sandbox. Read-only does not make a socket mount safe. The hardened `hello:1` run on the runner was detached, answered `hello from 4b0722815660, version 1`, and was then stopped. If a later Mac run fails because the server needs a writable path, add a tmpfs or say the flag set is for a process that does not write.'),
    *DOCKER_MORE['privilege'],
    *DOCKER_MORE2['privilege'],

    H2('Debugging a container', 'debug'),
    P('When `docker ps` shows the container up and `curl` to the published port fails, read `docker logs` and the port bindings from `docker inspect` or the PORTS column. `docker exec` runs a command inside. `docker history` shows how the image was built. `docker stats` shows use against the limit. The iTERMiNAL Containers panel lists containers, Compose groups and port chips, and can open logs. That panel has no stats. `docs/itp-facts.md` records iTERMiNAL 7.3.3 as local only.'),
    *DOCKER_MORE['debug'],
    *DOCKER_MORE2['debug'],

    H2('Disk, prune and restart', 'upkeep'),
    P('`docker system df` shows images, containers, local volumes and build cache. Networks are omitted. On the runner the table showed Images 19, 4.075GB, reclaimable 3.772GB (92%); Containers 2, 9.907kB; Local Volumes 2, 237MB; Build Cache 61, 6.878kB. Those numbers are that runner after the capture builds, not a reader’s disk. `docker system prune` removes stopped containers and dangling images. It keeps volumes, and without `-a` it keeps tagged images. Named unused volumes need `docker volume prune --all`. Restart policies are `no`, `on-failure`, `always` and `unless-stopped`. Do not combine a restart policy with a host process manager.'),
    *DOCKER_MORE['upkeep'],
    *DOCKER_MORE2['upkeep'],
    *DOCKER3,
    *DOCKER4,

    H2('Common mistakes', 'mistakes'),
    UL('Pulling a tag again after the publisher moved it.',
       'Blaming the `labapi` stop wait on missing brackets.',
       'Putting a token in `ARG` or `ENV`.',
       'Publishing a database port on every interface.',
       'Treating a scan with zero findings as proof that the image is safe to ship.',
       'Mounting the Docker socket into the app.'),
    *DOCKER_MORE['mistakes'],

    H2('Practice', 'practice'),
    EX('dock-ex-rebuilds', 'Which instructions run again', 'py',
       'Write `rebuilds(stages, stage_index, instr_index, copied_changed)`. Each instruction is `("RUN", text)` or `("COPYFROM", stage_name)`. Return the pairs `(stage, index)` that run on the second build. Inside the changed stage, the changed instruction and every later instruction run. A later stage that never copies from the changed stage adds nothing. A later stage that copies from the changed stage keeps every instruction before the first such `COPYFROM`. If `copied_changed` is true, that `COPYFROM` and every later instruction in that stage run. If it is false, the exercise treats the `COPYFROM` as cached. This is a teaching model. The runner’s multi-stage log is quoted in the layers section.',
       '''
def rebuilds(stages, stage_index, instr_index, copied_changed):
    dirty = []
    for i in range(instr_index, len(stages[stage_index])):
        dirty.append((stage_index, i))
    for s, instrs in enumerate(stages):
        if s == stage_index:
            continue
        first = None
        for i, instr in enumerate(instrs):
            if instr[0] == "COPYFROM" and instr[1] == str(stage_index):
                first = i
                break
        if first is None or not copied_changed:
            continue
        for i in range(first, len(instrs)):
            dirty.append((s, i))
    return dirty
''',
       hints=['Dirty the changed stage from the changed instruction onward.', 'A later COPYFROM stays cached when the copied bytes did not change.'],
       why='The model matches the runner log for the unchanged copied file: the later COPY --from stayed CACHED.',
       starter='''
def rebuilds(stages, stage_index, instr_index, copied_changed):
    return [(stage_index, instr_index)]
''',
       check='''
stages = [
    [("RUN", "build")],
    [("RUN", "prep"), ("COPYFROM", "0"), ("RUN", "finish")],
    [("RUN", "other")],
]
assert rebuilds(stages, 0, 0, False) == [(0, 0)], "unchanged copy keeps the later COPYFROM cached"
assert rebuilds(stages, 0, 0, True) == [(0, 0), (1, 1), (1, 2)], "changed copy reruns from COPYFROM"
assert (2, 0) not in rebuilds(stages, 0, 0, True), "a stage that does not copy stays out"
'''),
    EX('dock-ex-publish', 'Who can reach the published port', 'py',
       'Write `who_can_reach(publish)`. Return `"nobody outside the container network"` for `None`, `"this Mac only"` for `"127.0.0.1:8080:80"`, and `"any host that can route to this Mac"` for `"8080:80"`.',
       '''
def who_can_reach(publish):
    if publish is None:
        return "nobody outside the container network"
    if str(publish).startswith("127.0.0.1:"):
        return "this Mac only"
    return "any host that can route to this Mac"
''',
       hints=['None means the port was not published.', 'A publish string that starts with the loopback address stays on this Mac.'],
       why='The port-publishing page says 8080:80 maps to any address on the host, and 127.0.0.1 keeps the publish on the Docker host.',
       starter='''
def who_can_reach(publish):
    return "this Mac only"
''',
       check='''
assert who_can_reach(None) == "nobody outside the container network"
assert who_can_reach("8080:80") == "any host that can route to this Mac"
assert who_can_reach("127.0.0.1:8080:80") == "this Mac only"
'''),
    EX('dock-ex-stop', 'Why the stop still waits', 'think',
       '`labapi` uses exec form and `docker stop` still waited about 10 seconds on the runner. Why? Name process 1, and say what a repair can change. Do not blame missing brackets.',
       'PID 1 ignores SIGTERM unless the program handles it. A handler in the server, or --init, can make the stop return without waiting out the grace period.',
       hints=['Look at the Dockerfile in Containers. The brackets are already there.'],
       why='The runner timed labapi at 10127 ms and the handler case at 605 ms.'),
    EX('dock-ex-debug', 'Logs or ports', 'think',
       '`docker ps` shows the container up, but `curl http://127.0.0.1:8080` fails. Which two commands do you run?',
       'docker logs, and docker inspect of the port bindings, or the PORTS column of docker ps.',
       hints=['Up does not say which host port was published.'],
       why='The process can be running and still unpublished, or published on a different port.'),
    EX('dock-ex-base', 'Which base', 'think',
       'A package has manylinux wheels and no musl wheel. Which base is the better first correction: Alpine or `python:3.13-slim`?',
       'python:3.13-slim. Alpine uses musl. Distroless may be a later final stage.',
       hints=['Name the C library Alpine uses.'],
       why='A missing musl wheel turns a small base into a source build.'),
    EX('dock-ex-socket', 'Socket and read-only', 'think',
       'A review adds `--read-only` and still mounts the Docker socket. Is that safe? Name two safer flags.',
       'No. Read-only does not make a socket mount safe. Safer flags include cap-drop ALL and no-new-privileges, plus a non-root user.',
       hints=['The socket is control of the engine.'],
       why='Anyone who can talk to the daemon can bind-mount the host root.'),
    EX('dock-ex-prune', 'What prune deletes', 'think',
       'After `docker system prune`, which of these stay: a stopped container, a dangling image, an unused named volume, an unused tagged image?',
       'The stopped container and the dangling image go. The named volume stays. The tagged image stays unless -a is added.',
       hints=['Named volumes need their own prune flag.'],
       why='Prune is not a substitute for reading docker system df.'),
    CHECK('dock-check', 'Docker checkpoint',
          Q('A tag moved. What should you pull if the bytes must not change?', [('The tag again', False), ('The digest recorded before the move', True), ('latest', False), ('The image name with no tag', False)],
            'A tag can move. A digest names the bytes.'),
          Q('When does a `RUN` instruction run?', [('Only when the container starts', False), ('At build time', True), ('Only with docker exec', False), ('Only on a Mac', False)],
            'RUN runs while the image is built.'),
          Q('`labapi` uses exec form. Why can `docker stop` still wait?', [('The brackets are missing', False), ('PID 1 ignores SIGTERM unless the program handles it', True), ('docker stop never sends SIGTERM', False), ('The image is too large', False)],
            'Exec form did not make the stop prompt. The runner timed that stop at 10127 ms.'),
          Q('A build token was passed as `ARG`. Is it safe?', [('Yes, ARG is never recorded', False), ('No. It can appear in docker history and in max-mode provenance', True), ('Yes, if the final stage is slim', False), ('Yes, on a Mac', False)],
            'The runner history and the max provenance JSON both showed the argument value. Use a secret mount.'),
          Q('Inside `web`, where does `localhost:5432` go?', [('To the db service', False), ('To web', True), ('To the Mac', False), ('To the registry', False)],
            'Inside web, localhost is web.'),
          Q('Who can try `ports: ["5432:5432"]`?', [('Only this Mac', False), ('Any host that can reach this Mac, unless a firewall stops them', True), ('Only containers', False), ('Nobody', False)],
            'A publish with no host address maps to every host address.'),
          Q('On a Mac, which host port do you publish for a local registry?', [('5000', False), ('5001', True), ('5432', False), ('80', False)],
            'TCP 5000 is AirPlay. The registry still listens on 5000 inside the container.'),
          Q('A scan reports zero findings. Is the image safe to ship?', [('Yes', False), ('No. A scan is a package snapshot, and the socket is control of the engine', True), ('Yes, if USER is root', False), ('Yes, on Alpine', False)],
            'USER, ports and privilege are a separate review.')),
    PROJECT('dock-project', 'Why is this image huge, slow to build and running as root?', 'intermediate', 90,
            ['Dockerfile', 'cache', 'non-root', 'scan'],
            P('Scope: the shipped folder and images you build. No other hosts. No public untrusted images. The listings were captured on the Ubuntu runner from the same Dockerfiles this project ships. Stop timing of these two project images was not recorded. Use the `labapi` and `hello` stops for the wait.'),
            WIDGET('wavedl', title='Docker project files', about='Each download keeps its name and SHA-256.', files=files),
            P('Offline route: read both Dockerfiles, do the labs, read the captured history, inspect and scan summaries, and write the report. Say that you did not build, run, stop or scan live.'),
            P('Pass needs size, cache and root, each with evidence, a corrected image that runs as non-root, the base choice named, and what was not checked. Do not install Trivy 0.69.4, 0.69.5 or 0.69.6. Do not mount the Docker socket.')),

    H2('See it for real', 'real'),
    P('With a runtime, build the two project images, save `docker history` and `docker inspect`, and compare them with the captured listings. Scan only those images, and only with a safe Trivy. Mac plugin paths, AirPlay and Colima file-share speed were not run on the Linux runner.'),
    *DOCKER_MORE['real'],
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources read on 26 December 2026 are listed in the Docker build plan. Next: [Cloud Computing](#cloud) runs containers on machines you rent. The first image is still the one from [Containers](#containers).'),
]

terms = [
    ('manifest digest', 'a hash that names the bytes of one image manifest'),
    ('exec form', 'a JSON start command, so the program is process 1 rather than a shell'),
    ('build cache', 'reuse of an earlier layer until an earlier instruction or its inputs change'),
    ('multi-stage build', 'a build that copies an artefact from one stage into a later stage'),
]
CHAPTER = chapter('docker', 'Docker in Depth',
                  'Read an image name, write a Dockerfile a colleague would accept, and say why stop can still wait.',
                  'containers', 160,
                  ['Read an image name and pin a digest', 'Write a Dockerfile with a non-root user and an exec-form start', 'Say why docker stop can wait after the start command is exec form', 'Choose a volume, a published port and a Compose health check', 'Scan only an image you built, and say why a clean scan is not a configuration review'],
                  blocks, terms, part='srv', file='0775-docker.gm', needs=['containers', 'servers', 'files'],
                  summary=['A tag can move. A digest names the bytes.', 'Exec form does not make stop prompt unless process 1 handles SIGTERM or an init receives it.', 'Publish a local registry on a Mac as 5001, because TCP 5000 is AirPlay.', 'A scan is a package snapshot, not a configuration review.'])
