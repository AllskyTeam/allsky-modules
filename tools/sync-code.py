import os
import shutil

# Define the source and destination directories.  CHANGE AS NEEDED.
home = "/home/pi"
source_dir = home + "/config/myFiles/modules"
destination_dir = home + "/repos/allsky-modules"

# Ensure source and destination directories exist
if not os.path.exists(source_dir):
	print(f"Source directory '{source_dir}' does not exist.")
	exit()

if not os.path.exists(destination_dir):
	print(f"Destination directory '{destination_dir}' does not exist.")
	exit()

# Loop through files in the source directory
for filename in os.listdir(source_dir):

	# Check if the file matches the pattern
	if not filename.startswith("allsky_"):
		continue

	if filename == 'allsky_base.py':
		continue

	# Ensure it's a file
	file_path = os.path.join(source_dir, filename)
	if not os.path.isfile(file_path):
		continue

	folder_path = os.path.join(destination_dir, filename.replace('.py',''))  # Corresponding folder path

	if os.path.exists(folder_path) and os.path.isdir(folder_path):  # Ensure folder exists
		shutil.copy(file_path, folder_path)
		print(f"Copied {filename} to {folder_path}.")
	else:
		print(f"Folder '{folder_path}' does not exist. Skipping {filename}.")


print("Copy operation completed.")
