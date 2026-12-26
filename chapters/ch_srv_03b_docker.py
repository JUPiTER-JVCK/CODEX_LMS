from lib import *
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


def lab(name, ident, title, about):
    return WIDGET(name, id=ident, title=title, about=about)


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
    P('The poor history adds to 1113.4 MB, and the corrected history adds to 118.5 MB. The worked example below, From 1.1 GB to 119 MB, uses those two listings. 1.1 GB is 1113.4 MB written as gigabytes. 119 MB is the corrected image rounded to the nearest megabyte. A time or a size quoted from 26 December 2026 was recorded on a GitHub Ubuntu 24.04 runner with Docker Engine 28.0.4.'),
    H3('From 1.1 GB to 119 MB', 'from-1-1-gb'),
    P('`poor-history.txt` prints these sizes: Debian base 120 MB, apt layers 60.1 MB, 186 MB and 17.9 MB, build tools 658 MB, Python 71.4 MB, and `COPY . .` 90 B. The sum is 1113.4 MB. `good-history.txt` prints Debian slim 79.1 MB, apt 3.66 MB, Python 35.7 MB, `useradd` 3.86 kB, and `COPY app.py` 14 B. The sum is 118.5 MB.'),
    TABLE(['What changed', 'Removed or replaced', 'Size that left or shrank'], [
        ['slim base instead of full `python:3.13`', 'the 120 MB base, and the build-tools layers', '120 MB became 79.1 MB; 658 MB, 186 MB and 60.1 MB are not in the slim history'],
        ['a smaller Python install', 'the 71.4 MB Python layer', '71.4 MB became 35.7 MB'],
        ['`.dockerignore`, and copy only `app.py`', 'the context copy of the whole folder', '90 B became 14 B'],
        ['a non-root user', 'nothing in the large layers', 'adds 3.86 kB'],
    ], 'Which change removed which size'),
    P('The difference is 1113.4 − 118.5 = 994.9 MB. Most of it is the full base and the compiler packages that the slim image does not carry. Copying only `app.py` changes the last layer by tens of bytes. The size drop is the base and the packages, not the application file.'),
    P('On a Mac, Docker Desktop, OrbStack and Colima each start a Linux virtual machine. Colima still starts with `colima start`. Compose and Buildx are separate Homebrew formulae: `brew install docker-compose docker-buildx`. Docker does not expand `$HOMEBREW_PREFIX`. On Apple silicon, add this key to `~/.docker/config.json` if the file already exists, and do not overwrite the file: `"cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]`. On Intel the prefix is `/usr/local/lib/docker/cli-plugins`. The Colima installation page shows a different method, a symlink into `~/.docker/cli-plugins`. This chapter teaches the Homebrew key.'),
    P('A tag names an image. A base supplies the operating-system files. A start command decides which process becomes process 1. A published port decides who can open that process from outside. None of those decisions is visible in the short `docker run` line. The labs on this page are simplified models.'),

    H2('Image names, tags and digests', 'names'),
    P('An image name has a registry, a repository and a tag. `python:3.13-slim` means the Docker Hub library repository `python` and the tag `3.13-slim`. `ghcr.io/example/app:1` names the registry, the repository and the tag. A tag is a label the publisher can move. The same tag pulled on two days can name two different sets of bytes.'),
    P('A digest names the bytes of one manifest. The usual form is `sha256:` followed by 64 hexadecimal characters. Pulling `repository@sha256:...` asks for that manifest. Pulling `repository:tag` asks for whatever the tag names at that moment. If the bytes must not change, record the digest when the image is accepted, and pull that digest afterwards. Pulling the tag again follows the tag. Pulling `latest` follows another tag.'),
    P('The local Id and the repository digest answer different questions. On the Ubuntu runner, `hello:1` had Id `sha256:c89577b0dd2afb4c1810e435b2c6ecc636e204b2b91679bb6148eaa12f38cc3f` and RepoDigests `[]`. That image had been built there and had not been pulled, so Docker had no repository digest to store. The pulled base `python:3.13-slim` had Id `sha256:1aa6f25f1b9e3956c73e545a3d8077d93cde4396a8455a7fb29e46842bd3ca13` and RepoDigest `python@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f`. An empty RepoDigests list does not mean the image has no Id. The runner files still use the tag `python:3.13-slim`. Hub `latest` that day was `3.15.3`.'),
    P('A `linux/amd64` image on an arm64 host needs emulation, including when the start command is a script. The interpreter inside that image is itself an amd64 program. The runner was `linux/amd64`. A Mac with Apple silicon is `arm64`. A multi-arch tag can supply a native variant when the publisher provides one.'),
    RUN('name = "python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f"\nprint(name.split("@")[0])\nprint(name.split("@")[1][:19])\n',
        out='python:3.13-slim\nsha256:8ecf205d1da0\n'),
    P('The short prefix in that runnable only shows the digest form. A real pull uses the whole digest. A matching prefix is not a match. The lab’s labels `D1` and `D2` are not manifest hashes.'),
    lab('dockdigest', 'lab-dock-digest', 'Name, tag and digest', 'Pull by tag or by digest, then move the tag. Host and image decide whether the platform line says needs emulation.'),

    H2('Dockerfiles, stop signals and ARG', 'dockerfiles'),
    P('A Dockerfile is a list of instructions. `FROM` chooses the base. `WORKDIR` sets the directory later instructions use. `COPY` puts files from the build context into the image. `RUN` executes a command while the image is built. `USER` sets the user for later instructions and for the start. `CMD` and `ENTRYPOINT` set what runs when a container starts. `EXPOSE` documents a port. It does not publish that port on the host.'),
    P('The build context is the directory sent to the builder. A `.dockerignore` file leaves paths out of that context. `.env` and `.git` belong on that list. A secret that never enters the context cannot be copied by a later `COPY . .`. The poor project Dockerfile starts `FROM python:3.13`, copies everything, and starts with exec form. The corrected Dockerfile starts from `python:3.13-slim`, creates user `10001`, copies only `app.py`, and sets `USER 10001`. The corrected folder also ships `.dockerignore`. A numeric `USER` still works when the name is missing from a later base. The poor inspect listing shows an empty user, which means root. The corrected listing shows `10001`.'),
    FILE('poor/Dockerfile', 'FROM python:3.13\nCOPY . .\nCMD ["python", "app.py"]\n'),
    FILE('good/Dockerfile', 'FROM python:3.13-slim\nRUN useradd --system --uid 10001 app\nWORKDIR /app\nCOPY app.py .\nUSER 10001\nCMD ["python", "app.py"]\n'),
    P('The start command has two spellings. Shell form, `CMD python app.py`, starts a shell, and that shell is process 1. Exec form, `CMD ["python", "app.py"]`, starts the program as process 1. [Containers](#containers) already uses exec form for `labapi`, `CMD ["python", "api_server.py"]`, and already says `docker stop labapi` waits because `api_server.py` does not handle the stop signal. The wait is not a missing pair of brackets.'),
    P('`docker stop` sends `SIGTERM`, waits the grace period, then sends `SIGKILL`. On Linux the default grace is 10 seconds. Process 1 ignores a signal whose action is the default. A program that never installs a `SIGTERM` handler therefore ignores the stop, and the engine waits out the grace period. A handler can shut the server down. When the same thread is inside `serve_forever()`, the shutdown call must run on another thread, because a shutdown call on the serving thread waits for the loop it is trying to stop. `hello/app.py` calls shutdown from another thread.'),
    WIDGET('dockstopfig', title='Stop signal', about='SIGTERM, the grace period, and SIGKILL.'),
    TABLE(['Case', 'Process 1', 'Runner stop'], [
        ['hello:1', 'program, with a handler', '2608 ms'],
        ['labapi', 'program, no handler', '10127 ms'],
        ['shell form', 'shell', '10129 ms'],
        ['exec form, no handler', 'program', '10126 ms'],
        ['exec form, with a handler', 'program', '605 ms'],
        ['exec form, with --init', 'docker-init', '116 ms'],
    ], 'Stop cases measured on the Ubuntu runner on 26 December 2026'),
    P('Each of those stops waited until the server answered before `docker stop` was sent. `hello:1` answered `hello from 27bdddfb6d9e, version 1`, then logged `asked to stop` and `closed cleanly`. `labapi` answered `{"status": "ok", "uptime": 0}`. `--init` runs `docker-init` as process 1. That init receives the signal, forwards it, and reaps child processes.'),
    P('Treat every `ARG` value as public. A build argument is not a secret, even when one Docker page says the value is not persisted in the final image. The runner showed where that value can still be read.'),
    TABLE(['Where', 'What was visible'], [
        ['`docker history --no-trunc argdemo:1`', '`ARG NOTE=visible-arg`, and a `RUN` line that echoed `$NOTE`'],
        ['default provenance on `127.0.0.1:5001/argdemo:1`', 'a manifest, digest `sha256:45de2efb768560e33e8285c384bca22140587fe29f24ac14eaa9c12284d138d1`'],
        ['`mode=max` provenance JSON', '`ARG NOTE=visible-arg`'],
        ['a secret mount', 'the token stayed out of history and provenance'],
        ['`ENV`', 'the variable stays in the image configuration and in `docker inspect`'],
    ], 'Where a build argument can be seen'),
    lab('dockorder', 'lab-dock-order', 'Dockerfile order, context and base', 'Select a line, then Move up or Move down. Ignore paths, the base and the start command change the listing.'),
    lab('dockstop', 'lab-dock-stop', 'The stop that still waits', 'Choose a scenario and send the stop. Compare exec form with no handler against a handler and --init.'),

    H2('Choosing a base image', 'bases'),
    P('Choose the base from the package, not from the smallest name. The full `python:3.13` image is based on `buildpack-deps`. It carries compilers and headers, and it can show a second distribution Python. `python:3.13-slim` is the smaller Debian-based image. A source build can fail there until compiler packages are installed. Compile in a build stage, then copy only the result into a slim final stage.'),
    TABLE(['Base', 'C library', 'Shell', 'What it costs'], [
        ['python:3.13', 'glibc', 'yes', 'compilers and a second distro Python'],
        ['python:3.13-slim', 'glibc', 'yes', 'a source build may need a compiler stage'],
        ['Alpine', 'musl', 'yes', 'a missing musl wheel becomes a source build'],
        ['distroless', 'glibc, on the Debian image', 'no', 'no shell, and the start must be exec form'],
    ], 'Base image trade-offs'),
    P('Alpine is small and uses musl rather than glibc. A package that publishes manylinux wheels and no musl wheel is a poor first fit for Alpine. Distroless has no shell, so `docker exec` of `sh` fails, and the start command must be a vector. Docker Hardened Images have a free community tier. Select and Enterprise are paid, and those terms can change. Read the current page before treating a hardened image as free.'),

    H2('Layers and the build cache', 'layers'),
    P('Each instruction that changes the filesystem can become a layer. The builder reuses a cached layer until an earlier instruction changes, or until an input of that instruction changes. Read a build log from the top. `CACHED` means the builder reused the layer. The first line that is not cached is the first change. Every later instruction in that stage runs again. [Containers](#containers) already has the OverlayFS lab, a Python cache model, and a checkpoint on copying `requirements.txt` first.'),
    WIDGET('docklayers', title='Image layers', about='Read-only layers, and the writable layer of one container.'),
    P('For `COPY`, the cache-invalidation page says the builder calculates a checksum from file metadata, and that modification time is not taken into account. Changing the file’s contents does invalidate the layer. A later `RUN rm` does not remove a secret that an earlier layer already stored. The earlier layer remains in the image history.'),
    P('A two-stage image was rebuilt after one first-stage instruction changed to `RUN cp /payload /built && echo first-stage-changed >/dev/null`, and the copied file stayed the same. The log marked `COPY src/payload /payload` as `CACHED`, ran the changed `RUN`, and marked `COPY --from=build /built /built` as `CACHED`. When the payload bytes then changed, the later `COPY --from` ran. A separate build with `RUN --mount=type=cache` completed. That mount keeps a cache directory across builds without storing the directory in the image layer. The teaching seconds in the cache lab are weights.'),
    RUN('steps = ["FROM", "COPY lock", "RUN install", "COPY app", "CMD"]\nchanged = "COPY app"\nstart = steps.index(changed)\nprint(" ".join(steps[:start]) + " CACHED")\nprint(" ".join(steps[start:]) + " RUN")\n',
        out='FROM COPY lock RUN install CACHED\nCOPY app CMD RUN\n'),
    lab('dockcache', 'lab-dock-cache', 'Cache invalidation', 'Choose the order, change app.py, then rebuild. The CACHED and RUN marks follow the change.'),

    H2('Multi-stage builds and platforms', 'stages'),
    P('A multi-stage build names more than one `FROM`. An early stage can compile. A later stage starts from a smaller base and copies only the artefact with `COPY --from`. BuildKit builds the stages the target depends on. A stage that nothing copies from, and that is not the target, can be left out of the final image. The shipped image can leave the compiler, the headers and the source tree behind.'),
    P('Platform is a separate fact from stage count. The program in the final image must match the host architecture, or the host must emulate the other architecture. A Python script copied into an amd64 image is still started by the amd64 interpreter in that image. Splitting the build into stages does not change that. Rebuild the image for the host, or accept emulation and say so.'),
    lab('dockstage', 'lab-dock-stage', 'Multi-stage size and platform', 'Move the slider, set the architectures, and turn the script toggle on. The platform line follows the architectures.'),

    H2('Volumes, bind mounts and tmpfs', 'volumes'),
    P('The writable layer belongs to one container. `docker rm` deletes that layer. A named volume survives `docker rm`. Data that must outlive the container belongs in a volume, or outside Docker altogether. An empty named volume copies files that were already at the mount path. A non-empty volume hides those files. A bind mount maps a host path into the container and hides files already at the mount path. If a config file seems to vanish after a mount, look at the mount before rebuilding the image.'),
    TABLE(['Store', 'Survives docker rm', 'Where the files live'], [
        ['writable layer', 'no', 'that container'],
        ['named volume', 'yes', 'inside the Linux virtual machine on a Mac'],
        ['bind mount', 'yes, in the host folder', 'a host path, hidden image files at the mount'],
        ['tmpfs', 'no', 'memory, counted against the memory limit'],
    ], 'Where container data lives'),
    P('On a Mac, the engine runs in a Linux virtual machine. A bind mount crosses into that virtual machine. A database that writes many small files is a poor fit for a bind mount there. A named volume keeps the database files inside the virtual machine.'),
    P('A tmpfs mount is memory. It disappears when the container stops, and it counts against the memory limit. The tmpfs page says the feature is available when Docker runs on Linux. On a Mac the engine is the Linux virtual machine, so the Linux rule is the one that applies inside that machine. A process that must write a scratch file under `--read-only` can use a tmpfs for that path.'),
    lab('dockvolume', 'lab-dock-volume', 'Volume, bind and tmpfs', 'Store a row, remove the container, and read where the row still is.'),

    H2('Names and published ports', 'networks'),
    P('On a user-defined network, containers reach each other by name. From `web`, the database is `db:5432`. Inside `web`, `localhost` is `web`. A connection from `web` to `localhost:5432` does not reach `db`. The default bridge does not give the same name lookup. Put the two services on a user-defined network when they must reach each other by name. A database used only by `web` does not need a published port.'),
    P('`-p 8080:80` publishes on all host addresses. `127.0.0.1:8080:80` keeps the publish on the Docker host. Any host that can route to the Mac can try the first form, unless a firewall stops them. Apple’s support page says TCP 5000 is used by AirPlay. Publish a local registry on a Mac as `127.0.0.1:5001:5000`. The registry still listens on 5000 inside the container. The Ubuntu runner also published host port 5000, because that Linux machine has no AirPlay. That Linux note is not the Mac instruction.'),
    WIDGET('dockports', title='Published ports', about='The Mac reaches host port 5001. The registry still listens on 5000.'),
    P('On Docker Desktop, binding a Mac service to `127.0.0.1` does not by itself stop containers from reaching it. That note is limited to Docker Desktop.'),
    lab('docknet', 'lab-dock-net', 'Names and published ports', 'Connect from web, then try the registry publish. The AirPlay line is a model of the macOS conflict.'),

    H2('Compose with docker compose', 'compose'),
    P('Write `docker compose`, not the old `docker-compose` binary. Short `depends_on` waits until the other service has started. Started is not the same as ready. `service_healthy` waits for the health check. A password belongs in a secret file, not in the image. Compose can mount that file under `/run/secrets`. `labs/containers/compose.yaml` uses `service_healthy`, a secret file, a named volume, loopback publish, `init: true`, `read_only` and `cap_drop`. Its database tag is `postgres:19`.'),
    P('On the runner, the short form left `notes-db-1` healthy and did not list the web service as healthy in `docker compose ps`. The web log showed `psycopg.OperationalError: connection failed` and `Connection refused`. The healthy form listed both `notes-db-1` and `notes-web-1` as healthy, with web published on `127.0.0.1:8080`. `docker compose down` keeps a named volume. `docker compose down -v` deletes it.'),
    lab('dockcompose', 'lab-dock-compose', 'Compose health and secrets', 'Step the timeline for both depends_on forms, then compare down with down -v.'),

    H2('Registries', 'registries'),
    P('A registry stores images. Docker Hub limits unauthenticated pulls; those numbers change, so read the current usage page. A first publish to GitHub Container Registry defaults to private. A private package stays private until someone changes the visibility. The runner started `registry:3` with `-p 127.0.0.1:5001:5000` and pushed `127.0.0.1:5001/hello:1`. The push log showed layers prepared and some layers mounted from an earlier image. A layer the registry already has does not need to be uploaded again. Provenance was inspected on that same registry, because `docker buildx imagetools inspect` reads a registry rather than a local tag.'),

    H2('Scanning an image you built', 'scanning'),
    P('Install Trivy from the official Homebrew formula `trivy`, then check `trivy --version`. A default Homebrew install may pour a bottle. The formula source builds from the v0.77.0 tarball. If you download a GitHub archive, pin the version, check the published checksum, and verify the sigstore bundle. Do not install 0.69.4, 0.69.5 or 0.69.6, and do not install an unpinned `latest` from a channel you cannot identify. Scan only an image you built or this chapter shipped.'),
    P('Trivy 0.77.0 reported `hello:1` total 233 findings, with 0 critical, and `poor:1` total 3868 findings, with 7 critical. Those counts are a package snapshot from 26 December 2026. The poor image inspected as an empty user, which means root, and ports null. The corrected image inspected as user `10001` and ports null. Image inspect does not show a running container’s publish. A clean scan is not a configuration review.'),
    lab('dockscan', 'lab-dock-scan', 'Read a scan', 'Filter findings, then turn on the USER and ports review. The finding IDs are FIXTURE labels.'),

    H2('Running with less privilege', 'privilege'),
    P('The Docker socket is root on the engine. Anyone who controls the daemon can bind-mount the host root. Do not mount the socket into an application container. Default capabilities are an allow-list. `--cap-drop ALL`, `--read-only`, `--security-opt no-new-privileges=true` and a non-root user reduce privilege. `--privileged` is not a sandbox. Read-only does not make a socket mount safe.'),
    P('The hardened `hello:1` run was detached, answered `hello from 4b0722815660, version 1`, and was then stopped. If a later run fails because the server needs a writable path, add a tmpfs. Read-only is for a process that does not write.'),

    H2('Debugging a container', 'debug'),
    P('When `docker ps` shows the container up and `curl` to the published port fails, read `docker logs` and the port bindings from `docker inspect` or the PORTS column. `docker ps -a` also shows containers that have exited. `docker exec` runs a command inside, and it needs a program that exists in the image. `docker history` shows how the image was built. `docker stats` shows use against the limit. The short Compose run is a debug example: the web log named the refused connection, and the repair was the health condition.'),

    H2('Disk, prune and restart', 'upkeep'),
    P('`docker system df` shows images, containers, local volumes and build cache. Networks are omitted. On the runner the table showed Images 19, 4.075GB, reclaimable 3.772GB (92%); Containers 2, 9.907kB; Local Volumes 2, 237MB; Build Cache 61, 6.878kB. Those numbers are that runner after the builds of 26 December 2026, not a reader’s disk.'),
    TABLE(['Command', 'Removes', 'Leaves'], [
        ['docker system prune', 'stopped containers, dangling images, unused networks and unused build cache', 'volumes, and tagged images unless -a'],
        ['docker volume prune', 'unused anonymous volumes', 'named volumes'],
        ['docker volume prune --all', 'unused named volumes', 'volumes still attached'],
    ], 'What prune deletes'),
    P('Restart policies are `no`, `on-failure`, `always` and `unless-stopped`. `unless-stopped` stays down after a deliberate `docker stop`. `always` comes back when the daemon starts, even after that stop. Do not combine a restart policy with a host process manager.'),

    H2('Common mistakes', 'mistakes'),
    UL('Pulling a tag again after the publisher moved it.',
       'Blaming the `labapi` stop wait on missing brackets.',
       'Putting a token in `ARG` or `ENV`.',
       'Publishing a database port on every interface.',
       'Treating a scan with zero findings as proof that the image is safe to ship.',
       'Mounting the Docker socket into the app.'),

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
            P('The shipped folder holds a poor Dockerfile and a corrected one. The question is why the poor image is huge, slow to build and still running as root. Scope: that folder and the images you build from it. No other hosts. No public untrusted images.'),
            WIDGET('wavedl', title='Docker project files', about='Each download keeps its name and SHA-256.', files=files),
            H3('Question'),
            P('Write the question. Name the shipped folder. Say that you will not scan any other host and will not run an untrusted public image.'),
            H3('Collect'),
            P('Hash the shipped files with `shasum -a 256` and compare each digest with the download. With a runtime, start the engine, build both images, save `docker history` and `docker inspect`, and record whether stop returns at once. Scan only those images, and only if Trivy is the official formula or a pinned verified release. Do not install Trivy 0.69.4, 0.69.5 or 0.69.6. Use the `labapi` and `hello` stops for the wait. Check the collection by matching each hash and by keeping the saved history and inspect text. Offline route: read both Dockerfiles, do the labs, and read the recorded history, inspect and scan summaries. Say that you did not build, run, stop or scan live.'),
            H3('Inspect'),
            P('Read the base image, the size evidence from history, the layer order, `USER`, the form of `CMD`, whether stop waited, the published ports, and whether the dummy `.env` entered the build context. The Containers panel may sit beside `docker ps` and `docker inspect`. Check each finding against the saved text or the recorded summary, not against memory.'),
            H3('Explain'),
            P('Explain size from the base and any leftover files, speed from the cache order, and root from a missing `USER`. If the poor app ignores `SIGTERM`, say that stop waited even though the start command is already exec form. Name the base-image trade-off. Check the explanation by pointing at the line in the Dockerfile or the history that shows each fault.'),
            H3('Report'),
            P('The report answers the question, lists the findings in fix order, says what was already fine, and says what was not checked. Pass: size, cache and root each have evidence; the corrected image runs as non-root; the base choice is named; the report says what was not checked. Do not mount the Docker socket. Do not commit a real secret.')),

    H2('See it for real', 'real'),
    P('With a runtime, build the two project images, save `docker history` and `docker inspect`, and compare them with the recorded listings. Scan only those images, and only with a safe Trivy.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Pages named above were read on 26 December 2026. Runner numbers are from that day on the Ubuntu runner. Next: [Cloud Computing](#cloud) runs containers on machines you rent. The first image is still the one from [Containers](#containers).'),
]

terms = [
    ('manifest digest', 'a hash that names the bytes of one image manifest'),
    ('exec form', 'a JSON start command, so the program is process 1 rather than a shell'),
    ('build cache', 'reuse of an earlier layer until an earlier instruction or its inputs change'),
    ('multi-stage build', 'a build that copies an artefact from one stage into a later stage'),
]
CHAPTER = chapter('docker', 'Docker in Depth',
                  'Read an image name, write a Dockerfile a colleague would accept, and say why stop can still wait.',
                  'containers', 135,
                  ['Read an image name and pin a digest', 'Write a Dockerfile with a non-root user and an exec-form start', 'Say why docker stop can wait after the start command is exec form', 'Choose a volume, a published port and a Compose health check', 'Scan only an image you built, and say why a clean scan is not a configuration review'],
                  blocks, terms, part='srv', file='0775-docker.gm', needs=['containers', 'servers', 'files'],
                  summary=['A tag can move. A digest names the bytes.', 'Exec form does not make stop prompt unless process 1 handles SIGTERM or an init receives it.', 'Publish a local registry on a Mac as 5001, because TCP 5000 is AirPlay.', 'A scan is a package snapshot, not a configuration review.'])
