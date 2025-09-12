import os

apps = ["area", "miembro"]  # pon aquí tus apps
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

for app in apps:
    mig_path = os.path.join(BASE_DIR, app, "migrations")
    if os.path.exists(mig_path):
        for f in os.listdir(mig_path):
            if f != "__init__.py" and f.endswith(".py"):
                os.remove(os.path.join(mig_path, f))
                print(f"Eliminado: {os.path.join(mig_path, f)}")
