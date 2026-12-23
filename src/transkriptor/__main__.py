"""Einstiegspunkt: python -m transkriptor [--worker JOB.json | --gpu-probe | Dateien ...]"""

import sys


def main() -> int:
    args = sys.argv[1:]
    if sys.platform != "win32":
        from . import linux
        linux.prepare()
        done = linux.command_line(args)
        if done is not None:
            return done
        if args and args[0] in ("--worker", "--gpu-probe"):
            linux.die_with_parent()
    if not (args and args[0] in ("--worker", "--gpu-probe")):
        from .paths import migrate_legacy
        migrate_legacy()  # vor dem ersten Zugriff auf Einstellungen und Modelle
    if args and args[0] == "--worker":
        from .worker import main as worker_main
        return worker_main(args[1])
    if args and args[0] == "--gpu-probe":
        from .gpu import probe_main
        return probe_main()
    from .app import main as app_main
    return app_main(args)


if __name__ == "__main__":
    sys.exit(main())
