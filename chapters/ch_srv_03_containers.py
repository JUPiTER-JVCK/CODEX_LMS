import os

from more import *

_LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'labs', 'containers')


def _file(name):
    return open(os.path.join(_LAB, name), encoding='utf-8').read()


blocks = [
    P('[Server Basics](#servers) left you with one service on one server. A container feels like a small computer. It has its own files, its own name, its own process number 1, its own network. It is none of that. It is an ordinary process on your server which the kernel tells a few well-chosen lies. In this chapter you first build a container without Docker, from three commands. Then Docker builds an image from a program of yours and runs it as a container. After that you look at what images, limits and networks really are, and finally you let a hundred of them run on several machines without having to look after each one.'),
    P('It uses the parts from [Inside the Operating System](#os-internals). [Cloud Computing](#cloud), the next chapter, runs containers on machines you rent.'),
    H2('Namespaces: a container by hand', 'byhand'),
    P('Linux can give a process a private view of certain things. Each such view is called a **namespace**: one for process numbers, one for the host name, one for mounted files, one for the network, and a few more. On any Linux machine this is enough:'),
    TERM('''
    $ sudo unshare --fork --pid --mount-proc --uts --mount sh -c 'hostname box; hostname; ps aux'
    box
    USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
    root           1  0.0  0.0   2820  1980 ?        S    05:56   0:00 sh -c hostname box; hostname; ps aux
    root           4  0.0  0.0   7924  4252 ?        R    05:56   0:00 ps aux
    '''),
    P('The shell is process 1 and sees only itself. The host has not been renamed. Outside, the same shell is an ordinary process with a five-digit number. Add another root directory and a limit on memory, and you have what Docker does, minus the comfort.'),
    LAB('container', 'Switch the namespaces off one by one and see what becomes visible. Then set the memory limit too low.'),
    P('On a Mac there is no Linux kernel. Docker Desktop, OrbStack and Colima start one Linux VM for all containers, so their memory setting is for that whole machine; Apple’s `container` starts a lightweight VM for each container, with its own memory limit. Access to your Mac’s files is slower than on Linux.'),
    H2('Docker: your first container', 'containers'),
    P('''The commands in this section need Docker. On a Mac this book names three ways to get the `docker` command: Docker Desktop,
    OrbStack and Colima. Colima installs with Homebrew: `brew install colima docker docker-compose docker-buildx`, then `colima start`. Docker finds the Compose and Buildx plugins through `cliPluginsExtraDirs` in `~/.docker/config.json`: `/opt/homebrew/lib/docker/cli-plugins` on Apple silicon, and `/usr/local/lib/docker/cli-plugins` on Intel. If that file already exists, add the key. Do not overwrite the file. Docker Desktop and
    OrbStack also provide the `docker` command and a Linux virtual machine for the containers. Check the licence terms of Docker
    Desktop before you use it for work.'''),
    P('''A container image is a stack of read-only filesystem layers plus metadata (which command to run, which port it listens on). A
    container is a running process from that image, isolated with namespaces, as above, and limited with **cgroups**, the kernel's limits on what a group of processes may use ([cgroups: limits on processor and memory](#containers/limits)).
    It is not a VM: it shares the host's kernel, starts in milliseconds and adds almost no overhead. Here is a `Dockerfile` for the API from [Server Basics](#servers):'''),
    FILE('Dockerfile', '''
    # Small official Python base image
    FROM python:3.13-slim

    # Don't run as root inside the container
    RUN useradd --create-home app
    WORKDIR /app
    COPY api_server.py .
    USER app

    # The server must listen on all interfaces inside the container,
    # so change its bind address from 127.0.0.1 to 0.0.0.0 (or read it from an env var).
    ENV HOST=0.0.0.0 PORT=8080
    EXPOSE 8080
    HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)" || exit 1
    CMD ["python", "api_server.py"]
    '''),
    SH('''
    docker build -t labapi:1.0 .
    docker run -d --name labapi -p 127.0.0.1:8080:8080 labapi:1.0
    docker ps
    curl -s http://127.0.0.1:8080/health
    docker logs -f labapi
    docker stop labapi && docker rm labapi
    '''),
    P('`docker stop labapi` takes about 10 seconds. `api_server.py` does not handle the stop signal yet, so Docker waits and then ends the process.'),
    ANAT('Publishing a container port', [
        ('docker run', 'create and start a container'),
        ('-d', 'detached: run in the background and print the container ID'),
        ('--name labapi', 'a name to use instead of the ID in later commands'),
        ('-p 127.0.0.1:8080:8080', 'host address : host port : container port. Without the address, Docker publishes on every interface'),
        ('labapi:1.0', 'image name and tag: never deploy `latest`, you cannot tell what it was'),
    ]),
    CALLOUT('gotcha', 'Inside a container, 127.0.0.1 is the container', '''`api_server.py` binds to `127.0.0.1`, which inside the container means "only programs in this container". Docker forwards
    published ports to the container's network interface, so the server must bind to `0.0.0.0`. Add `import os` at the top of the file, then change the two lines in `__main__` to read
    `os.environ.get("HOST", "127.0.0.1")` and `int(os.environ.get("PORT", 8080))`. This is the most common "works locally, not in Docker"
    problem.'''),
    P("The server's startup line still shows `127.0.0.1` even when `HOST=0.0.0.0`, and `docker ps` and `curl` show what really works."),
    CMD('docker', 'srv-ctr', 'docker', 'Build container images and run, inspect, log and stop containers.',
        'docker build -t NAME:TAG DIR        docker run [OPTIONS] IMAGE [CMD]        docker ps | logs | exec | stop | rm',
        ['`docker` is a client for a daemon that builds images and runs containers. `build` reads a `Dockerfile` and produces an image, caching each instruction as a layer so unchanged steps are instant next time (order instructions from least to most frequently changing). `run` creates a container from an image; `exec` runs another command inside a running one.',
         'Images are referenced as `registry/name:tag`. Cloud platforms pull images from a registry such as Docker Hub, GitHub Container Registry, Amazon ECR or Google Artifact Registry, so deploying usually means `docker push` followed by telling the platform the new tag.',
         'On macOS, Docker Desktop, OrbStack and colima all provide the `docker` command and a Linux VM to run it in. Check the licence terms of Docker Desktop for work use.'],
        flags=[('-t NAME:TAG', 'name the image you build'), ('-d', 'run detached'), ('-p HOSTIP:HOST:CONTAINER', 'publish a port'), ('-e KEY=VALUE', 'set an environment variable'),
               ('-v HOSTDIR:CONTAINERDIR', 'mount a directory'), ('--rm', 'delete the container when it exits'), ('exec -it NAME sh', 'open a shell in a running container')],
        examples=[('ex', 'Build and run the lab API, reachable from this Mac only', 'docker build -t labapi:1.0 . && docker run -d --rm --name labapi -p 127.0.0.1:8080:8080 labapi:1.0'),
                  ('ex', 'Look inside a running container', 'docker exec -it labapi sh'),
                  ('pipe', 'Show the size of every local image, largest first', "docker images --format '{{.Size}}\\t{{.Repository}}:{{.Tag}}' | sort -hr")],
        gotchas=['Secrets passed with `-e` or written in a `Dockerfile` end up in `docker inspect` output or in image layers. Use your platform\'s secret store.',
                 'On Linux hosts, published ports bypass `ufw` rules (see [Server Basics](#servers)). Publish to `127.0.0.1` when a reverse proxy sits in front.'],
        see=['systemctl', 'curl'], tags=['containers']),
    H2('An image is a stack of changes', 'images'),
    P('Every line of a `Dockerfile` that changes files produces a **layer**: the difference from the one before. Layers are read-only and shared. A hundred containers from the same image need its files only once. Whatever a container writes goes into a thin layer of its own, and disappears with it.'),
    LAB('overlayfs', 'Change a file from the image and watch it being copied up. Delete one and find the marker that hides it. Then throw the container away.'),
    CALLOUT('gotcha', 'Deleted is not gone', '`COPY key.pem .` followed by `RUN rm key.pem` leaves the key in the image for good. It is in the layer below, and anybody can take it out with `docker save`. Secrets needed during the build belong in `RUN --mount=type=secret`.'),
    P('Layers are also the reason why the **order** of the lines decides how long you wait. If a layer has not changed, it is taken from the cache. From the first changed line on, everything is done again.'),
    RUN('''
    import hashlib

    SECONDS = {"FROM": 0, "COPY": 1, "RUN": 40, "CMD": 0}
    cache = set()

    def build(lines, files):
        """Returns the time of a build. A layer is known by everything that led to it."""
        key, total = "", 0
        for line in lines:
            word, _, rest = line.partition(" ")
            content = "".join(files[f] for f in sorted(files) if rest.startswith(". ") or rest.startswith(f)) if word == "COPY" else ""
            key = hashlib.sha256((key + line + content).encode()).hexdigest()
            if key not in cache:
                total += SECONDS[word]
                cache.add(key)
        return total

    careless = ["FROM python:3.13-slim", "COPY . .", "RUN pip install -r requirements.txt", "CMD python app.py"]
    careful = ["FROM python:3.13-slim", "COPY requirements.txt .", "RUN pip install -r requirements.txt", "COPY . .", "CMD python app.py"]
    files = {"app.py": "print(1)", "requirements.txt": "flask"}
    for name, lines in [("careless", careless), ("careful", careful)]:
        cache.clear()
        first = build(lines, files)
        again = build(lines, {**files, "app.py": "print(2)"})
        print(f"{name:9} first build {first} s, after changing one line of the program {again} s")
    '''),
    P('Copy what rarely changes first. The next example needs no packages at all: a small program that answers requests and knows how to stop. Put its two files in a folder of their own, so that they do not overwrite the `Dockerfile` above.'),
    FILE('app.py', _file('hello/app.py')),
    FILE('Dockerfile', _file('hello/Dockerfile')),
    P('''Those two files live in `labs/containers/hello/` of this book's repository. Put them in a folder of their own, then build the
    image `hello:1` and start a container named `hello` from it. Later sections use that image and that container.'''),
    SH('''
    docker build -t hello:1 .
    docker run -d --name hello -p 127.0.0.1:8080:8080 hello:1
    '''),
    P('The build can print `useradd warning: app\'s uid 10001 is greater than SYS_UID_MAX 999`. That warning is expected. The process still runs as uid 10001.'),
    TABLE(['Rule', 'Because'], [
        ['Small base (`-slim`, distroless) and a fixed version', 'fewer programs an attacker can use, and the same result tomorrow'],
        ['Never as root', 'if somebody gets out, they are nobody'],
        ['`CMD ["python", "app.py"]` with brackets', 'without them a shell becomes process 1, and it does not pass on the request to stop'],
        ['One process per container', 'so it can be restarted, limited and measured separately'],
        ['A `.dockerignore` with `.git`, `.env`, `node_modules`', 'otherwise all of it travels into the image'],
        ['Data in a **volume**', 'everything else is lost at the next update'],
    ]),
    H2('cgroups: limits on processor and memory', 'limits'),
    P('A namespace hides, it does not restrict. A container that sees nothing can still eat all the memory of the machine. The second half of the trick is called **cgroups**.'),
    LAB('cgroups', 'Compare the three limits. Too much CPU: slowed down. Too much memory: killed. Too many processes: refused.'),
    P('Note the difference between the first two. CPU can be taken away and given back. Memory cannot. So a process that hits its memory limit dies, with status 137, that is 128 + 9, and in its log there is nothing. `docker inspect` says `OOMKilled: true`.'),
    H2('Container networks: how it gets to the network', 'network'),
    P('**MASQUERADE** is a rule of `iptables`, the older rule language of Linux: it rewrites the source address of a packet so the reply can find its way back. [WireGuard](#vpn/wireguard) uses the same rule on a tunnel.'),
    LAB('bridgenet', 'Send a packet to the neighbour and one to the internet. Compare the sender’s address on the way. Then switch MASQUERADE off.'),
    P('Containers in the same Docker network find each other **by name**: Docker runs a small DNS server for them. So a program connects to `db`, not to an address. As with the bind address [above](#containers/containers), `localhost` inside a container means the container itself. Forgetting this is the most frequent mistake of the first week, for example when a program looks for its database there.'),
    H2('Several together: Compose', 'compose'),
    P('A program, a database, a cache: start them with one file. This one is complete and ready to run. If the `hello` container is still running, stop it first with `docker stop hello && docker rm hello`, because Compose also publishes port 8080.'),
    FILE('compose.yaml', _file('compose.yaml')),
    P('Run `docker compose down` and `up` again. The containers are new, and the count goes on. That is the volume at work.'),
    TERM('''
    $ docker compose up -d --wait
     Container notes-db-1   Healthy
     Container notes-web-1  Healthy
    $ curl -s localhost:8080
    visit number 3, counted by a database that survives
    '''),
    P('The folder `visits` holds twenty lines of Python and a Dockerfile, and all files are in [labs/containers](https://github.com/JUPiTER-JVCK/CODEX_LMS/tree/main/labs/containers) of this book’s repository. Four details are worth copying. The database has a **health check**, and the web server waits for `service_healthy`, not merely for “started”. The password comes from a file that is not in the image. `init: true` adds a tiny process 1 that passes on the request to stop. And only the web server is reachable from outside, and even that only from your own machine because of `127.0.0.1`. Docker opens ports past the firewall of many Linux systems, so a careless `5432:5432` puts your database on the internet.'),
    H2('Many machines: Kubernetes', 'kubernetes'),
    P('One server is not enough, or must not be a single point of failure. **Kubernetes** treats a group of machines as one. You do not say what to do. You write down what should be the case, “three copies of this, each with 64 MB”, and it works on that, for ever. If a machine burns down, two of the three copies are missing, and new ones start elsewhere.'),
    FILE('hello.yaml', _file('hello.yaml')),
    TABLE(['Word', 'Meaning'], [
        ['Pod', 'one or a few containers that belong together and share an address'],
        ['Deployment', '“so many copies of this pod, in this version”'],
        ['Service', 'a fixed name and address in front of changing pods'],
        ['Gateway, Ingress', 'the way in from outside, with names and [certificates](#networks/tls-in-one-page). Ingress is the older form: it still works, but it gets no new features'],
        ['ConfigMap, Secret', 'settings and passwords, kept apart from the image'],
        ['Node', 'one of the machines'],
    ]),
    H3('Where does it go?'),
    LAB('kubesched', 'Raise the request until the pod stays Pending. That is not a bug: it says that no machine has room.'),
    EX('cont-ex-sched', 'Be the scheduler', 'py',
       'Write `place(nodes, props, pods)`. `nodes` maps each name to free `(cpu, memory)`, `props` maps each node name to its properties, and `pods` is the list to place, each item `(name, cpu, memory, labels)`, in which `labels` is the set of properties a node must have. For each pod in order choose, among the nodes with enough room and all required properties, the one that has the most free CPU **after** placing it (the first by name if equal), and reduce its room. Return a dictionary from pod to node, or to `"Pending"`.',
       '''
       def place(nodes, props, pods):
           free, result = dict(nodes), {}
           for name, cpu, memory, labels in pods:
               fits = [n for n in sorted(free) if free[n][0] >= cpu and free[n][1] >= memory and labels <= props.get(n, set())]
               if not fits:
                   result[name] = "Pending"
                   continue
               best = max(fits, key=lambda n: free[n][0] - cpu)
               free[best] = (free[best][0] - cpu, free[best][1] - memory)
               result[name] = best
           return result
       ''',
       hints=['First filter, then score.', '`max` returns the first of several equal ones, so sort the names first.', '`{"gpu"} <= {"gpu", "ssd"}` asks whether all required properties are present.'],
       starter='def place(nodes, props, pods):\n    first = sorted(nodes)[0]\n    return {name: first for name, cpu, memory, labels in pods}',
       check='N = {"a": (4, 8), "b": (2, 16), "c": (8, 4)}\nP = {"b": {"ssd"}, "c": {"gpu", "ssd"}}\nr = place(N, P, [("web1", 1, 1, set()), ("web2", 4, 1, set()), ("db", 1, 10, {"ssd"}), ("ai", 1, 1, {"gpu"}), ("big", 16, 1, set()), ("web3", 4, 7, set())])\nassert r == {"web1": "c", "web2": "c", "db": "b", "ai": "c", "big": "Pending", "web3": "a"}, r\nassert N == {"a": (4, 8), "b": (2, 16), "c": (8, 4)}, "leave the input unchanged"\nassert place({"x": (1, 1), "y": (1, 1)}, {}, [("p", 1, 1, set()), ("q", 1, 1, set()), ("r", 1, 1, set())]) == {"p": "x", "q": "y", "r": "Pending"}',
       why='Kubernetes works in the same two steps: filter the nodes that are possible, then score them. “Most free afterwards” spreads the load. The opposite rule packs tightly, so that empty machines can be switched off. And “Pending” is not an error but a wish that may come true later.'),
    H3('Is it alive? Is it ready?'),
    LAB('healthcheck', 'Compare the scenarios. In the worst one a check that is too strict restarts every copy just when they are all busy.'),
    P('**Readiness** asks “may I send you visitors?”. **Liveness** asks “must I shoot you?”. The second must never depend on a database. If the database is slow, restarting your programs makes nothing better and everything worse.'),
    H3('How many?'),
    LAB('autoscale', 'Step through the day. Up quickly, down slowly. What would happen the other way round?'),
    H2('Rolling updates: exchange a wheel while driving', 'rollout'),
    P('A new version is ready. How does it get out without anybody noticing?'),
    LAB('deployments', 'Compare the four methods. Which needs twice the machines? Which hits only one visitor in twenty if the new version is broken?'),
    P('All of them require that two versions can run side by side for some time. Above all that concerns the database. Change it in steps: first add the new column, then deploy the program that uses it, and remove the old one a week later.'),
    P('The other half is the art of leaving. When a pod is to go, it receives the signal `SIGTERM`. It should then accept no new visitors, finish what has been started, and end.'),
    LAB('gracefulshutdown', 'Set the grace period shorter than the longest request and count the errors.'),
    P('The little program from above does it properly. A request that takes four seconds is running when it is asked to stop:'),
    TERM('''
    $ curl -w '%{http_code} after %{time_total}s\\n' localhost:8080/slow &
    $ docker stop -t 10 hello && docker logs hello
    that took a while
    200 after 4.002788s
    asked to stop
    "GET /slow HTTP/1.1" 200 -
    closed cleanly
    '''),
    P('A process 1 that does **not** handle the signal ignores it. Then `docker stop` waits for ten seconds and pulls the plug. If your containers always take exactly ten seconds to stop, this is why.'),
    H2('One server, Compose or Kubernetes: do I need this?', 'need'),
    TABLE(['Your situation', 'Good enough'], [
        ['One small service', 'one server and a systemd unit'],
        ['A few services, one machine', 'Docker Compose'],
        ['You do not want to look after servers', 'a platform such as Cloud Run, Fly.io or Render, which takes your image'],
        ['Several teams, many services, several machines', 'Kubernetes, preferably managed by a provider'],
    ]),
    P('Kubernetes solves problems of large systems, and it has a cost, even at rest. Choosing it for a blog is like buying a crane to hang up a picture.'),
    H2('Practice', 'practice'),
    CHECK('cont-check', 'Check your understanding',
          Q('A program in a container connects to `localhost:5432` and finds no database, although one is running in another container. Why?', [('`localhost` is the container itself', True), ('The database needs a restart', False), ('Port 5432 is reserved', False)], 'Use the name of the other service.'),
          Q('Your container ends with status 137 and no message. What do you suspect?', [('It exceeded its memory limit and was killed', True), ('A syntax error', False)], '137 = 128 + 9, signal 9. Look for `OOMKilled`.'),
          Q('Which check may lead to a restart?', [('The liveness probe', True), ('The readiness probe', False)], 'Readiness only decides about visitors.'),
          Q('Why do you copy `requirements.txt` before the rest of the code?', [('So that installing packages stays in the cache when only the code changes', True), ('Because pip demands it', False)], 'From the first changed layer on, everything is built again.'),
          Q('Why should a container\'s server bind to 0.0.0.0 rather than 127.0.0.1?', [('It is faster', False), ('Published ports arrive on the container\'s network interface, not its loopback', True), ('Docker requires it for TLS', False), ('127.0.0.1 is reserved for the host', False)],
            'Inside the container, loopback is the container itself. Port publishing forwards to the container\'s own interface.')),
    PROJECT('cont-project', 'From script to rolling update', 'intermediate', 90, ['Docker', 'Compose', 'Kubernetes'],
            H3('Pack'), P('Put a small service of yours into an image. Not as root, with a health check, below 200 MB. Check with `docker run --read-only --cap-drop ALL` whether it really needs nothing else.'),
            H3('Combine'), P('Write a Compose file with a database in a volume. Delete all containers and start again: are the data still there?'),
            H3('Exchange'), P('`kind` is a tool that runs a Kubernetes cluster inside Docker. On a Mac, install it with `brew install kind`. Start a small cluster with `kind create cluster`, load your image with `kind load docker-image`, and apply a manifest like the one above. Send a request every 100 ms in one window and change the version in another. Not one request should fail.')),
    H2('See it for real: look into a container and an image', 'real'),
    P("With Docker installed you can look at a container from the inside and the outside, which is most of what cloud computing builds on."),
    P("If the Compose example still runs, stop it first with `docker compose down`, because it holds port 8080."),
    SH("docker run --rm -d --name web -p 127.0.0.1:8080:80 nginx"),
    SH("curl -sI http://localhost:8080 | head -3"),
    SH("docker ps"),
    SH("docker exec web nginx -v"),
    SH('''
    docker history hello:1                               # one line per layer, with its size
    docker run --rm -it --entrypoint sh hello:1          # look around inside
    docker inspect -f '{{.State.OOMKilled}} {{.State.ExitCode}}' web
    docker stats --no-stream                             # what each one uses of its limit
    '''),
    SH("docker stop web"),
    P("The `web` container answers on a port of your Mac, appears in `docker ps` and can be entered and inspected; `--rm` removes it when stopped."),
    P('The tool [dive](https://github.com/wagoodman/dive) shows which file came with which layer. The official [Kubernetes tutorial](https://kubernetes.io/docs/tutorials/kubernetes-basics/) walks through a cluster you start yourself, beginning with Minikube. And Kelsey Hightower’s [Kubernetes the Hard Way](https://github.com/kelseyhightower/kubernetes-the-hard-way) builds a cluster piece by piece. After that no part of it is magic any more.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('A cluster needs machines underneath, and few people own a room full of them. Next: [Docker in Depth](#docker) reads the image name, the Dockerfile and the stop signal. After it, [Cloud Computing](#cloud) rents machines by the minute, with a network and permissions around them. Then [AWS](#aws), [Google Cloud](#gcp) and [Cloudflare](#cloudflare) use the provider names, and [Terraform and OpenTofu](#terraform) describes those machines in the same way as a cluster describes its containers.'),
]

CHAPTER = chapter('containers', 'Containers and Kubernetes from the Inside',
                  'Build a container by hand, then with Docker. Stack images, set limits, and let a cluster look after the rest.', 'cloud', 100,
                  ['Explain which parts of Linux make a container', 'Containerise a service and run it locally with the right port and bind address', 'Write a small, safe image that builds quickly', 'Combine services with Compose', 'Read a Kubernetes manifest and roll out without errors'],
                  blocks, [('container', 'an isolated process started from an image of filesystem layers, sharing the host kernel'),
                           ('namespace (Linux)', 'a private view of processes, files, names or the network for a group of processes'),
                           ('cgroup', 'a limit on what a group of processes may use'),
                           ('layer (container image)', 'the changes one step of an image adds to the one before'),
                           ('volume', 'storage that outlives the container'),
                           ('pod', 'the smallest unit in Kubernetes: containers that share an address'),
                           ('readiness probe', 'the question whether a pod may receive visitors'),
                           ('rolling update', 'replacing copies one after the other so that enough are always running'),
                           ('graceful shutdown', 'finishing open requests before ending')],
                  part='srv', file='400-containers.gm',
                  needs=['servers', 'os-internals', 'networks'],
                  summary=['A container is an ordinary process with namespaces for a private view of processes, names, files and the network. cgroups limit what that group of processes may use.',
                           'On a Mac, Docker Desktop, OrbStack or Colima supplies the `docker` command. An image is built from a `Dockerfile`; `hello:1` is built from the hello files before later commands use it.',
                           'Layers are read-only and shared. Copy what rarely changes first, never run as root, and keep data in a volume.',
                           'Compose starts several services from one file. Kubernetes keeps a declared number of copies running and can replace them without dropping every visitor.',
                           'Inside a container, `localhost` is the container itself. A published port arrives on the container’s network interface, so the server binds to `0.0.0.0`.'])
