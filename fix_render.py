import os
import shutil

src = "Kitchen_eda/render.yaml"
dst = "render.yaml"

if os.path.exists(src):
    print(f"Moving {src} to {dst}")
    shutil.move(src, dst)
elif os.path.exists(dst):
    print(f"{dst} already exists.")
else:
    print(f"Error: {src} not found.")

# Edit content to add rootDir
if os.path.exists(dst):
    with open(dst, 'r') as f:
        lines = f.readlines()
    
    # Check if rootDir already exists
    content = "".join(lines)
    if "rootDir: Kitchen_eda" in content:
        print("rootDir already present.")
        exit(0)

    new_lines = []
    for line in lines:
        new_lines.append(line)
        if "name: kitchen-stock-predictor" in line:
             # Add rootDir with same indentation
             new_lines.append("    rootDir: Kitchen_eda\n")
    
    with open(dst, 'w') as f:
        f.writelines(new_lines)
    print("Updated render.yaml with rootDir.")
