#!/usr/bin/env python3
import argparse, sys
from pathlib import Path
from escxml import DiagnosticError, parse_file
from escxml.backends.registry import get, names

def main(argv=None):
    parser = argparse.ArgumentParser(description="Parse SCXML into language-neutral ESCXML compiler IR")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--backend", choices=names(), default="ir-json")
    parser.add_argument("--name", help="target-safe generated machine name")
    parser.add_argument("--explicit-final", metavar="STATE_ID", help="require generated main.c to finish in this top-level final state (C and C++ backends)")
    parser.add_argument("--cpp-external-host", type=Path, help="C++ source defining registerEscxmlExternalFunctions(StateMachine&); copied into generated target")
    args = parser.parse_args(argv)
    if args.cpp_external_host and args.backend != "cpp":
        parser.error("--cpp-external-host requires --backend cpp")
    if args.explicit_final is not None and args.backend not in ("c", "cpp", "python"):
        parser.error("--explicit-final is supported only with --backend c, cpp or python")
    try:
        machine = parse_file(args.input)
        get(args.backend).emit(machine, args.output, args)
        return 0
    except DiagnosticError as error:
        for diagnostic in error.diagnostics:
            print(diagnostic, file=sys.stderr)
        return 2
    except (OSError, ValueError, NotImplementedError) as error:
        print("escxmlc: %s" % error, file=sys.stderr)
        return 3

if __name__ == "__main__":
    sys.exit(main())
