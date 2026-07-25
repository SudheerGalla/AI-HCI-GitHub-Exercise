from __future__ import annotations

import argparse

from cloudmentor.config import CloudMentorConfig
from cloudmentor.ui.app import create_app
from cloudmentor.ui.local_server import run_local_server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the CloudMentor AI learning assistant.")
    parser.add_argument("--server", choices=["auto", "gradio", "local"], default="auto")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()

    config = CloudMentorConfig.from_env()
    app = create_app(config)
    use_local = args.server == "local" or (args.server == "auto" and not getattr(app, "is_gradio", False))
    if use_local:
        run_local_server(config=config, host=args.host, port=args.port)
        return
    app.launch(server_name=args.host, server_port=args.port)


if __name__ == "__main__":
    main()
