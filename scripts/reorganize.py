import os
import shutil
import glob

# Paths
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND = os.path.join(ROOT, "backend")
DATABASE = os.path.join(ROOT, "database")
ETL = os.path.join(ROOT, "etl")
WORKERS = os.path.join(ROOT, "workers")

def move_dir(src, dst):
    if os.path.exists(src):
        print(f"Moving {src} -> {dst}")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
    else:
        print(f"Source not found: {src}")

def copy_file(src, dst):
    if os.path.exists(src):
        print(f"Copying {src} -> {dst}")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    else:
        print(f"Source file not found: {src}")

def delete_dir(path):
    if os.path.exists(path):
        print(f"Deleting {path}")
        shutil.rmtree(path)

def create_init_py(path):
    init_file = os.path.join(path, "__init__.py")
    if not os.path.exists(init_file):
        with open(init_file, "w") as f:
            f.write("# package initialization\n")
        print(f"Created {init_file}")

def update_imports(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    original = content

    # Perform imports replacement
    content = content.replace("from backend.etl", "from etl")
    content = content.replace("import backend.etl", "import etl")
    
    content = content.replace("from backend.workers", "from workers")
    content = content.replace("import backend.workers", "import workers")
    
    content = content.replace("from backend.models", "from database.models")
    content = content.replace("import backend.models", "import database.models")
    
    content = content.replace("from backend.core.database", "from database.connection")
    content = content.replace("import backend.core.database", "import database.connection")
    
    # Task naming or logger namespace replacements
    content = content.replace('"backend.workers.tasks.', '"workers.tasks.')
    content = content.replace("'backend.workers.tasks.", "'workers.tasks.")
    content = content.replace("backend.workers", "workers")
    content = content.replace("backend/alembic", "database/alembic")

    if content != original:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Updated imports in {file_path}")

def main():
    # 1. Reorganize directories
    move_dir(os.path.join(BACKEND, "etl"), ETL)
    move_dir(os.path.join(BACKEND, "workers"), WORKERS)
    
    os.makedirs(DATABASE, exist_ok=True)
    create_init_py(DATABASE)
    
    move_dir(os.path.join(BACKEND, "models"), os.path.join(DATABASE, "models"))
    move_dir(os.path.join(BACKEND, "alembic"), os.path.join(DATABASE, "alembic"))
    copy_file(os.path.join(BACKEND, "alembic.ini"), os.path.join(DATABASE, "alembic.ini"))
    if os.path.exists(os.path.join(BACKEND, "alembic.ini")):
        os.remove(os.path.join(BACKEND, "alembic.ini"))
        
    copy_file(os.path.join(BACKEND, "core", "database.py"), os.path.join(DATABASE, "connection.py"))
    if os.path.exists(os.path.join(BACKEND, "core", "database.py")):
        os.remove(os.path.join(BACKEND, "core", "database.py"))

    # Create init.py files
    create_init_py(ETL)
    create_init_py(WORKERS)
    
    # 2. Update imports in all python files in backend, database, etl, workers, tests
    search_dirs = [BACKEND, DATABASE, ETL, WORKERS, os.path.join(ROOT, "tests")]
    for s_dir in search_dirs:
        if not os.path.exists(s_dir):
            continue
        for root, dirs, files in os.walk(s_dir):
            for file in files:
                if file.endswith(".py") or file.endswith(".ini"):
                    update_imports(os.path.join(root, file))

    # 3. Clean up root src/
    delete_dir(os.path.join(ROOT, "src"))
    print("Reorganization complete!")

if __name__ == "__main__":
    main()
