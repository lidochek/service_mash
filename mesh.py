import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
NGINX = os.environ.get("NGINX_BINARY", "nginx")


def load_replicas():
    replicas = []
    for service, path in (
        ("exchange-api", ROOT / "configs/exchange-api.json"),
        ("rate-analyst", ROOT / "configs/rate-analyst.json"),
    ):
        try:
            config = json.loads(path.read_text())
            for index, ports in enumerate(config["replicas"], 1):
                ports = {key: ports[key] for key in ("app_port", "proxy_port", "tls_port")}
                replicas.append((service, index, ports))
        except KeyError as error:
            raise ValueError(f"{path}: missing required field {error.args[0]!r}") from None
    return replicas


def nginx_command(service, index):
    directory = ROOT / ".runtime" / service / str(index)
    return [NGINX, "-p", str(directory) + "/", "-c", "nginx.conf", "-e", "stderr"]


def prepare(replicas):
    subprocess.run(["sh", "certs/generate.sh"], cwd=ROOT, check=True, capture_output=True, text=True)
    for service, index, _ in replicas:
        directory = ROOT / ".runtime" / service / str(index)
        for folder in ("logs", "tmp/client", "tmp/proxy"):
            (directory / folder).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "nginx" / f"{service}-{index}.conf", directory / "nginx.conf")
        subprocess.run(nginx_command(service, index) + ["-t"], check=True,
                       capture_output=True, text=True)


def run(replicas):
    children = []

    def stop(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    try:
        for service, index, ports in replicas:
            env = {**os.environ, "REPLICA": f"{service}-{index}",
                   "PORT": str(ports["app_port"]), "PROXY_PORT": str(ports["proxy_port"])}
            app = [sys.executable, "-m", "services." + service.replace("-", "_")]
            for command in (app, nginx_command(service, index)):
                children.append(subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True))
        print("Started.", flush=True)
        while True:
            for child in children:
                if child.poll() is not None:
                    raise RuntimeError(f"Process {child.pid} exited ({child.returncode})")
            time.sleep(.2)
    except KeyboardInterrupt:
        pass
    finally:
        for child in children:
            try:
                os.killpg(child.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        for child in children:
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            finally:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()


if __name__ == "__main__":
    try:
        if sys.argv[1:] not in ([], ["init"]):
            raise ValueError("Usage: python mesh.py [init]")
        replicas = load_replicas()
        prepare(replicas)
        if not sys.argv[1:]:
            run(replicas)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(getattr(error, "stderr", None) or str(error), file=sys.stderr)
        sys.exit(1)
