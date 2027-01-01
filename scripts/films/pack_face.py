"""Nén ICT-FaceKit (MIT, USC Institute for Creative Technologies) thành một file số: python -I scripts/films/pack_face.py <ICT-FaceKit.zip> <face.npz>.

v = 26719 điểm (cm) · f = mặt (cột 4 = -1 nếu tam giác) · expr = 53 khoá mặt kiểu ARKit · iden = 60 kiểu mặt đầu tiên, mỗi kiểu một nét khác người."""
import sys
import zipfile

import numpy as np

HOME, IDEN = "ICT-FaceKit-master/FaceXModel/", 60


def verts(z, name):
    return np.array([ln.split()[1:4] for ln in z.read(HOME + name).decode().splitlines() if ln.startswith("v ")], np.float32)


def main(src, out):
    z = zipfile.ZipFile(src)
    have = {n[len(HOME):-4] for n in z.namelist() if n.startswith(HOME) and n.endswith(".obj")}
    v, faces = verts(z, "generic_neutral_mesh.obj"), []
    for ln in z.read(HOME + "generic_neutral_mesh.obj").decode().splitlines():
        if ln.startswith("f "):
            q = [int(t.split("/")[0]) - 1 for t in ln.split()[1:]]
            faces.append(q + [-1] * (4 - len(q)))
    expr = sorted(n for n in have if n != "generic_neutral_mesh" and not n.startswith(("identity", "Pupil")))
    np.savez_compressed(out, v=v, f=np.array(faces, np.int32), names=np.array(expr), expr=np.stack([verts(z, f"{n}.obj") - v for n in expr]).astype(np.float32),
                        iden=np.stack([verts(z, f"identity{i:03d}.obj") - v for i in range(IDEN)]).astype(np.float32))
    print(len(v), len(faces), len(expr), "kiểu nét mặt")


if __name__ == "__main__":
    main(*sys.argv[1:3])
