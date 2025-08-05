import os, re

print("Running pore count analysis...")

def count_files_byEnding(directory_path):
    count_0 = 0
    count_1 = 0
    
    # Get all files in the directory
    files = os.listdir(directory_path)
    
    for file in files: 
        filename = file.replace('.png', '') # Remove the file extension
        if filename.endswith('_0'):
            count_0 += 1
        elif filename.endswith('_1'):
            count_1 += 1
    return count_0, count_1

bmp_s = '2345bmps'
count_0, count_1 = count_files_byEnding(f'./Preprocessing/testingModel_output_patches/{bmp_s}/patch_size/32X32/')

print(f"Patches ending with '_0': {count_0}")
print(f"Patches ending with '_1': {count_1}")
print(f"Total Patches: {count_0 + count_1}")