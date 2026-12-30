"""Experiment: would a pretrained network recognise the defects that the rules miss?

Takes DINOv2-small (Apache 2.0, trained on ordinary photos), freezes it, and fits a linear
classifier on its features with the HistoArtifacts training patches. Tested on patches from
other slides, then on images from other laboratories that have no known defect.

    curl -L -o data/full/dinov2s.onnx \\
      https://huggingface.co/Xenova/dinov2-small/resolve/main/onnx/model.onnx
    python scripts/deep_features.py        (about 6 minutes on 4 cores)
"""

import numpy as np
from _common import DATA, DEEPLIIF_TEST, SCANNERS, SCORPION, WORKERS, save
from PIL import Image

CLASSES = ["artifact_free", "blur", "blood", "bubble", "damage", "fold"]
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])


def prepare(image: Image.Image) -> np.ndarray:
    pixels = np.asarray(image.convert("RGB").resize((224, 224))) / 255.0
    return ((pixels - MEAN) / STD).transpose(2, 0, 1).astype(np.float32)


def embed(session, images: list[np.ndarray]) -> np.ndarray:
    name, out = session.get_inputs()[0].name, []
    for i in range(0, len(images), 32):
        tokens = session.run(None, {name: np.stack(images[i:i + 32])})[0]
        out.append(np.concatenate([tokens[:, 0], tokens[:, 1:].mean(axis=1)], axis=1))
    return np.concatenate(out)


def crops(paths, corners) -> list[np.ndarray]:
    return [prepare(Image.open(p).crop((x, y, x + 224, y + 224))) for p in paths for x, y in corners]


def main() -> None:
    import onnxruntime
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import confusion_matrix
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = WORKERS
    session = onnxruntime.InferenceSession(DATA / "dinov2s.onnx", options)

    files = sorted((DATA / "histoartifacts").glob("*__*.png"))
    split = np.array([p.name.split("__")[0] for p in files])
    label = np.array([CLASSES.index(p.name.split("__")[1]) for p in files])
    features = np.concatenate([embed(session, [prepare(Image.open(p)) for p in files[i:i + 320]])
                               for i in range(0, len(files), 320)])
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=0.01))
    model.fit(features[split == "training"], label[split == "training"])

    out = {"classes": CLASSES, "trained_on": int((split == "training").sum())}
    for name in ("validation", "test"):
        guess, truth = model.predict(features[split == name]), label[split == name]
        out[name] = {"n": len(truth), "confusion": confusion_matrix(truth, guess).tolist()}

    ihc = sorted((DATA / DEEPLIIF_TEST).glob("*.png"))[::4]
    he = [DATA / SCORPION / f"slide_{s}" / "sample_1" / f"{k}.jpg"
          for s in range(25, 49) for k in SCANNERS]
    for name, paths, corners in (("ki67_tiles", ihc, [(40, 40), (260, 260)]),
                                 ("scorpion", he, [(100, 100), (600, 600)])):
        guess = model.predict(embed(session, crops(paths, corners)))
        out[name] = {"n": len(guess), "predicted": np.bincount(guess, minlength=6).tolist()}
    save("deep_features", out)


if __name__ == "__main__":
    main()
