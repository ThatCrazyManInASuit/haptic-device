from ase.io import read
from ase.data import covalent_radii
from ase.geometry import minkowski_reduce


def get_state_information(filename, repeat=(1, 1, 1), pbc_mode="keep"):
    atoms = read(filename)
    atoms = atoms.repeat(repeat)
    if pbc_mode != "keep":
        atoms.pbc = pbc_mode == "on"
    # Zero cell vectors have no periodic images, even with PBC forced on.
    periodic_axes = atoms.pbc & atoms.cell.mask()
    reduced_cell, _ = minkowski_reduce(atoms.cell, pbc=periodic_axes)
    return {
        "positions": atoms.get_positions().tolist(),
        "atomic_numbers": atoms.get_atomic_numbers().tolist(),
        "cell": atoms.get_cell()[:].tolist(),
        "reduced_cell": reduced_cell[:].tolist(),
        "pbc": atoms.get_pbc().tolist(),
        "radius": [covalent_radii[atom.number] for atom in atoms]
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) not in (2, 5, 6):
        raise SystemExit(
            "usage: python ase_file_io.py <structure-file> [repeat-x repeat-y repeat-z [keep|on|off]]"
        )

    filename = sys.argv[1]
    repeat = tuple(int(x) for x in sys.argv[2:5]) if len(sys.argv) >= 5 else (1, 1, 1)
    pbc_mode = sys.argv[5] if len(sys.argv) == 6 else "keep"
    if pbc_mode not in ("keep", "on", "off"):
        raise SystemExit("PBC mode must be keep, on, or off")

    info = get_state_information(filename, repeat, pbc_mode)
    print(len(info["positions"]))
    for position in info["positions"]:
        print(f"{position[0]} {position[1]} {position[2]}")
    print(" ".join(str(number) for number in info["atomic_numbers"]))
    print(" ".join(str(radius) for radius in info["radius"]))
    for row in info["cell"]:
        print(" ".join(str(value) for value in row))
    print(" ".join("1" if flag else "0" for flag in info["pbc"]))
    if len(sys.argv) == 6:
        for row in info["reduced_cell"]:
            print(" ".join(str(value) for value in row))
