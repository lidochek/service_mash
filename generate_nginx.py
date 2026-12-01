import json
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent


def generate(config_dir=ROOT / "configs", output_dir=ROOT / "nginx"):
    configs = {path.stem: json.loads(path.read_text()) for path in Path(config_dir).glob("*.json")}
    if not configs:
        raise ValueError(f"No JSON configs in {config_dir}")
    template = Template((ROOT / "templates/nginx.conf.template").read_text())
    files = {}
    for service, config in configs.items():
        peer = config["peer"]
        peer_replicas = configs[peer]["replicas"]
        upstreams = "\n".join(
            f'        server 127.0.0.1:{replica["tls_port"]} max_fails=1 fail_timeout=2s;'
            for replica in peer_replicas
        )
        for index, ports in enumerate(config["replicas"], 1):
            files[f"{service}-{index}.conf"] = template.substitute(
                service=service, peer=peer, upstreams=upstreams,
                peer_count=len(peer_replicas), **ports,
            )
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (output_dir / name).write_text(text)
    for path in output_dir.glob("*.conf"):
        if path.name not in files:
            path.unlink()


if __name__ == "__main__":
    generate()
    print("Generated configs in nginx/")
