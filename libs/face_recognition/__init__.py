import os
import pathlib

base_dir = pathlib.Path(__file__).parent.resolve()
base_path = os.path.join(base_dir, 'model')
faceconf = {
    'base_path':base_path,
    'index_path': os.path.join(base_path, 'vggface_index'),
    'embedding_path': os.path.join(base_path, 'vggface_embedded.pickle'),
    'shape_predictor_68_face_landmarks.dat': os.path.join(base_path, 'shape_predictor_68_face_landmarks.dat'),
}
