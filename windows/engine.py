"""Windows worker entry point; numerical implementation is in mechfem._bridge."""
import os
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from mechfem._bridge import Engine as SharedEngine, calculate


def _vision(data):
    from vision import read_image
    return read_image(data)


class Engine(SharedEngine):
    def __init__(self, limit=8 * 1024 * 1024):
        super().__init__(limit=limit, vision_handler=_vision)


if __name__ == "__main__":
    engine = Engine()
    if sys.argv[1:] == ["--worker"]:
        for line in sys.stdin.buffer:
            print(engine.respond(line) if len(line) <= 6000001 else '{"error":"invalid"}', flush=True)
    else:
        print(engine.respond(sys.stdin.buffer.read(6000000)))
